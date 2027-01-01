"""Sélection des PDF à ingérer, d'après corpus/pdfs/manifest.yaml.

Le manifest fait foi : un PDF présent dans le dossier mais absent de la section
`files` n'entre PAS dans l'index. Sans cette règle, tout fichier déposé là (copie,
version abrogée, document de travail) devenait citable par Ama'IA.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class RetainedPdf:
    path: Path
    rel: str
    meta: dict[str, Any]


def load_manifest(base: Path, section: str = "files") -> dict[str, dict[str, Any]]:
    """Section du manifest (`files`, `en_attente`, `ecartes`), {} si absente."""
    path = base / "manifest.yaml"
    if not path.is_file():
        return {}
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    entries = raw.get(section) if isinstance(raw, dict) else None
    if not isinstance(entries, dict):
        return {}
    return {str(k): (v if isinstance(v, dict) else {}) for k, v in entries.items()}


def select_pdfs(base: Path) -> list[RetainedPdf]:
    """PDF du dossier déclarés dans `files`, triés ; journalise tous les autres."""
    retained = load_manifest(base)
    known = {**load_manifest(base, "en_attente"), **load_manifest(base, "ecartes")}
    out: list[RetainedPdf] = []
    for path in sorted(base.rglob("*.pdf")):
        rel = path.relative_to(base).as_posix()
        if rel in retained:
            out.append(RetainedPdf(path, rel, retained[rel]))
        elif rel in known:
            logger.info("non ingéré (%s) : %s", known[rel].get("motif", "sans motif"), rel)
        else:
            logger.warning("non ingéré, absent du manifest : %s", rel)
    for rel in sorted(set(retained) - {p.rel for p in out}):
        logger.error("déclaré dans le manifest mais introuvable : %s", rel)
    return out
