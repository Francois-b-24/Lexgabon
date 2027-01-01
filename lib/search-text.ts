/**
 * Fonctions pures de la recherche plein texte (aucune dépendance serveur).
 * Le repli des accents doit rester identique côté SQL et côté JS : les deux
 * utilisent FOLD_FROM / FOLD_TO (correspondance caractère à caractère).
 */
export const FOLD_FROM = "àâäáãéèêëîïíôöóõùûüúçñ’";
export const FOLD_TO = "aaaaaeeeeiiioooouuuucn'";

/** Minuscules sans accents, longueur conservée (les positions restent valables). */
export function foldText(text: string): string {
  let out = "";
  for (const unit of text.split("")) {
    const lower = unit.toLowerCase();
    const c = lower.length === 1 ? lower : unit;
    const i = FOLD_FROM.indexOf(c);
    out += i === -1 ? c : FOLD_TO[i];
  }
  return out;
}

/** « article 54 du code du travail » → « 54 » ; « 243 ter » → « 243 ter ». */
export function extractArticleNumber(q: string): string | null {
  const folded = foldText(q).trim();
  const num = String.raw`(\d+(?:[-.]\d+)*)(?:\s*(bis|ter|quater|quinquies))?(?![\w])`;
  const m =
    folded.match(new RegExp(String.raw`\bart(?:icle|\.)?\s*${num}`)) ??
    folded.match(new RegExp(`^${num}$`));
  if (!m) return null;
  return m[2] ? `${m[1]} ${m[2]}` : m[1];
}

/**
 * Requête élargie (« l'un des mots ») quand aucun article ne contient tous les mots.
 * `null` si elle n'apporterait rien ou si l'utilisateur emploie des opérateurs.
 */
export function relaxQuery(q: string): string | null {
  if (/["]|(^|\s)-\S/.test(q)) return null;
  const words = foldText(q).match(/[a-z0-9œæ]+/g)?.filter((w) => w.length > 2 && w !== "or") ?? [];
  return words.length > 1 ? words.join(" OR ") : null;
}

/** Extrait centré sur le premier mot cherché, pour montrer pourquoi l'article ressort. */
export function buildExcerpt(contenu: string, q: string, size = 280): string {
  const text = contenu.replace(/\s+/g, " ").trim();
  if (text.length <= size) return text;
  const folded = foldText(text);
  const words = (foldText(q).match(/[a-z0-9œæ]+/g) ?? [])
    .filter((w) => w.length > 2 && w !== "article")
    .sort((a, b) => b.length - a.length);
  let at = -1;
  for (const w of words) {
    // Racine approximative : retrouve « licenciement » à partir de « licencié ».
    at = folded.indexOf(w.length > 6 ? w.slice(0, -2) : w);
    if (at !== -1) break;
  }
  let start = at > size / 2 ? at - Math.floor(size / 3) : 0;
  if (start > 0) {
    const space = text.indexOf(" ", start);
    if (space !== -1 && space < at) start = space + 1;
  }
  const end = Math.min(text.length, start + size);
  return `${start > 0 ? "…" : ""}${text.slice(start, end).trim()}${end < text.length ? "…" : ""}`;
}
