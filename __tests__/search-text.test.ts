import { describe, expect, it } from "vitest";
import { decodeHtmlEntities } from "@/lib/html-entities";
import { buildExcerpt, extractArticleNumber, FOLD_FROM, FOLD_TO, foldText, relaxQuery } from "@/lib/search-text";

describe("foldText", () => {
  it("aligne les deux tables de correspondance, utilisées aussi en SQL", () => {
    expect(FOLD_FROM.length).toBe(FOLD_TO.length);
  });
  it("retire accents et casse en conservant la longueur", () => {
    expect(foldText("PRÉAVIS à l’État")).toBe("preavis a l'etat");
    const s = "Ça coûte 10 € — İœ 😀";
    expect(foldText(s).length).toBe(s.length);
  });
});

describe("extractArticleNumber", () => {
  it.each([
    ["article 54 code du travail", "54"],
    ["Art. 12 bis", "12 bis"],
    ["243 ter", "243 ter"],
    ["article 12-1", "12-1"],
    ["82", "82"],
  ])("%s → %s", (q, n) => expect(extractArticleNumber(q)).toBe(n));
  it.each(["préavis", "loi 022/2021", "part 3", ""])("%s → aucun", (q) =>
    expect(extractArticleNumber(q)).toBeNull(),
  );
});

describe("relaxQuery", () => {
  it("relie les mots utiles par OR", () => {
    expect(relaxQuery("congé de maternité")).toBe("conge OR maternite");
  });
  it("respecte les opérateurs et les mots seuls", () => {
    expect(relaxQuery('"congé maternité"')).toBeNull();
    expect(relaxQuery("congé -maternité")).toBeNull();
    expect(relaxQuery("préavis")).toBeNull();
  });
});

describe("buildExcerpt", () => {
  it("garde un texte court tel quel", () => {
    expect(buildExcerpt("Court.", "court")).toBe("Court.");
  });
  it("centre l'extrait sur le mot cherché, sans tenir compte des accents", () => {
    const out = buildExcerpt(`${"début ".repeat(100)}le préavis est dû ${"fin ".repeat(100)}`, "preavis");
    expect(out).toContain("préavis est dû");
    expect(out.startsWith("…") && out.endsWith("…")).toBe(true);
  });
  it("commence au début sans mot trouvé", () => {
    expect(buildExcerpt("mot ".repeat(200), "absent").startsWith("mot")).toBe(true);
  });
});

describe("decodeHtmlEntities", () => {
  it("décode les entités rencontrées dans la veille", () => {
    expect(decodeHtmlEntities("l&#039;État, l&rsquo;OHADA &amp; &#xE9;")).toBe("l'État, l’OHADA & é");
  });
  it("ne décode qu'une fois et laisse l'inconnu intact", () => {
    expect(decodeHtmlEntities("&amp;lt; &foo; &constructor; R&D &#0;")).toBe("&lt; &foo; &constructor; R&D &#0;");
  });
});
