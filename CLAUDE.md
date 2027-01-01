# CLAUDE.md

Guidance for Claude Code in this repository. Architecture, pages and routes: `docs/architecture.md`. Deployment and debugging: `docs/exploitation.md`. Adding a text: `docs/ajouter-un-texte.md`. Current roadmap: `docs/cadrage/refonte-lexgabon.md`.

## Layout

- **Root**: Next.js 15 (App Router) — public site and API routes that proxy to the backend.
- **`backend/`**: FastAPI — Ama'IA chatbot (RAG + one Anthropic call), Chroma, ingestion scripts. Its URL is never exposed to the browser: only `app/api/*` reads `LEGAL_AGENT_API_BASE_URL`, server-side.
- `docker-compose.yml`: Postgres 16 (pgvector), Meilisearch 1.11, backend.

## Commands

```bash
# Front (root)
npm install && cp .env.example .env.local
npm run dev                 # localhost:3000 → /fr or /en
npm run lint && npm run typecheck && npm test && npm run build
npm run db:generate         # migration from lib/db/schema.ts; never edit drizzle/*.sql by hand
npm run db:push             # needs the direct Supabase connection, not the pooler
npm run db:ingest-articles  # backend JSONL → Postgres `articles`
npm run search:index        # legacy: Meilisearch, no longer read by the site
npm run db:seed-domaines    # also db:seed-veille
npm run db:seed-text-versions  # DEMO ONLY: inserts a fictitious law, never in production

# Backend (from backend/)
pip install -r requirements-dev.txt
PYTHONPATH=. uvicorn main:app --reload --port 8000   # needs ANTHROPIC_API_KEY
ruff check . && python3 -m pytest
PYTHONPATH=. python3 scripts/ingest_pdfs.py --skip-duplicates
PYTHONPATH=. python3 scripts/verify_corpus.py
```

`npm run` scripts do **not** load `.env.local`: pass variables explicitly (`DATABASE_URL="..." npm run ...`). Python scripts: `backend/scripts/README.md`. CI runs every check above plus a critical-level `npm audit`.

## Chatbot pipeline

`app/api/chat/route.ts` → `backend/src/routes/chat.py` → `agent/chat_engine.run_chat`:

1. `rag/gate.py` decides deterministically whether the corpus covers the question. If not, retrieval is skipped and the model only words the refusal.
2. `rag/retriever.search`: vector search, lexical re-score, cross-encoder, Haiku query variants. Pool sizes were measured: read `backend/evals/history.md` before changing them.
3. `agent/prompts.build_system_prompt(profile)`: `SYSTEM_PROMPT_FAST`, prefixed for `professionnel` / `etudiant`; `non_juriste` has its own prompt, with no citation at all.
4. `agent/llm.create_text_only`: `ANTHROPIC_MODEL`, then `ANTHROPIC_MODEL_FALLBACK`.
5. Post-processing strips markdown and RAG meta-comments, keeps only cited sources, and sets `quality` flags.

There is deliberately **no tool loop, no streaming, no upload route**. Do not reintroduce them without revisiting the prompt.

### Prompt invariants

`backend/src/agent/prompts.py` is the only source of truth; do not copy the prompt into docs.

- Code depends on these exact strings: `[Article N, <Code>]`, `[Source : …]`, and the final disclaimer (`DISCLAIMER_MARKER_NORMALIZED`).
- Plain text only: `LegalNoteRenderer` does not parse markdown.
- The instruction sent with the excerpts (`chat_engine._format_rag_block`) must agree with the system prompt of the same profile.
- To change a tone, edit `_PROFILE_ADAPTATIONS`, not the shared prompt.

## Chunking

`src/rag/chunking.py` is hand-tuned for French legal PDFs flattened by pypdf. It detects article headers even when glued to the previous word, skips internal references (`l'article 12 ci-dessus`), and normalises numbers (`1er`, `12 bis`, `P-816`). One `Chunk` = one article. Above 1 800 characters, ingestion indexes it as several passages (`passages_for`; metadata `segment`, `part`, `parts`); the retriever keeps the best passage per article, then sends the whole article to the LLM (up to `ARTICLE_MAX_CHARS`, with `[…]` where cut). Never return several passages of one article: they crowd out the top 5.

`premier_texte_seulement: true` in the manifest drops the other acts printed after the code in the same Journal officiel.

After any change to the regex, run `backend/tests/test_chunking.py` and `test_extraction_defects.py`. `code-travail-2021.pdf` must stay at **417 segments / 415 unique numbers** (the annexes restart at Article 1).

## Corpus

- PDFs are declared under `files` in `backend/corpus/pdfs/manifest.yaml`; scraped URLs in `backend/corpus/sources.yaml`, limited to `allowed_domains`.
- Chunk metadata: `citation`, `source_key` (idempotent re-ingestion), `kind`, and when available `numero_article`, `titre_section`, `code`, `reference`, `autorite`, `date`, `slug`, `url`. `SourceItem` (Pydantic) and `SourceList` (React) rely on these names.
- 7 codes, 3 993 passages once re-ingested: travail, impôts, santé, douanes CEMAC, hydrocarbures, marchés publics, communication. Civil, penal, OHADA and the Constitution are missing.

## Front

- **Never export a pure function from a `"use client"` file** for a Server Component: the build passes, SSR fails with `h is not a function`. Put it in `lib/`.
- `Link` from `i18n/navigation.ts` prefixes the locale; use `<a>` for external URLs.
- Every translation key must exist in both `messages/fr.json` and `messages/en.json`, or `next-intl` throws at request time.
- `/api/search` and `/recherche` use **Postgres French full-text search**, one result per article (`lib/search-service.ts`, pure helpers in `lib/search-text.ts`). Accents are folded identically in SQL and JS via `FOLD_FROM`/`FOLD_TO`. The `tsvector` is computed on the fly (~0.8 s for 3 000 articles, no index yet). No article with all words → retry with any word (`relaxed`). Semantic backend silent for 12 s → full-text results with `degraded: true`. Never serve demo results.
- `/textes` and the sitemap come from `listTextes()` (texts with at least one article). `officialMetadata()` hides the placeholder reference/date written at ingestion when the manifest has none.
- Meilisearch is no longer read by the site; `scripts/index-meilisearch.ts` and the docker service are leftovers pending removal. The chatbot does not use this search either: it queries Chroma.
- Supabase is used for auth only, client-side. No route is protected yet.
