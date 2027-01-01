"""Défauts constatés dans les PDF gabonais (lot 2 du chantier corpus)."""
from __future__ import annotations

from src.rag.chunking import keep_first_text, normalize_pdf_text, split_articles
from src.rag.pdf_parser import repair_split_words


def _nums(text: str) -> list[str]:
    return [s.numero for s in split_articles(normalize_pdf_text(text))]


def test_number_split_by_a_space():
    assert _nums("Article 20 8 : Le taux. Article 2 09 : La redevance. Article 210 : Fin.") == [
        "208", "209", "210",
    ]


def test_plural_header():
    assert _nums("Article 535 : Un. Articles 536 : Deux. Article 537 : Trois.") == ["535", "536", "537"]


def test_typographic_apostrophe_reference_is_not_a_header():
    assert _nums("Article 1 : Les biens visés à l’article 38-1 de l’Acte uniforme. Article 2 : Fin.") == ["1", "2"]


def test_repealed_range_gives_one_segment_per_number():
    segs = split_articles("Art.47.‐ Texte.\n\nArt.48 à 51.‐ (L.F.R.2021) Abrogés\n\nArt.52.‐ Suite.")
    assert [s.numero for s in segs] == ["47", "48", "49", "50", "51", "52"]
    assert segs[0].text == "‐ Texte." or segs[0].text == "Texte."
    assert "Abrogés" in segs[2].text


def test_tax_code_sub_articles_are_separate():
    assert _nums("Art.11.‐ Le bénéfice. Art.11‐V‐b.‐ Amortissement. Art.11‐a.‐ Groupe. Art.12.‐ Fin.") == [
        "11", "11-v-b", "11-a", "12",
    ]


def test_customs_headers_without_punctuation():
    text = 'ARTICLE 15 Le Conseil fixe. ARTICLE 16 (Réservé) ARTICLE 17 "Drawback" le montant. ARTICLE 18 prohibés à.'
    assert _nums(text) == ["15", "16", "17", "18"]


def test_journal_officiel_header_is_removed():
    t = normalize_pdf_text(
        "le présent\n32      JOURNAL OFFICIEL DE LA REPUBLIQUE GABONAIS     18 MAI 2022 - N°163 BIS \ncode\n"
        "15 AVRIL 2026 - N°110 Quinquies JOURNAL OFFICIEL DE LA REPUBLIQUE GABONAISE 35\nsuite"
    )
    assert t == "le présent code suite"


def test_publication_sentence_is_kept():
    s = "sera publiée au Journal Officiel de la République Gabonaise et exécutée."
    assert normalize_pdf_text(s) == s


def test_headings_become_sections_and_leave_the_article():
    text = (
        "Titre I : Du contrat\nChapitre II : De la durée\nArticle 1 : Premier.\n"
        "Section 1 : Du congé de\nmaternité\nArticle 2 : Second vise le\ntitre II ci-dessus.\n"
        "Chapitre III : Du repos\nArticle 3 : Fin."
    )
    a, b, c = split_articles(normalize_pdf_text(text))
    assert a.text == "Premier."
    assert b.titre_section == "Titre I : Du contrat > Chapitre II : De la durée > Section 1 : Du congé de maternité"
    assert b.text == "Second vise le titre II ci-dessus."
    assert c.titre_section == "Titre I : Du contrat > Chapitre III : Du repos"


def test_keep_first_text_drops_following_acts_and_signatures():
    body = "".join(f"Article {i} : Règle {i}. " for i in range(1, 8))
    text = body + "Article 8 : Publiée. Fait à Libreville, le 16 juillet 2019 Décret n° 76. Article 1er : Autre. Article 2 : X."
    segs = keep_first_text(split_articles(text))
    assert [s.numero for s in segs] == [str(i) for i in range(1, 9)]
    assert segs[-1].text == "Publiée."


def test_split_words_are_joined_only_when_the_other_extraction_shows_it():
    assert repair_split_words("est f ixé par d écret à la fin", "est fixé par décret à la fin") == "est fixé par décret à la fin"
    assert repair_split_words("il a fait", "il a fait afait") == "il a fait"
    assert repair_split_words("mot x y", "autre page") == "mot x y"


def test_customs_number_followed_by_a_numbered_paragraph():
    assert _nums("ARTICLE 42 1. Le prix. ARTICLE 43 1. Les frais.") == ["42", "43"]


def test_heading_line_holding_law_text_stays_in_the_article():
    text = "ARTICLE 61\nSECTION 1 - BUREAUX 1. Les formalités sont accomplies.\nARTICLE 62 Fin."
    segs = split_articles(normalize_pdf_text(text))
    assert "Les formalités sont accomplies." in segs[0].text


def test_two_real_words_are_never_joined():
    assert repair_split_words("PRINCIPES ET DU", "PRINCIPES ETDU ET le DU") == "PRINCIPES ET DU"


def test_passages_rebuild_the_article():
    from src.rag.chunking import Chunk, passage_prefix, passages_for

    body = " ".join(f"mot{i}" for i in range(1500))
    parts = passages_for(Chunk(text=passage_prefix("7") + body, numero_article="7"))
    assert len(parts) > 2
    assert " ".join(p.removeprefix(passage_prefix("7", i)) for i, p in enumerate(parts)) == body
    assert passages_for(Chunk(text="Article 8 — court", numero_article="8")) == ["Article 8 — court"]
