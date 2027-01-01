"""Titres de veille : entités HTML décodées, clé d'upsert inchangée."""
from __future__ import annotations

import httpx

from src.routes import veille_scrape as vs


def test_clean_title_decodes_entities():
    assert vs._clean_title("Ministère de l&#039;Artisanat") == "Ministère de l'Artisanat"
    assert vs._clean_title("l&rsquo;adhésion&nbsp;à l’OHADA") == "l’adhésion à l’OHADA"


def test_jo_gabon_keeps_raw_slug():
    page = '<a href="/22740-0353-pr-mtda-/">N° 0353 du Ministère de l&#039;Artisanat</a>'
    transport = httpx.MockTransport(lambda _req: httpx.Response(200, text=page))
    with httpx.Client(transport=transport) as client:
        items, errors = vs._scrape_jo_gabon(client)
    assert errors == []
    assert items[0].titre == "N° 0353 du Ministère de l'Artisanat"
    assert items[0].slug == "jo-ga-" + vs._slugify("N° 0353 du Ministère de l&#039;Artisanat")
