"""Tests de la composition du prompt système par profil utilisateur."""
from __future__ import annotations

from src.agent.chat_engine import _format_rag_block
from src.agent.prompts import (
    SYSTEM_PROMPT_FAST,
    SYSTEM_PROMPT_NON_JURISTE,
    build_system_prompt,
)


def test_no_profile_returns_default_prompt():
    assert build_system_prompt(None) == SYSTEM_PROMPT_FAST


def test_unknown_profile_falls_back_to_default():
    assert build_system_prompt("autre") == SYSTEM_PROMPT_FAST
    assert build_system_prompt("") == SYSTEM_PROMPT_FAST


def test_professionnel_profile_prefixes_pro_block():
    p = build_system_prompt("professionnel")
    assert p.startswith("ADAPTATION AU PROFIL — Professionnel du droit")
    assert SYSTEM_PROMPT_FAST in p


def test_etudiant_profile_prefixes_student_block():
    p = build_system_prompt("etudiant")
    assert p.startswith("ADAPTATION AU PROFIL — Étudiant en droit")
    assert SYSTEM_PROMPT_FAST in p


def test_non_juriste_profile_returns_dedicated_prompt():
    """Le profil non_juriste remplace intégralement le prompt par défaut."""
    p = build_system_prompt("non_juriste")
    assert p == SYSTEM_PROMPT_NON_JURISTE
    # Le disclaimer non-juriste est imposé, pas la phrase juriste.
    assert "ne constitue pas un conseil juridique" in p
    assert "professionnel du droit" in p


def test_profile_block_does_not_override_hard_rules():
    """Les règles dures (périmètre, citations, disclaimer) restent présentes
    pour les profils qui s'appuient sur SYSTEM_PROMPT_FAST."""
    for profile in ("professionnel", "etudiant", None):
        p = build_system_prompt(profile)
        assert "PÉRIMÈTRE STRICT" in p
        assert "[Article N" in p  # règle citation
        assert "ne constitue pas un conseil juridique" in p  # nouveau disclaimer
        assert "INTERDIT" in p  # règle anti-markdown


_ROW = {"text": "Le préavis est de…", "citation": "Code du travail — Article 82", "metadata": {"numero_article": "82"}}


def test_rag_block_never_asks_non_juriste_to_cite():
    """La consigne jointe aux extraits ne doit pas contredire le prompt non_juriste."""
    block = _format_rag_block([_ROW], profile="non_juriste")
    assert "sans les citer" in block
    assert "[Article N" not in block


def test_rag_block_reminds_citation_format_to_other_profiles():
    for profile in ("professionnel", "etudiant", None):
        assert "[Article N" in _format_rag_block([_ROW], profile=profile)


def test_prompts_keep_every_hard_rule():
    """Garde-fou de concision : raccourcir ne doit supprimer aucune règle."""
    communs = ("OHADA, CEMAC, COBAC, CIMA, CIPRES", "Cette question dépasse le périmètre du droit gabonais",
               "N'invente jamais", "INTERDIT", "ne constitue pas un conseil juridique")
    for prompt in (SYSTEM_PROMPT_FAST, SYSTEM_PROMPT_NON_JURISTE):
        for regle in communs:
            assert regle in prompt
    for regle in ("[Article N, ", "[Source : ", "zéro citation", "base documentaire", "Journal officiel"):
        assert regle in SYSTEM_PROMPT_FAST
