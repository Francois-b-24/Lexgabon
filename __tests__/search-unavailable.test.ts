/** Sans base : réponse vide et signalée, jamais de résultats de démonstration. */
import { afterEach, describe, expect, it, vi } from "vitest";

vi.mock("@/lib/db", () => ({ getDb: () => null }));

import { getIndexedArticlesCount, parseSearchFilters, runSearch } from "@/lib/search-service";
import { listTextes, officialMetadata } from "@/lib/textes-service";

afterEach(() => vi.unstubAllEnvs());

describe("base indisponible", () => {
  it.each(["fulltext", "semantic"])("mode %s : vide et dégradé", async (mode) => {
    vi.stubEnv("LEGAL_AGENT_API_BASE_URL", "");
    const r = await runSearch(parseSearchFilters(new URLSearchParams({ q: "préavis", mode })));
    expect(r).toMatchObject({ hits: [], total: 0, degraded: true, facets: null });
  });
  it("compteur à 0 et liste de textes signalée indisponible", async () => {
    expect(await getIndexedArticlesCount()).toBe(0);
    expect(await listTextes()).toBeNull();
  });
});

describe("officialMetadata", () => {
  it("masque la référence et la date de remplacement écrites à l'import", () => {
    const datePublication = "2026-05-28";
    expect(officialMetadata({ slug: "code-douane", reference: "code-douane", datePublication })).toEqual({
      reference: null,
      datePublication: null,
    });
    expect(officialMetadata({ slug: "x", reference: "Loi n° 1", datePublication })).toEqual({
      reference: "Loi n° 1",
      datePublication,
    });
  });
});
