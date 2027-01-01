# Backend Ama'IA (FastAPI)

Répond à `POST /api/chat` : recherche dans le corpus, puis un appel à Claude. Fonctionnement : [architecture](../docs/architecture.md).

## Démarrer

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
export ANTHROPIC_API_KEY=...
PYTHONPATH=. uvicorn main:app --reload --port 8000
```

Ou, depuis la racine : `docker compose up backend`. Le corpus doit être ingéré une première fois : `PYTHONPATH=. python3 scripts/ingest_corpus.py --verify`.

## Vérifier

```bash
ruff check . && python3 -m pytest
```

## Où regarder

| Sujet | Emplacement |
|---|---|
| Réglages et valeurs par défaut | `src/config.py` |
| Prompts | `src/agent/prompts.py` |
| Recherche, gate, découpage | `src/rag/` |
| Corpus et sources | [`corpus/README.md`](corpus/README.md) |
| Scripts | [`scripts/README.md`](scripts/README.md) |
| Mesures de qualité | `evals/history.md` |
| Variables de production | [exploitation](../docs/exploitation.md) |
