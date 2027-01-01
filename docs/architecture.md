# Architecture

Le navigateur ne parle qu'à Next.js (Vercel). Next.js lit Postgres et Meilisearch, et relaie les questions au backend Python (Render), dont l'URL n'est jamais exposée.

```
Navigateur ─► Next.js (Vercel) ─┬─► Postgres (Supabase) : textes, articles, veille
                                ├─► Meilisearch : index `articles`, recherche plein texte
                                └─► FastAPI (Render) ─┬─► Chroma : 1 vecteur par article
                                                      └─► API Anthropic
```

| Couche | Technologie | Où |
|---|---|---|
| Site et routes API | Next.js 15, TypeScript strict, Tailwind, `next-intl` (fr, en) | `app/`, `components/`, `lib/`, `messages/` |
| Données | Postgres + pgvector, Drizzle | `lib/db/schema.ts`, migrations dans `drizzle/` |
| Recherche | Meilisearch 1.11, un document par article | `lib/search-service.ts`, `scripts/index-meilisearch.ts` |
| Ama'IA | FastAPI, Chroma, `multilingual-e5-base`, Claude | `backend/src/` |
| Veille | Vercel Cron à 03:00 UTC, scraper backend | `app/api/ingest/cron/`, `backend/src/routes/veille_scrape.py` |

## Parcours d'une question à Ama'IA

1. `app/api/chat/route.ts` limite le débit par IP, puis relaie à `POST /api/chat` du backend.
2. **Gate lexical** (`rag/gate.py`) : si le corpus ne couvre pas la question (autre pays, code non indexé…), la recherche est sautée et le modèle n'a plus qu'à énoncer le refus.
3. **Recherche** (`rag/retriever.py`) : 24 candidats vectoriels, re-score lexical à 12, puis cross-encoder. Un modèle léger reformule aussi la question.
4. **Un seul appel** au modèle avec le prompt du profil (`agent/prompts.py`). Modèle de secours en cas d'échec.
5. **Nettoyage** : markdown et commentaires techniques retirés, citations reliées aux sources. Seules les sources citées sont renvoyées.
6. `LegalNoteRenderer` affiche la réponse ; un clic sur une référence ouvre l'article.

Le profil « non juriste » a son propre prompt : aucune citation, aucune source affichée.

## Parcours d'un texte

```
PDF + manifest.yaml ─► ingest_pdfs.py ─┬─► Chroma
                                       └─► articles_ingest.jsonl ─► Postgres ─► Meilisearch
```

Mode d'emploi : [ajouter-un-texte.md](ajouter-un-texte.md).

## Pages

| Page | Rôle | Fichier principal (`app/[locale]/`) |
|---|---|---|
| `/` | Accueil et chiffres (`lib/landing-stats.ts`) | `(marketing)/page.tsx` |
| `/a-propos`, `/cgu`, `/mentions-legales` | Contenu dans `messages/*.json` | `(marketing)/` |
| `/recherche` | Plein texte ou par sens, filtres dans l'URL | `(app)/recherche/` |
| `/textes` | Liste ; affiche encore la veille (défaut connu, lot 2) | `(app)/textes/` |
| `/textes/[source]/[slug]` | Texte article par article, ancres `#article-N` | `(app)/textes/[source]/[slug]/` |
| `…/comparer` | Différences entre deux versions (`lib/text-diff.ts`) | `…/comparer/` |
| `/chatbot` (`/amaia` y redirige) | Ama'IA | `(app)/chatbot/`, `components/chatbot/` |
| `/veille`, `/veille/rss.xml` | Veille et flux RSS | `(app)/veille/` |
| `/compte/*`, `/connexion`, `/inscription` | Ébauches, retrait prévu au lot 3 | `(app)/compte/`, `(auth)/` |

## Routes API

| Route | Accès | Rôle |
|---|---|---|
| `POST /api/chat` | Débit limité | Relais vers Ama'IA, 300 s maximum |
| `GET /api/chat/health` | Public | État du backend, avec diagnostic |
| `GET /api/search` | Débit limité | Recherche ; `mode=semantic` passe par le backend |
| `GET /api/articles` | Débit limité | Un article, par `slug` et `numero` |
| `GET /api/ingest/cron` | `CRON_SECRET` | Mise à jour de la veille |
| `POST /api/webhooks/supabase` | `SUPABASE_WEBHOOK_SECRET` | 503 sans secret |

Backend : `POST /api/chat`, `POST /api/search-semantic`, `GET /api/corpus/status`, `POST /api/veille/scrape` (`CRON_SECRET`), `GET /health`.

## Choix structurants

- **Backend Python séparé** : Chroma et les modèles d'embeddings demandent Python et plus de 1 Go de mémoire, ce qui exclut les fonctions Vercel.
- **Un article = une unité** dans les trois bases : c'est ce qu'un juriste cite. Découper les articles longs a été mesuré et dégrade la recherche (étape 11 de `backend/evals/history.md`).
- **Un appel, sans agent ni streaming** : plus prévisible, moins cher, et la réponse peut être corrigée avant affichage.
- **Profil sans compte** : cookie et `localStorage` ; il ajuste le prompt, ce n'est pas une identité.
- **Mode dégradé** : si Postgres ou Meilisearch tombe, la veille et la recherche utilisent le flux statique `OFFICIAL_VEILLE_FEED` ; si Render tombe, Ama'IA affiche un message.

## Pistes non planifiées

Les priorités sont dans la [fiche de refonte](cadrage/refonte-lexgabon.md). Restent en réserve : suivi des erreurs (Sentry), test navigateur recherche → article, mesure d'usage sans stocker les questions en clair, streaming des réponses, cache des questions fréquentes, consultation hors ligne.
