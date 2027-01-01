/** Décode les entités HTML laissées par les portails officiels dans les titres de veille. */
const NAMED: Record<string, string> = {
  amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " ",
  rsquo: "’", lsquo: "‘", ldquo: "“", rdquo: "”", laquo: "«", raquo: "»",
  ndash: "–", mdash: "—", hellip: "…", deg: "°", ordm: "º",
  agrave: "à", acirc: "â", ccedil: "ç", eacute: "é", egrave: "è", ecirc: "ê", euml: "ë",
  icirc: "î", iuml: "ï", ocirc: "ô", oelig: "œ", ugrave: "ù", ucirc: "û",
  Agrave: "À", Ccedil: "Ç", Eacute: "É", Egrave: "È", Ecirc: "Ê",
};

export function decodeHtmlEntities(text: string): string {
  return text.replace(/&(?:#x([0-9a-f]{1,6})|#(\d{1,7})|([a-z]+));/gi, (raw, hex, dec, name) => {
    if (name) return Object.hasOwn(NAMED, name) ? NAMED[name] : raw;
    const code = hex ? parseInt(hex, 16) : Number(dec);
    return code > 0 && code <= 0x10ffff ? String.fromCodePoint(code) : raw;
  });
}
