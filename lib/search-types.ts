/**
 * Types partagés entre l'API `/api/search`, le service de recherche et la page SSR.
 */
import type { SourceUrlSlug } from "@/lib/sources";

export type SearchMode = "fulltext" | "semantic";

export type SearchFilters = {
  q: string;
  mode: SearchMode;
  sources: SourceUrlSlug[];
  types: string[];
  domaines: string[];
  dateFrom: string | null; // YYYY-MM-DD
  dateTo: string | null;
  page: number;
  pageSize: number;
};

export type SearchHit = {
  slug: string;
  source: SourceUrlSlug | null;
  sourceLabel: string | null;
  titre: string;
  resume: string | null;
  type: string | null;
  /** Slug du domaine (ex. `travail`, `hydrocarbures`). */
  domaine?: string | null;
  reference: string | null;
  datePublication: string | null;
  estEnVigueur: boolean;
  /** Numéro de l'article trouvé. */
  articleNumero?: string | null;
  /** Score Chroma normalisé 0-1 (informatif, pas affiché). */
  score?: number;
};

export type FacetDistribution = {
  source: Record<string, number>;
  type: Record<string, number>;
  domaine: Record<string, number>;
};

export type SearchResponse = {
  hits: SearchHit[];
  total: number;
  page: number;
  pageSize: number;
  mode: SearchMode;
  /**
   * `true` si le service demandé est injoignable. Avec des résultats : la recherche
   * par sens a été remplacée par la recherche texte. Sans résultat : base indisponible.
   */
  degraded: boolean;
  /**
   * Compte par facette (source/type/domaine) calculé sur la requête courante.
   * `null` quand non disponible (base indisponible ou requête trop courte).
   */
  facets: FacetDistribution | null;
  /** Aucun article ne contenait tous les mots : résultats contenant au moins l'un d'eux. */
  relaxed?: boolean;
  /**
   * Vrai quand l'utilisateur a sélectionné le mode sémantique mais que la requête
   * est trop courte (< 3 caractères). On retourne une réponse vide et un message clair
   * plutôt qu'un fallback silencieux sur le mode fulltext.
   */
  semanticQueryTooShort?: boolean;
};

export const SEARCH_PAGE_SIZE = 20;
export const SEARCH_PAGE_SIZE_MAX = 50;
