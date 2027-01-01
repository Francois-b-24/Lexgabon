# Refonte LexGabon — fiche de cadrage

Validée le 1er janvier 2027. Méthode 4D, niveau complet : un accord par lot.

- **Besoin** : juristes, entreprises et citoyens ne trouvent pas facilement le droit gabonais à jour. Le site existe mais ses fonctions principales sont en panne.
- **Décision** : garder un site, conçu d'abord comme une bibliothèque de droit en ligne. Ama'IA vient en complément.
- **Hors périmètre** : comptes, paiement, WhatsApp, application mobile.
- **Hypothèses** : accès gratuit ; identité bleu et or conservée ; Félicia valide le statut juridique des textes.
- **Critère d'arrêt** : si personne ne peut tenir les textes à jour, réduire le site à quelques codes bien suivis.
- **Toujours soumis à accord** : mise en production, suppression de données, modification de la base.

## Lots

| Lot | Contenu | Terminé quand |
|---|---|---|
| 1. Remise en ordre | Tests, CI, sécurité, code mort, scripts, documentation | Contrôles verts en local et en CI ; aucune vulnérabilité critique |
| 2. Remise en service | Recherche dans Postgres au lieu de Meilisearch, page Textes, backend | « préavis » renvoie des articles ; aucun lien 404 ; Ama'IA répond |
| 3. Nouveau site | Arborescence ci-dessous, design, Next.js 16 | Parcours recherche → article réussi sur mobile |
| 4. Fiabilité | Statut des textes, corpus, qualité des réponses | Recall@5 ≥ 70 % (seuil à confirmer ; 44,8 % au départ) |

## Arborescence cible (lot 3)

- **Accueil** : grande barre de recherche, codes disponibles, nouveautés. ALIN au second plan.
- **Codes et textes** : sommaire, une page par article, date de version, lien officiel.
- **Veille** : conservée, titres nettoyés.
- **Ama'IA** : signalée « bêta », accessible depuis chaque article.
- **À propos** : équipe, méthode, couverture du corpus, confidentialité.
- **Retirés** : compte, connexion, inscription.

## Constats en production (1er janvier 2027)

- L'instance Meilisearch n'existe plus : recherche vide, « — » article affiché.
- Le backend Render ne répond pas en 55 s ; cause à lire dans Render.
- `/textes` liste la veille : ses 9 liens mènent à des 404.
- `loi-demo-finance-2024` (texte fictif) est en base et dans le sitemap.
- `/compte/*` affiche des notes de développement.
- Les titres de la veille contiennent des entités HTML non décodées (`&#039;`).
- La recherche sémantique marque tout texte « en vigueur » (`backend/src/routes/search.py`).

## Passation — lot 1

- **Décisions** : Next 15.5.31 plutôt que 16, plus petit saut qui corrige les failles critiques. `_rrf_fuse` conservée pour comparaison, mais non utilisée.
- **Reste à trancher** : `lib/methodologie-data.ts` n'est plus importé par aucun fichier ; `backend/tests/data/rag_gold.jsonl` n'est ni versionné ni utilisé.
- **Au déploiement** : vérifier `CRON_SECRET` sur Render (même valeur que Vercel), sinon la veille passe sur son flux de secours.

## Passation — lot 2 (partie site)

- **Fait** : recherche Postgres, page Textes, titres de veille. Aucune écriture en base.
- **Décisions** : `tsvector` calculé à la volée (~0,8 s), faute d'accord pour modifier la base. Sans réponse du backend en 12 s, la recherche par sens rend les résultats texte.
- **Écarté** : Meilisearch ; résultats de démonstration en cas de panne.
- **Reste à faire** : Ama'IA (journaux Render) ; accord pour supprimer `loi-demo-finance-2024` et ajouter un index de recherche ; retrait des restes de Meilisearch (`scripts/index-meilisearch.ts`, paquet, docker) ; référence et date officielles du Code des douanes dans `manifest.yaml`.
- **Reprise** : « Lis docs/cadrage/refonte-lexgabon.md et termine le lot 2. »
