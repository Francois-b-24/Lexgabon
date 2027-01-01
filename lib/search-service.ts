/**
 * Service de recherche pour la route SSR `/recherche` et l'API `/api/search`.
 *
 * - `mode=fulltext` → recherche plein texte française de Postgres (table `articles`).
 * - `mode=semantic` → proxy POST vers le backend FastAPI (qui interroge Chroma).
 *   S'il ne répond pas, on sert les résultats plein texte avec `degraded: true`.
 *
 * Si la base est indisponible, la réponse est vide avec `degraded: true` : on
 * n'affiche jamais de résultats de démonstration à la place de vrais textes.
 */
import "server-only";

import { count, type SQL, sql } from "drizzle-orm";
import { getDb } from "@/lib/db";
import { articles, sources, textes } from "@/lib/db/schema";
import {
  buildExcerpt,
  extractArticleNumber,
  FOLD_FROM,
  FOLD_TO,
  foldText,
  relaxQuery,
} from "@/lib/search-text";
import {
  ALL_SOURCE_URL_SLUGS,
  type SourceUrlSlug,
  dbCodesFromUrlSlug,
  isValidSourceUrlSlug,
  sourceUrlSlugFromDbCode,
} from "@/lib/sources";
import {
  SEARCH_PAGE_SIZE,
  SEARCH_PAGE_SIZE_MAX,
  type FacetDistribution,
  type SearchFilters,
  type SearchHit,
  type SearchResponse,
} from "@/lib/search-types";
import { officialMetadata } from "@/lib/textes-service";

/** Au-delà, on considère le backend endormi et on sert la recherche plein texte. */
const SEMANTIC_TIMEOUT_MS = 12_000;

function emptyResponse(filters: SearchFilters, degraded: boolean): SearchResponse {
  return {
    hits: [],
    total: 0,
    page: filters.page,
    pageSize: filters.pageSize,
    mode: "fulltext",
    degraded,
    facets: null,
  };
}

/** Équivalent SQL de `foldText` : « préavis » et « preavis » se valent. */
function foldSql(expr: SQL): SQL {
  return sql`translate(lower(${expr}), ${FOLD_FROM}::text, ${FOLD_TO}::text)`;
}

function inList(expr: SQL, values: readonly string[]): SQL {
  return sql`${expr} in (${sql.join(values.map((v) => sql`${v}`), sql`, `)})`;
}

function buildWhere(filters: SearchFilters): SQL {
  const clauses: SQL[] = [sql`true`];
  if (filters.sources.length > 0) {
    clauses.push(inList(sql`${sources.code}`, filters.sources.flatMap((s) => dbCodesFromUrlSlug(s))));
  }
  if (filters.types.length > 0) clauses.push(inList(sql`${textes.type}`, filters.types));
  if (filters.domaines.length > 0) {
    clauses.push(inList(sql`${textes.domaineSlug}`, filters.domaines));
  }
  if (filters.dateFrom) clauses.push(sql`${textes.datePublication} >= ${filters.dateFrom}::date`);
  if (filters.dateTo) clauses.push(sql`${textes.datePublication} <= ${filters.dateTo}::date`);
  return sql.join(clauses, sql` and `);
}

type PgHit = {
  slug: string;
  titre: string;
  reference: string;
  type: string;
  domaine: string | null;
  source: string;
  source_label: string;
  date_publication: string;
  en_vigueur: boolean | null;
  numero: string;
  contenu: string;
};

type PgResult = {
  total: number;
  by_source: Record<string, number> | null;
  by_type: Record<string, number> | null;
  by_domaine: Record<string, number> | null;
  hits: PgHit[] | null;
};

export function clampPageSize(n: number | undefined): number {
  if (!n || Number.isNaN(n)) return SEARCH_PAGE_SIZE;
  return Math.max(1, Math.min(SEARCH_PAGE_SIZE_MAX, Math.floor(n)));
}

export function parseSearchFilters(searchParams: URLSearchParams): SearchFilters {
  const rawSources = searchParams.getAll("source").filter(isValidSourceUrlSlug);
  const sources: SourceUrlSlug[] = rawSources.length > 0 ? Array.from(new Set(rawSources)) : [];
  const types = searchParams.getAll("type").filter((t) => t.length > 0 && t.length < 32);
  const domaines = searchParams
    .getAll("domaine")
    .filter((d) => /^[a-z0-9-]{1,32}$/i.test(d));
  const mode = (searchParams.get("mode") === "semantic" ? "semantic" : "fulltext") as
    | "semantic"
    | "fulltext";
  const rawPage = Number(searchParams.get("page") ?? 1);
  const page = Number.isFinite(rawPage) && rawPage > 0 ? Math.floor(rawPage) : 1;
  const pageSize = clampPageSize(Number(searchParams.get("pageSize") ?? SEARCH_PAGE_SIZE));

  return {
    q: (searchParams.get("q") ?? "").slice(0, 256),
    mode,
    sources,
    types,
    domaines,
    dateFrom: validateIsoDate(searchParams.get("date_from")),
    dateTo: validateIsoDate(searchParams.get("date_to")),
    page,
    pageSize,
  };
}

function validateIsoDate(raw: string | null): string | null {
  if (!raw) return null;
  if (!/^\d{4}-\d{2}-\d{2}$/.test(raw)) return null;
  const d = new Date(`${raw}T00:00:00Z`);
  return Number.isNaN(d.getTime()) ? null : raw;
}

/**
 * Une seule requête : articles trouvés, compteurs des filtres et page demandée.
 * Poids : numéro d'article + titre et référence du texte (A), section (B), contenu (D).
 */
async function queryArticles(filters: SearchFilters, tsText: string): Promise<PgResult | null> {
  const db = getDb();
  if (!db) return null;
  const hasText = tsText.length > 0;
  const numero = extractArticleNumber(filters.q);
  const vector = hasText
    ? sql`setweight(to_tsvector('french', ${foldSql(sql`'article ' || ${articles.numero} || ' ' || ${textes.titre} || ' ' || ${textes.reference}`)}), 'A')
        || setweight(to_tsvector('french', ${foldSql(sql`coalesce(${articles.titreSection}, '')`)}), 'B')
        || to_tsvector('french', ${foldSql(sql`${articles.contenu}`)})`
    : sql`null::tsvector`;

  const rows = await db.execute(sql`
    with q as (select websearch_to_tsquery('french', ${tsText}) as query),
    docs as materialized (
      select ${articles.id} as id, ${articles.numero} as numero, ${articles.position} as position,
        ${textes.slug} as slug, ${textes.titre} as titre, ${textes.reference} as reference,
        ${textes.type} as type, ${textes.domaineSlug} as domaine,
        ${textes.datePublication}::text as date_publication, ${textes.estEnVigueur} as en_vigueur,
        ${sources.code} as source, ${sources.nom} as source_label, ${vector} as vector
      from ${articles}
      inner join ${textes} on ${articles.texteId} = ${textes.id}
      inner join ${sources} on ${textes.sourceId} = ${sources.id}
      where ${buildWhere(filters)}
    ),
    matched as materialized (
      select docs.*, ${hasText ? sql`ts_rank(docs.vector, q.query)` : sql`0`} as rank
      from docs, q
      where ${hasText ? sql`docs.vector @@ q.query` : sql`true`}
    ),
    page as (
      select *, row_number() over (
        order by (numero = ${numero ?? ""}) desc, rank desc, titre, position, id
      ) as ord
      from matched
      order by ord
      limit ${filters.pageSize} offset ${(filters.page - 1) * filters.pageSize}
    )
    select
      (select count(*)::int from matched) as total,
      (select json_object_agg(k, n) from (select source k, count(*)::int n from matched group by 1) f) as by_source,
      (select json_object_agg(k, n) from (select type k, count(*)::int n from matched group by 1) f) as by_type,
      (select json_object_agg(k, n) from (select domaine k, count(*)::int n from matched where domaine is not null group by 1) f) as by_domaine,
      (select json_agg(json_build_object(
          'slug', p.slug, 'titre', p.titre, 'reference', p.reference, 'type', p.type,
          'domaine', p.domaine, 'source', p.source, 'source_label', p.source_label,
          'date_publication', p.date_publication, 'en_vigueur', p.en_vigueur,
          'numero', p.numero, 'contenu', a.contenu) order by p.ord)
        from page p inner join ${articles} a on a.id = p.id) as hits
  `);
  return (rows as unknown as PgResult[])[0] ?? null;
}

async function searchFulltext(filters: SearchFilters): Promise<SearchResponse> {
  const q = foldText(filters.q).trim();
  try {
    let result = await queryArticles(filters, q);
    if (!result) return emptyResponse(filters, true);

    let relaxed = false;
    const wider = result.total === 0 ? relaxQuery(filters.q) : null;
    if (wider) {
      const widerResult = await queryArticles(filters, wider);
      if (widerResult && widerResult.total > 0) {
        result = widerResult;
        relaxed = true;
      }
    }

    const bySource: Record<string, number> = {};
    for (const [code, n] of Object.entries(result.by_source ?? {})) {
      const slug = sourceUrlSlugFromDbCode(code);
      if (slug) bySource[slug] = (bySource[slug] ?? 0) + n;
    }
    const hits: SearchHit[] = (result.hits ?? []).map((h) => ({
      slug: h.slug,
      source: sourceUrlSlugFromDbCode(h.source),
      sourceLabel: h.source_label,
      titre: h.titre,
      resume: buildExcerpt(h.contenu, filters.q),
      type: h.type,
      domaine: h.domaine,
      ...officialMetadata({
        slug: h.slug,
        reference: h.reference,
        datePublication: h.date_publication,
      }),
      estEnVigueur: h.en_vigueur ?? true,
      articleNumero: h.numero,
    }));
    return {
      hits,
      total: result.total,
      page: filters.page,
      pageSize: filters.pageSize,
      mode: "fulltext",
      degraded: false,
      facets: {
        source: bySource,
        type: result.by_type ?? {},
        domaine: result.by_domaine ?? {},
      },
      relaxed,
    };
  } catch (e) {
    console.error("[search-service] postgres search failed", e);
    return emptyResponse(filters, true);
  }
}

/** Recherche par sens indisponible : résultats plein texte, signalés comme tels. */
async function semanticFallback(filters: SearchFilters): Promise<SearchResponse> {
  return { ...(await searchFulltext(filters)), degraded: true };
}

async function searchSemantic(filters: SearchFilters): Promise<SearchResponse> {
  const base = process.env.LEGAL_AGENT_API_BASE_URL?.trim();
  if (!base) return semanticFallback(filters);

  const url = `${base.replace(/\/$/, "")}/api/search-semantic`;
  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        q: filters.q,
        sources: filters.sources,
        types: filters.types,
        domaines: filters.domaines,
        date_from: filters.dateFrom,
        date_to: filters.dateTo,
        limit: filters.pageSize,
        offset: (filters.page - 1) * filters.pageSize,
      }),
      cache: "no-store",
      signal: AbortSignal.timeout(SEMANTIC_TIMEOUT_MS),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = (await res.json()) as {
      hits?: Array<Record<string, unknown>>;
      total?: number;
      facets?: {
        source?: Record<string, number>;
        type?: Record<string, number>;
        domaine?: Record<string, number>;
      };
    };
    const hits: SearchHit[] = (data.hits ?? []).map((h) => {
      const rawSource = typeof h.source === "string" ? h.source : "";
      const slug = isValidSourceUrlSlug(rawSource) ? rawSource : null;
      return {
        slug: String(h.slug ?? ""),
        source: slug,
        sourceLabel: typeof h.sourceLabel === "string" ? h.sourceLabel : null,
        titre: String(h.titre ?? ""),
        resume: typeof h.resume === "string" ? h.resume : null,
        type: typeof h.type === "string" ? h.type : null,
        domaine: typeof h.domaine === "string" ? h.domaine : null,
        reference: typeof h.reference === "string" ? h.reference : null,
        datePublication: typeof h.datePublication === "string" ? h.datePublication : null,
        estEnVigueur: h.estEnVigueur !== false,
        articleNumero: typeof h.articleNumero === "string" ? h.articleNumero : null,
        score: typeof h.score === "number" ? h.score : undefined,
      };
    });
    // Le backend Python calcule lui-même les facettes sur l'ENSEMBLE des résultats
    // filtrés (et non sur la page courante), pour que les compteurs reflètent
    // fidèlement le nombre d'articles qui correspondraient si on cochait le filtre.
    const facets: FacetDistribution = {
      source: data.facets?.source ?? {},
      type: data.facets?.type ?? {},
      domaine: data.facets?.domaine ?? {},
    };
    return {
      hits,
      total: typeof data.total === "number" ? data.total : hits.length,
      page: filters.page,
      pageSize: filters.pageSize,
      mode: "semantic",
      degraded: false,
      facets,
    };
  } catch (e) {
    console.error("[search-service] semantic search failed", e);
    return semanticFallback(filters);
  }
}

export async function getIndexedArticlesCount(): Promise<number> {
  const db = getDb();
  if (!db) return 0;
  try {
    const rows = await db.select({ n: count() }).from(articles);
    return rows[0]?.n ?? 0;
  } catch (e) {
    console.error("[search-service] articles count failed", e);
    return 0;
  }
}

export async function runSearch(filters: SearchFilters): Promise<SearchResponse> {
  if (filters.mode === "semantic") {
    if (filters.q.trim().length < 3) {
      // Réponse vide explicite : la page affichera un message demandant à l'utilisateur
      // de saisir au moins 3 caractères, au lieu de basculer silencieusement en fulltext.
      return {
        hits: [],
        total: 0,
        page: filters.page,
        pageSize: filters.pageSize,
        mode: "semantic",
        degraded: false,
        facets: null,
        semanticQueryTooShort: true,
      };
    }
    return searchSemantic(filters);
  }
  return searchFulltext(filters);
}

/**
 * Valeurs de `type` telles qu'elles sont effectivement stockées dans Postgres.
 * Conservées avec accents pour rester alignées sur le manifest YAML (`type: "décret"`).
 * Les clés de traduction associées (`messages/*.json` → `Recherche.typeOption`) suivent
 * le même libellé (avec accent).
 */
export const SUPPORTED_TYPES = [
  "loi",
  "ordonnance",
  "décret",
  "acte uniforme",
  "règlement",
  "circulaire",
] as const;
export type SupportedType = (typeof SUPPORTED_TYPES)[number];

export const SUPPORTED_DOMAINES = [
  "civil",
  "penal",
  "commercial",
  "travail",
  "administratif",
  "fiscal",
  "famille",
  "social",
  "impots",
  "douane",
  "communication",
  "hydrocarbures",
  "marche-public",
  "sante",
] as const;
export type SupportedDomaine = (typeof SUPPORTED_DOMAINES)[number];

export const SOURCE_FILTER_OPTIONS = ALL_SOURCE_URL_SLUGS;
