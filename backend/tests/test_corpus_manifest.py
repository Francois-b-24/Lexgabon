"""Seuls les PDF déclarés sous `files` entrent dans l'index."""
from __future__ import annotations

import logging
from pathlib import Path

from src.rag.corpus_manifest import load_manifest, select_pdfs

CORPUS = Path(__file__).resolve().parents[1] / "corpus" / "pdfs"


def test_only_declared_files_are_selected(tmp_path, caplog):
    (tmp_path / "manifest.yaml").write_text(
        "files:\n  a.pdf: {slug: a}\n  manquant.pdf: {slug: m}\n"
        "en_attente:\n  b.pdf: {motif: scan}\n"
        "ecartes:\n  c.pdf: {motif: copie}\n",
        encoding="utf-8",
    )
    for name in ("a.pdf", "b.pdf", "c.pdf", "inconnu.pdf"):
        (tmp_path / name).write_bytes(b"%PDF")
    with caplog.at_level(logging.INFO):
        selected = select_pdfs(tmp_path)
    assert [p.rel for p in selected] == ["a.pdf"]
    assert selected[0].meta == {"slug": "a"}
    levels = {r.args[-1]: r.levelname for r in caplog.records}
    assert levels["inconnu.pdf"] == "WARNING"
    assert levels["b.pdf"] == levels["c.pdf"] == "INFO"
    assert levels["manquant.pdf"] == "ERROR"


def test_without_manifest_nothing_is_ingested(tmp_path):
    (tmp_path / "a.pdf").write_bytes(b"%PDF")
    assert select_pdfs(tmp_path) == []


def test_real_manifest_is_consistent():
    retained = load_manifest(CORPUS)
    others = {**load_manifest(CORPUS, "en_attente"), **load_manifest(CORPUS, "ecartes")}
    assert not set(retained) & set(others), "un texte ne peut être retenu et écarté"
    slugs = [m.get("slug") for m in retained.values()]
    assert all(slugs) and len(set(slugs)) == len(slugs), "slug manquant ou en double"
    assert all(m.get("motif") for m in others.values())
    assert [f for f in retained if not (CORPUS / f).is_file()] == []
