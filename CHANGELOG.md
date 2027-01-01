# Journal des changements

Le détail est dans l'historique git.

## Non publié

- **Recherche** : Postgres remplace Meilisearch ; insensible aux accents, numéro d'article reconnu, extrait centré sur le mot, élargissement si aucun article ne contient tous les mots. Plus aucun résultat de démonstration.
- **Textes** : la page liste les codes réellement consultables et entre dans le menu ; le texte fictif disparaît de la liste et du sitemap.
- **Veille** : entités HTML décodées à l'affichage et dans le scraper.
- **Divers** : titres d'onglet doublés corrigés ; référence et date fictives du Code des douanes masquées.
- **Ama'IA** : prompts raccourcis à règles constantes. Correction d'une consigne contradictoire : le profil non juriste recevait à la fois l'ordre de citer et l'interdiction de citer.
- **Documentation** : regroupée en trois guides (architecture, exploitation, ajouter un texte).
- **Nettoyage** : `lib/methodologie-data.ts` retiré.

## Lot 1, remise en ordre — janvier 2027

- **Sécurité** : Next.js 15.5.31 ; questions et historique plafonnés ; webhook et scraper fermés sans secret ; erreurs internes non divulguées.
- **Qualité** : CI complète, garde-fous de sécurité testés, découpage du Code du travail figé par un test.
- **À faire au déploiement** : définir `CRON_SECRET` sur Render avec la même valeur que sur Vercel.

## Août 2026

- Gate lexical : refus prouvé quand le corpus ne couvre pas la question.
- Livre 5 du Code général des impôts détecté : 336 articles de plus.

## Mai 2026

- **Ama'IA** : réponses en note juridique, sources cliquables, trois profils, suggestions par domaine.
- **Textes** : une page par texte, table `articles`, comparaison de versions.
- **Recherche** : un résultat par article, filtres dans l'URL.
- **Veille** : table `veille_items`, scraper Journal officiel et OHADA, flux RSS, cron quotidien.
- **Site** : sitemap, données structurées, mentions légales et CGU à compléter par un juriste.
