# LexGabon

Plateforme d'accès au droit gabonais : textes article par article, recherche, veille, et **Ama'IA**, assistant qui répond en citant les textes indexés.

## Démarrer

```bash
npm install
cp .env.example .env.local
npm run dev
```

Le site s'ouvre sur <http://localhost:3000>. Pour Ama'IA, lancer aussi le [backend](backend/README.md).

## Vérifier

```bash
npm run lint && npm run typecheck && npm test && npm run build
```

Backend, depuis `backend/` : `ruff check . && python3 -m pytest`. La CI relance tout à chaque pull request.

## Documentation

| Document | Pour |
|---|---|
| [Architecture](docs/architecture.md) | Comprendre le système, trouver une page ou une route |
| [Exploitation](docs/exploitation.md) | Déployer, vérifier, dépanner |
| [Ajouter un texte](docs/ajouter-un-texte.md) | Enrichir le corpus |
| [Refonte](docs/cadrage/refonte-lexgabon.md) | Lots en cours et décisions |
| [Scripts backend](backend/scripts/README.md) | Ingestion et mesures |
| [Journal des changements](CHANGELOG.md) | Historique |

Projet privé.
