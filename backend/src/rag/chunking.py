"""Découpage texte (article-aware) et extraction PDF."""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from io import BytesIO

from pypdf import PdfReader


# Détection d'un en-tête d'article (FR + variantes OHADA/CEMAC).
# Capture le numéro (1, 1er, 1ère, 12, 12-1, 12 bis, 12 ter, 12 quater, etc.).
# La regex est volontairement large ; les références internes (« l'article 12 ci-dessus »,
# « voir article 12 », « des articles 12 et 13 », etc.) sont écartées par _is_internal_reference().
_ARTICLE_TAIL_RE = r"(?:\s*(?:er|ère|ere))?(?:[-–]\d+)?(?:\s*(?:bis|ter|quater|quinquies|sexies))?"
_ARTICLE_NUM_RE = r"\d+" + _ARTICLE_TAIL_RE
# pypdf coupe parfois le numéro (« Article 20 8 : », « Article 2 09 : »). Toléré
# seulement devant « : », sinon « ARTICLE 42 1. Le… » (douanes) deviendrait 421.
_ARTICLE_SPACED_NUM_RE = r"\d(?:\s?\d)*" + _ARTICLE_TAIL_RE + r"(?=\s*:)"
# Sous-articles du CGI : « Art.11‐V‐b.‐ », « Art.11‐I‐1‐a.‐ », « Art.363‐I.‐ ».
_SUB_ARTICLE_NUM_RE = r"\d+(?:\s*[‐\-–]\s*(?:[IVX]+|[a-z]|\d{1,2})(?![A-Za-zÀ-ÿ\d]))+"

_ARTICLE_HEADER_RE = re.compile(
    # Pas de lookbehind sur la lettre précédente : les flux PDF aplatis collent souvent
    # un mot juste avant (« communesArticle 19: »). Les références internes
    # (« l'article 12 ci-dessus ») sont filtrées par _is_internal_reference().
    #
    # Deux formes acceptées :
    #   (a) « Article 12 : », « Art. 12 — » : séparateur ponctuation OBLIGATOIRE
    #       (insensible à la casse) — forme la plus courante.
    #   (b) « ARTICLE 12 Le présent… » : mot-clé en MAJUSCULES, numéro suivi d'une
    #       espace puis du corps, SANS ponctuation (le corps peut commencer par une
    #       parenthèse, un guillemet ou une minuscule). C'est le format du Code des douanes CEMAC. La contrainte
    #       « ARTICLE » majuscule évite les faux positifs : les références internes
    #       sont en minuscules (« l'article 27 prévoit »).
    #   (c) « Art.P‐816.‐ » : préfixe de livre (Livre 5 « Procédures fiscales » du
    #       CGI). Sans cette forme, les 336 articles du livre restaient soudés
    #       dans un unique chunk de 185 666 caractères — invisible pour
    #       l'embedding, dont le vecteur devient une moyenne diluée. Le préfixe
    #       est conservé dans le numéro (« P-816 ») pour ne pas collisionner avec
    #       l'article 816 d'un autre livre.
    r"(?:"
    #   (d) sous-article du CGI : lettre ou chiffre romain, puis « .‐ » obligatoire.
    r"Art\.\s*(?P<numsub>" + _SUB_ARTICLE_NUM_RE + r")\s*\.\s*[‐\-–]\s*"
    r"|"
    r"(?i:(?:articles?|art\.)\s*)(?P<num>" + _ARTICLE_SPACED_NUM_RE + "|" + _ARTICLE_NUM_RE + r")\s*[\.\-–—:]+\s*"
    r"|"
    r"(?i:(?:article|art\.)\s*)(?P<numprefix>[A-Z]\s*[‐\-–]\s*" + _ARTICLE_NUM_RE + r")\s*[\.\-–—‐:]+\s*"
    r"|"
    r"ARTICLE\s*(?P<num2>" + _ARTICLE_NUM_RE + r")(?=\s+\S)\s+"
    r")"
)

# Mots/expressions qui, juste avant « Article », signalent une référence interne, pas un en-tête.
_INTERNAL_REF_PREFIXES = (
    "l'", "d'", "à l'", "de l'", "un ", "une ", "cet ", "cette ", "ce ", "ces ",
    "voir ", "selon ", "aux ", "des ", "les ", "le ", "la ", "au sens ",
    "audit ", "ledit ", "présent ", "présents ", "présente ", "présentes ",
    "même ", "susdit ", "susdite ", "précité ", "précitée ",
    "dans l'", "par l'", "sous l'", "sur l'", "conformément à l'",
)

# « Art.48 à 51.‐ Abrogés », « Art.135 et 136.‐ Abrogés ».
_ARTICLE_RANGE_RE = re.compile(
    r"(?:Articles?|Art\.)\s*(?P<a>\d+)\s*(?P<link>à|et)\s*(?P<b>\d+)\s*[\.:]\s*[‐\-–]?\s*(?=[^\n]{0,60}Abrog)"
)

# Titres de structure, seuls sur leur ligne et suivis d'un séparateur : « Chapitre II :
# Des définitions ». Le séparateur écarte « titre II ci-dessus » et « partie à prix unitaire ».
_HEADING_LEVELS = {
    "livre": 0, "partie": 0, "titre": 1, "chapitre": 2, "section": 3, "sous-section": 4, "paragraphe": 5,
}
_HEADING_RE = re.compile(
    r"(?P<kind>livre|partie|titre|chapitre|section|sous\s?[-‐]\s?section|paragraphe)\s+"
    r"(?:\d+|[ivxl]+|unique|préliminaire)(?:\s?(?:er|ère))?\s*(?:[:.\-–—‐]+\s*(?P<label>.*))?",
    re.IGNORECASE,
)
_HEADING_MAX = 240
_STARTS_BLOCK_RE = re.compile(r"(?i)\s*(?:art(?:icles?|\.)\s*(?:[a-z]\s*[‐-]\s*)?\d|[a-z0-9]{1,3}[\.\)]\s|\[)")

# En-tête de page du Journal officiel : mention en capitales ET numéro « N°… » sur la ligne.
_JO_HEADER_RE = re.compile(
    r"(?m)^(?=[^\n]*N\s?°)[^\n]{0,80}JOURNAL\s+OFFICIEL\s+DE\s+LA\s+REPUBLIQUE\s+GABONAISE?\b[^\n]{0,80}(?:\n|\Z)"
)
_RULE_LINE_RE = re.compile(r"(?m)^[ \t]*_{4,}[ \t]*(?:\n|\Z)")

_SOFT_HYPHEN = "­"


def _normalize_spaces(text: str) -> str:
    return re.sub(r"[ \t]+", " ", text)


def _is_heading(line: str) -> bool:
    """Titre de structure seul. Une ligne qui contient une phrase n'en est pas un :
    la traiter comme tel retirerait du texte de loi de l'article."""
    return (
        len(line) <= _HEADING_MAX
        and _HEADING_RE.fullmatch(line) is not None
        and not re.search(r"[a-zà-ÿ\)][\.;](?:\s|$)|§", line)
    )


def _isolate_headings(raw: str) -> str:
    """Place chaque titre de structure dans son propre paragraphe.

    Sans cela, le recollage des lignes fond « Section 1 : Du congé de maternité »
    dans la fin de l'article précédent et aucun chapitre n'est reconnu.
    """
    lines = raw.split("\n")
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = re.sub(r"\s+", " ", lines[i]).strip()
        if not _is_heading(line):
            out.append(lines[i])
            i += 1
            continue
        i += 1
        # Un intitulé court sur au plus trois lignes supplémentaires.
        for _ in range(3):
            nxt = re.sub(r"\s+", " ", lines[i]).strip() if i < len(lines) else ""
            if (
                not nxt
                or line.endswith((".", ";"))
                or _is_heading(nxt)
                or _STARTS_BLOCK_RE.match(nxt)
                or len(line) + len(nxt) > _HEADING_MAX
            ):
                break
            line = f"{line} {nxt}"
            i += 1
        out += ["", line, ""]
    return "\n".join(out)


def normalize_pdf_text(raw: str) -> str:
    """Reconstitue un flux propre depuis l'extraction pypdf : en-têtes, titres, césures, espaces."""
    if not raw:
        return ""
    t = unicodedata.normalize("NFC", raw)
    t = t.replace(_SOFT_HYPHEN, "")
    t = t.replace("\u00a0", " ")
    t = _JO_HEADER_RE.sub("", t)
    t = _RULE_LINE_RE.sub("", t)
    t = _isolate_headings(t)
    # Tirets de césure en fin de ligne : « explica-\ntion » → « explication »
    t = re.sub(r"(\w)[\-‐‑]\s*\n\s*(\w)", r"\1\2", t)
    # Lignes vides multiples → double saut, autres sauts internes → espace
    t = re.sub(r"\n{2,}", "\n\n", t)
    t = re.sub(r"(?<!\n)\n(?!\n)", " ", t)
    t = re.sub(r"[ \t]+", " ", t)
    return t.strip()


@dataclass
class ArticleSegment:
    """Un article détecté dans un texte juridique."""
    numero: str
    text: str
    titre_section: str | None = None


@dataclass
class Chunk:
    """Un chunk prêt pour l'ingestion Chroma."""
    text: str
    numero_article: str | None = None
    titre_section: str | None = None
    meta: dict[str, str] = field(default_factory=dict)


def _is_internal_reference(text: str, match_start: int) -> bool:
    """Vrai si « Article » à match_start est précédé par une expression de référence interne."""
    # 25 caractères avant suffisent pour les préfixes les plus longs.
    before = text[max(0, match_start - 25): match_start].lower().replace("’", "'")
    if not before:
        return False
    # Si la fenêtre se termine par début de phrase fort, ce n'est pas une référence.
    last_strong = max(before.rfind("."), before.rfind("\n"), before.rfind(";"))
    if last_strong >= 0:
        before = before[last_strong + 1:]
    before = before.strip()
    if not before:
        return False
    for p in _INTERNAL_REF_PREFIXES:
        if before.endswith(p):
            return True
    # « voir article », « selon l'article » détectés ci-dessus ; on capture aussi
    # les références jointes par « et l'article » ou « ou l'article ».
    if before.endswith("et l'") or before.endswith("ou l'"):
        return True
    return False


def header_number(m: re.Match[str]) -> str:
    """Numéro normalisé porté par une correspondance de _ARTICLE_HEADER_RE."""
    raw = m.group("num")
    if raw:
        raw = re.sub(r"(?<=\d)\s(?=\d)", "", raw)
    return _normalize_article_number(raw or m.group("numsub") or m.group("numprefix") or m.group("num2") or "")


def split_articles(text: str) -> list[ArticleSegment]:
    """Découpe un texte juridique en articles. Si aucun « Article N » détecté, retourne []."""
    if not text:
        return []
    # (début, fin du titre, numéros portés par ce titre)
    heads: list[tuple[int, int, list[str]]] = []
    for m in _ARTICLE_HEADER_RE.finditer(text):
        if _is_internal_reference(text, m.start()):
            continue
        num = header_number(m)
        if num:
            heads.append((m.start(), m.end(), [num]))
    for m in _ARTICLE_RANGE_RE.finditer(text):
        first, last = int(m.group("a")), int(m.group("b"))
        if _is_internal_reference(text, m.start()) or not 0 < last - first <= 60:
            continue
        numbers = range(first, last + 1) if m.group("link") == "à" else (first, last)
        heads.append((m.start(), m.end(), [str(n) for n in numbers]))
    if not heads:
        return []
    heads.sort()

    headings = _find_headings(text)
    segments: list[ArticleSegment] = []
    path: dict[int, str] = {}
    h = 0
    for i, (start, end, numbers) in enumerate(heads):
        while h < len(headings) and headings[h][0] < start:
            _, _, level, label = headings[h]
            path = {k: v for k, v in path.items() if k < level}
            path[level] = label
            h += 1
        stop = heads[i + 1][0] if i + 1 < len(heads) else len(text)
        body = text[end:stop]
        for hs, he, _, _ in reversed(headings[h:]):
            if hs < stop:
                body = body[: hs - end] + body[he - end:]
        body = re.sub(r"\n{3,}", "\n\n", body).strip()
        if not body:
            continue
        for num in numbers:
            # Même numéro et même texte à la suite : article imprimé deux fois.
            if segments and (segments[-1].numero, segments[-1].text) == (num, body):
                continue
            segments.append(ArticleSegment(numero=num, text=body, titre_section=_section_label(path)))
    return segments


def _find_headings(text: str) -> list[tuple[int, int, int, str]]:
    """Titres de structure isolés sur leur ligne : (début, fin, niveau, intitulé)."""
    out: list[tuple[int, int, int, str]] = []
    for m in re.finditer(r"(?m)^[^\n]{1,%d}$" % _HEADING_MAX, text):
        hm = _HEADING_RE.fullmatch(m.group().strip())
        if hm and _is_heading(m.group().strip()):
            kind = re.sub(r"\s?[-‐]\s?", "-", hm.group("kind").lower())
            out.append((m.start(), m.end(), _HEADING_LEVELS[kind], m.group().strip()))
    return out


def _section_label(path: dict[int, str]) -> str | None:
    """« Titre I : … > Chapitre II : … » ; au-delà de 240 caractères, garde le plus précis."""
    parts = [path[k] for k in sorted(path)]
    while len(parts) > 1 and len(" > ".join(parts)) > 240:
        parts.pop(0)
    return " > ".join(parts)[:240] or None


def keep_first_text(segments: list[ArticleSegment]) -> list[ArticleSegment]:
    """Ne garde que le premier acte d'un numéro du Journal officiel.

    Un numéro publie souvent d'autres actes après le code (décret de promulgation,
    loi sans rapport) : leurs articles repartent à 1 et seraient cités comme s'ils
    appartenaient au code. Le dernier article perd aussi les signatures qui suivent.
    """
    cut = next((i for i, s in enumerate(segments) if i >= 5 and s.numero == "1"), len(segments))
    kept = segments[:cut]
    if kept:
        last = kept[-1]
        body = re.split(r"\s*Fait à [A-ZÉ][\w-]+, le ", last.text, maxsplit=1)[0]
        kept[-1] = ArticleSegment(last.numero, body or last.text, last.titre_section)
    return kept


def _normalize_article_number(raw: str) -> str:
    """« 1er » → « 1 » ; « 12 bis » conservé ; « 12-1 » conservé ; espaces normalisés."""
    s = re.sub(r"\s+", " ", raw).strip().lower()
    # Ordinaux collés ou séparés : « 1er », « 1 er », « 2ème », « 2 ème »
    s = re.sub(r"(\d)\s*(?:er|ère|ere|ème|eme)\b", r"\1", s)
    # Préfixe de livre : « P ‐ 816 » (tiret Unicode du PDF) → « p-816 ». On garde
    # le préfixe, sinon l'article P-816 des Procédures fiscales collisionnerait
    # avec l'article 816 d'un autre livre du même code.
    # Idem pour les sous-articles : « 11‐V‐b » → « 11-v-b ».
    s = re.sub(r"\s*[‐\-–]\s*", "-", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def chunk_text(text: str, chunk_size: int = 1200, overlap: int = 200) -> list[str]:
    """Chunker générique (fallback non-juridique). Conservé pour scripts existants."""
    t = re.sub(r"\s+", " ", text).strip()
    if not t:
        return []
    out: list[str] = []
    i = 0
    while i < len(t):
        end = min(len(t), i + chunk_size)
        out.append(t[i:end].strip())
        if end >= len(t):
            break
        i = max(0, end - overlap)
    return [c for c in out if c]


def chunk_long_article(body: str, numero: str, max_chars: int = 1500, overlap: int = 150) -> list[str]:
    """Subdivise un article long en sous-chunks à frontière de phrase quand possible."""
    body = _normalize_spaces(body).strip()
    if len(body) <= max_chars:
        return [body] if body else []

    # Tentative : couper sur "; " ou ". " près de max_chars
    out: list[str] = []
    start = 0
    while start < len(body):
        end = min(len(body), start + max_chars)
        if end < len(body):
            # Cherche la frontière de phrase la plus proche avant end (dans les 200 derniers chars)
            window = body[max(start, end - 200): end]
            # Les articles de définitions (« Au sens de la présente loi, on entend
            # par : -terme : … ») sont des listes à puces sans point final : sans
            # les puces comme frontière, la coupure tombe en plein mot
            # (« torise le contracteur… »). On cherche donc aussi « -x » et « ; ».
            sep_pos = max(
                window.rfind(". "),
                window.rfind("; "),
                window.rfind(" — "),
                window.rfind(" -"),
                window.rfind(" §"),
            )
            if sep_pos <= 0:
                sep_pos = window.rfind(" ")
            if sep_pos > 0:
                end = max(start, end - 200) + sep_pos + 1
        prefix = f"Article {numero} (suite) — " if out else f"Article {numero} — "
        out.append((prefix + body[start:end].strip()).strip())
        if end >= len(body):
            break
        # Le recouvrement repart `overlap` caractères en arrière pour ne pas
        # perdre le contexte à la jointure — mais il tombait en plein mot
        # (« …autorise » → « orise le contracteur… »), ce qui produit un chunk
        # commençant par un fragment illisible, néfaste à l'embedding. On recale
        # la reprise sur la frontière de mot suivante.
        nxt = max(start + 1, end - overlap)
        if 0 < nxt < len(body) and not body[nxt - 1].isspace():
            space = body.find(" ", nxt)
            if space != -1 and space - nxt < overlap:
                nxt = space + 1
        start = nxt
    return [c for c in out if c]


# Au-delà, ni le modèle d'embedding ni le reranker (512 tokens) ne lisent la fin.
PASSAGE_THRESHOLD = 1800
PASSAGE_CHARS = 1500


def passages_for(chunk: Chunk) -> list[str]:
    """Textes à indexer pour un article : un seul, ou plusieurs passages s'il est long.

    Les passages ne se recouvrent pas : mis bout à bout ils redonnent l'article, ce
    que fait le retriever avant de le transmettre au LLM.
    """
    if not chunk.numero_article or len(chunk.text) <= PASSAGE_THRESHOLD:
        return [chunk.text]
    body = chunk.text.removeprefix(passage_prefix(chunk.numero_article))
    return chunk_long_article(body, chunk.numero_article, max_chars=PASSAGE_CHARS, overlap=0)


def passage_prefix(numero: str, part: int = 0) -> str:
    return f"Article {numero} (suite) — " if part else f"Article {numero} — "


def build_chunks_from_articles(
    segments: list[ArticleSegment],
    *,
    base_meta: dict[str, str] | None = None,
    max_chars: int = 1500,
    one_per_article: bool = False,
) -> list[Chunk]:
    """Convertit des ArticleSegment en Chunks prêts pour Chroma.

    Modes :
      - `one_per_article=False` (défaut, legacy) : les articles longs sont
        subdivisés en sous-chunks via `chunk_long_article`.
      - `one_per_article=True` (T2.1) : un Chunk = un article complet, même
        si > max_chars. Le texte intégral est stocké dans Chunk.text ; le
        modèle d'embedding peut tronquer à sa fenêtre (E5-small ~512 tokens),
        mais Chroma retourne le document complet pour le RAG / l'affichage.
    """
    base = dict(base_meta or {})
    out: list[Chunk] = []
    for seg in segments:
        body = _normalize_spaces(seg.text).strip()
        if not body:
            continue

        if one_per_article:
            out.append(
                Chunk(
                    text=f"Article {seg.numero} — {body}",
                    numero_article=seg.numero,
                    titre_section=seg.titre_section,
                    meta=base,
                )
            )
            continue

        if len(body) <= max_chars:
            out.append(
                Chunk(
                    text=f"Article {seg.numero} — {body}",
                    numero_article=seg.numero,
                    titre_section=seg.titre_section,
                    meta=base,
                )
            )
            continue
        for sub in chunk_long_article(body, seg.numero, max_chars=max_chars):
            out.append(
                Chunk(
                    text=sub,
                    numero_article=seg.numero,
                    titre_section=seg.titre_section,
                    meta=base,
                )
            )
    return out


def build_chunks_from_text(
    text: str,
    *,
    base_meta: dict[str, str] | None = None,
    max_chars: int = 1500,
    one_per_article: bool = False,
    first_text_only: bool = False,
) -> list[Chunk]:
    """Pipeline complet : normalise, tente le split article-aware, sinon fallback générique."""
    cleaned = normalize_pdf_text(text)
    if not cleaned:
        return []
    segments = split_articles(cleaned)
    if first_text_only:
        segments = keep_first_text(segments)
    if segments:
        return build_chunks_from_articles(
            segments, base_meta=base_meta, max_chars=max_chars, one_per_article=one_per_article
        )
    # Fallback : pas d'article détecté (préambules, exposé des motifs, doctrine, etc.)
    base = dict(base_meta or {})
    return [
        Chunk(text=c, numero_article=None, titre_section=None, meta=base)
        for c in chunk_text(cleaned, chunk_size=max_chars - 100, overlap=150)
    ]


def extract_pdf_text(data: bytes) -> str:
    """Extraction brute pypdf (conservée pour compat scripts existants)."""
    reader = PdfReader(BytesIO(data))
    parts: list[str] = []
    for page in reader.pages:
        parts.append(page.extract_text() or "")
    return "\n".join(parts).strip()
