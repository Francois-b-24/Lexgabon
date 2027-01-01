# Scripts backend

À lancer depuis `backend/`, avec `PYTHONPATH=.` (ex. `PYTHONPATH=. python3 scripts/verify_corpus.py`).

| Usage | Script | Rôle | Écrit dans |
|---|---|---|---|
| **Courant** | `ingest_corpus.py` | Pipeline complet : seed, scraping, PDF (`--verify` pour l'audit) | Chroma, `data/` |
| | `ingest_pdfs.py` | Ingère les PDF déclarés dans `corpus/pdfs/manifest.yaml` | Chroma, `data/articles_ingest.jsonl` |
| | `verify_corpus.py` | Audit du corpus : volume, articles, alertes | rien |
| **Étapes du pipeline** | `fetch_official_sources.py` | Télécharge les URL de `corpus/sources.yaml` | `data/scraped_chunks.jsonl` |
| | `build_rag_seed_jsonl.py` | Génère le seed de veille institutionnelle | `data/rag_seed.jsonl` |
| | `ingest_chroma.py` | Charge un fichier JSONL | Chroma |
| | `ingest_rag_seed.py` | Raccourci : génère puis charge le seed | `data/rag_seed.jsonl`, Chroma |
| **Mesure** | `eval_retrieval.py` | Qualité de la recherche sur `evals/gold_set.yaml` | `evals/` |
| | `attest_extraction.py` | Compare le texte indexé au PDF source | sortie standard |
| | `bench_embeddings.py` | Compare des modèles d'embeddings (long) | `data/chroma_bench/`, `evals/` |
| **Lexique du gate** | `bootstrap_lexique.py` | Extrait le vocabulaire discriminant par domaine | `corpus/` |
| | `propose_lexique_terms.py` | Propose des termes, à valider par un juriste | `corpus/` |

Les scripts TypeScript de la racine (`scripts/`) prennent la suite : `npm run db:ingest-articles` charge
`data/articles_ingest.jsonl` dans Postgres, puis `npm run search:index` reconstruit Meilisearch.
