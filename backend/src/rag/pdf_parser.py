"""Extraction PDF + parsing d'articles pour textes juridiques."""
from __future__ import annotations

import re
from io import BytesIO

from pypdf import PdfReader

from src.rag.chunking import (
    ArticleSegment,
    Chunk,
    build_chunks_from_text,
    keep_first_text,
    normalize_pdf_text,
    split_articles,
)


def extract_pdf_pages(data: bytes, *, extraction_mode: str = "plain") -> list[str]:
    """Texte brut par page (pypdf).

    `extraction_mode` :
      - "plain"  (défaut) : extraction standard, adaptée aux PDF multi-colonnes.
      - "layout" : préserve la disposition spatiale. Indispensable pour les PDF
        dont le texte est justifié par espacement caractère (« L a  C S S »
        au lieu de « La CSS ») — typiquement le Code général des impôts. En mode
        layout les vraies frontières de mots ressortent en espaces multiples,
        recollés ensuite par normalize_pdf_text. À RÉSERVER aux PDF concernés :
        layout mélange les colonnes sur les mises en page sur deux colonnes.
    """
    other_mode = "plain" if extraction_mode == "layout" else "layout"
    pages: list[str] = []
    for page in PdfReader(BytesIO(data)).pages:
        text = _extract(page, extraction_mode) or _extract(page, "plain")
        pages.append(repair_split_words(text, _extract(page, other_mode)))
    return pages


def _extract(page, mode: str) -> str:
    try:
        return page.extract_text(extraction_mode=mode) or ""
    except Exception:
        return ""


def repair_split_words(text: str, witness: str) -> str:
    """Recolle les mots que pypdf a coupés (« f ixé », « Article 20 8 »).

    `witness` est la même page lue dans l'autre mode d'extraction. On ne recolle
    « x y » que si « xy » y figure, et si « x » et « y » n'y sont pas tous deux des mots : le texte n'est
    donc corrigé que sur la foi du PDF, jamais d'un dictionnaire.
    """
    words = witness.split()
    known = set(words)
    pairs = set(zip(words, words[1:], strict=False))
    parts = re.split(r"(\s+)", text)
    i = 0
    while i + 2 < len(parts):
        left, gap, right = parts[i], parts[i + 1], parts[i + 2]
        if (
            left and right and "\n" not in gap
            and left + right in known and (left, right) not in pairs
            and not (left in known and right in known)
        ):
            parts[i: i + 3] = [left + right]
            continue
        i += 2
    return "".join(parts)


def reconstruct_full_text(pages: list[str]) -> str:
    """Concatène les pages avec un séparateur \\n\\n puis normalise (césure, espaces, NBSP)."""
    joined = "\n\n".join(p for p in pages if p)
    return normalize_pdf_text(joined)


def parse_pdf_articles(
    data: bytes, *, extraction_mode: str = "plain", first_text_only: bool = False
) -> list[ArticleSegment]:
    """PDF bytes → liste d'articles structurés (numero, text, titre_section)."""
    pages = extract_pdf_pages(data, extraction_mode=extraction_mode)
    full = reconstruct_full_text(pages)
    segments = split_articles(full)
    return keep_first_text(segments) if first_text_only else segments


def chunks_from_pdf(
    data: bytes,
    *,
    base_meta: dict[str, str] | None = None,
    max_chars: int = 1500,
    one_per_article: bool = False,
    extraction_mode: str = "plain",
    first_text_only: bool = False,
) -> list[Chunk]:
    """Pipeline complet : PDF bytes → chunks Chroma-ready (article-aware ou fallback).

    Si `one_per_article=True` (T2.1), un Chunk = un article complet, même long.
    `extraction_mode` est transmis à extract_pdf_pages (voir sa docstring).
    """
    pages = extract_pdf_pages(data, extraction_mode=extraction_mode)
    full = reconstruct_full_text(pages)
    return build_chunks_from_text(
        full, base_meta=base_meta, max_chars=max_chars, one_per_article=one_per_article,
        first_text_only=first_text_only,
    )
