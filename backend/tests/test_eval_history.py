"""history.md reçoit une seule ligne par évaluation."""
from pathlib import Path

import pytest

from scripts.eval_retrieval import _history_row, _insert_history_row

HISTORY = Path(__file__).resolve().parents[1] / "evals" / "history.md"


def _q(domaine, recall, **kw):
    return {"type": "in_domain", "domaine": domaine, "recalls": {5: recall, 10: recall},
            "mrr": recall, "ndcg10": recall, "top1": recall == 1, "blocked": False, **kw}


def _cells(row):
    return [c.strip() for c in row.strip("|").split("|")]


def test_scores_et_moyenne_par_domaine():
    results = [_q("travail", 1.0), _q("travail", 1.0), _q("sante", 0.0),
               {"type": "cross", "empty": True}, {"type": "cross", "empty": False}]
    cells = _cells(_history_row(results, "Essai | A\nB"))
    assert cells[0] == "Essai / A B"
    assert cells[2:] == ["3", "0.50", "0.50", "0.67", "0.67", "0.67", "1/2", "0/3"]


def test_valeurs_absentes():
    cells = _cells(_history_row([_q("travail", 1.0, recalls={3: 1.0})], "k=3", no_threshold=True))
    assert cells[0] == "k=3 (sans seuil)"
    assert (cells[3], cells[4], cells[8]) == ("—", "—", "—")
    assert _cells(_history_row([], "vide"))[2:] == ["0"] + ["—"] * 7


def test_ajoute_une_seule_ligne_sans_toucher_aux_notes():
    before = HISTORY.read_text(encoding="utf-8")
    row = _history_row([_q("travail", 1.0)], "Essai")
    after = _insert_history_row(before, row)
    lines = after.splitlines()
    i = lines.index(row)
    assert lines[:i] + lines[i + 1:] == before.splitlines()
    assert lines[i - 1].startswith("|") and lines[i + 1] == ""
    assert row.count("|") == lines[i - 1].count("|")


def test_tableau_introuvable():
    with pytest.raises(ValueError, match="Mesures"):
        _insert_history_row("# Historique\n", "| x |")
