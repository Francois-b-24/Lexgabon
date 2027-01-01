# Historique des mesures de recherche

Une ligne par mesure, puis les conclusions. Détail par question : `last_run.md` pour la dernière mesure, historique git de ce fichier pour les autres.

Scores sur **toutes** les questions du périmètre. R@5 et R@10 sont des moyennes **par domaine**, les autres scores des moyennes par question. Les notes et `last_run.json` donnent le rappel par question, parfois sans celles dont la réponse manque au corpus : d'où de légers écarts. Le jeu de questions a changé aux étapes 7, 8, 10b et au lot 1 corpus : ne pas comparer de part et d'autre.

## Mesures

| mesure | date | questions | R@5 | R@10 | MRR | NDCG@10 | top1 | hors-périmètre vides | bloquées à tort |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Étape 1 — Baseline | 2026-05-28 | 32 | 0.10 | 0.14 | 0.17 | 0.12 | 0.12 | 0/8 | — |
| Étape 1 — Baseline (domaine corrigé) | 2026-05-28 | 32 | 0.10 | 0.14 | 0.17 | 0.12 | 0.12 | 0/8 | — |
| Étape 2 — Citations robustes + logs loguru | 2026-05-28 | 32 | 0.10 | 0.14 | 0.17 | 0.12 | 0.12 | 0/8 | — |
| Étape 3 — E5-base production | 2026-05-28 | 32 | 0.12 | 0.22 | 0.20 | 0.16 | 0.16 | 0/8 | — |
| Étape 4 — Cross-encoder bge-reranker-v2-m3 | 2026-05-28 | 32 | 0.19 | 0.22 | 0.23 | 0.19 | 0.16 | 0/8 | — |
| Étape 5 — Query rewriter Haiku + RRF | 2026-05-28 | 32 | 0.15 | 0.16 | 0.13 | 0.11 | 0.09 | 8/8 | — |
| Étape 5 — RRF pondéré (primaires x2) | 2026-05-28 | 32 | 0.15 | 0.16 | 0.13 | 0.11 | 0.09 | 8/8 | — |
| Étape 5 — RRF avec domain filter sur variantes rewriter | 2026-05-28 | 32 | 0.15 | 0.16 | 0.13 | 0.11 | 0.09 | 8/8 | — |
| Étape 5 — score-max + query rewriter + domain filter | 2026-05-28 | 32 | 0.19 | 0.22 | 0.23 | 0.19 | 0.16 | 0/8 | — |
| Rebaseline — matching (code, article) | 2026-08-13 | 32 | 0.19 | 0.22 | 0.23 | 0.19 | 0.16 | 7/8 | 0/32 |
| Étape 6 — gate lexical déterministe | 2026-08-13 | 32 | 0.19 | 0.22 | 0.23 | 0.19 | 0.16 | 8/8 | 0/32 |
| Étape 6b — gate seul (sentinelle retirée) | 2026-08-13 | 32 | 0.19 | 0.22 | 0.23 | 0.19 | 0.16 | 8/8 | 0/32 |
| Contrôle — sans gate | 2026-08-13 | 32 | 0.19 | 0.22 | 0.23 | 0.19 | 0.16 | 0/8 | 0/32 |
| Étape 7 — gold set élargi (28 hors-périmètre) + enrichissement | 2026-08-13 | 32 | 0.19 | 0.22 | 0.23 | 0.19 | 0.16 | 27/28 | 0/32 |
| Étape 7 — gold set élargi + lexique corrigé | 2026-08-13 | 32 | 0.19 | 0.22 | 0.23 | 0.19 | 0.16 | 27/28 | 0/32 |
| Étape 8 — annotations corrigées + trous de corpus documentés | 2026-08-13 | 32 | 0.37 | 0.40 | 0.37 | 0.32 | 0.25 | 27/28 | 0/32 |
| Étape 9 — contrôle après restauration du pipeline | 2026-08-13 | 32 | 0.37 | 0.40 | 0.37 | 0.32 | 0.25 | 27/28 | 0/32 |
| Étape 10 — chunking corrigé (Livre 5 CGI détecté) | 2026-08-13 | 32 | 0.37 | 0.40 | 0.37 | 0.32 | 0.25 | 27/28 | 0/32 |
| Étape 10b — prescription fiscale réintégrée | 2026-08-13 | 32 | 0.40 | 0.42 | 0.38 | 0.34 | 0.25 | 27/28 | 0/32 |
| Étape 11 — articles-glossaires scindés (max 21k → 1.5k car.) | 2026-08-13 | 32 | 0.33 | 0.35 | 0.33 | 0.29 | 0.25 | 27/28 | 0/32 |
| Étape 11b — retour à one_per_article (contrôle) | 2026-08-13 | 32 | 0.40 | 0.42 | 0.38 | 0.34 | 0.25 | 27/28 | 0/32 |
| Lot 1 corpus — questions corrigées, Code du travail du JO 163 Bis | 2027-01-01 | 42 | 0.62 | 0.64 | 0.63 | 0.58 | 0.50 | 27/28 | 0/42 |
| Lot 2 corpus — découpage réparé, articles longs en passages | 2027-01-01 | 42 | 0.71 | 0.72 | 0.66 | 0.63 | 0.52 | 27/28 | 0/42 |
| Lot 2 corpus — fusion sur le score hybride | 2027-01-01 | 42 | 0.72 | 0.73 | 0.67 | 0.64 | 0.52 | 27/28 | 0/42 |

## Note étape 3 — BGE-M3 résultat final

BGE-M3 benchmark terminé (collection bench locale, 3277 chunks) :

| modèle | R@5 | R@10 | MRR | NDCG@10 | top1 | latence/q |
| --- | --- | --- | --- | --- | --- | --- |
| e5-small | 0.115 | 0.141 | 0.134 | 0.109 | 0.094 | ~29ms |
| **e5-base** ◀ retenu | **0.120** | **0.203** | **0.146** | **0.137** | **0.094** | ~27ms |
| bge-m3 | 0.141 | 0.203 | 0.191 | 0.155 | 0.156 | ~100ms |

BGE-M3 exclu : inférieur à e5-base en Recall@10 et NDCG@10, 3x plus lent,
~2.3 GB RAM (incompatible Render Standard 2 GB). E5-base retenu en production.

## Note étape 6 — gate lexical déterministe

Constat de départ : `cross_domain_empty_rate = 0/8` à **toutes** les étapes 1 à 5.
Aucun gain d'embedding (e5-small → e5-base → bge-m3) ni de reranker n'a jamais
permis au système de dire « ce n'est pas dans le corpus ». La cause est
structurelle : `rag_min_score` s'applique au score normalisé min-max *sur le pool
remonté* (`_hybrid_rescore`), donc il existe toujours un extrait à 1.0 et le
seuil ne peut mathématiquement jamais tout rejeter.

Ce qui NE marche pas : faire porter la preuve d'absence au vocabulaire positif.
Mesuré sur ce gold set — seuil « ≥1 terme reconnu » → 31/32 in-domain mais 3/8
hors-périmètre ; seuil « ≥2 termes » → 8/8 hors-périmètre mais 10 in-domain
cassées. C'est le seuil arbitraire de l'embedding, déplacé vers la taille du
dictionnaire.

Ce qui marche : séparer les deux questions. La preuve d'absence repose sur des
signaux explicites et univoques (juridiction étrangère, code non indexé invoqué,
millésime périmé, marqueur négatif fort), évalués dans un ordre de précédence
strict. La confirmation de présence repose sur le vocabulaire positif, mais une
évidence positive faible ne provoque JAMAIS de refus : `no_term_recognized` est
non bloquant et alimente la boucle d'enrichissement.

| configuration | cross_domain_empty_rate | in_domain_blocked_rate | R@5 |
|---|---|---|---|
| sans gate (`--no-gate`) | 0/8 (0.00) | 0/32 | 0.203 |
| **avec gate** | **8/8 (1.00)** | **0/32** | **0.203** |

`cross_domain_right_reason = 1.00` : chaque refus porte le bon motif, avec les
termes déclencheurs comme trace auditable.

Le recall est **inchangé** — c'est attendu : le gate ne cherche pas mieux, il
prouve une absence. Il ne doit donc pas être jugé sur le recall, seulement sur
sa non-régression.

Note de méthode : le gate est évalué **sans** le `expected_domain` du gold set.
En production le sélecteur front est le plus souvent vide, et l'évaluer avec le
domaine déclaré surestimerait ses performances.

Note de matching : `(code, article)` remplace le numéro nu (809 des 909 numéros
du corpus apparaissent dans plusieurs codes). Mesuré, l'écart est **nul**
(0.203 dans les deux cas) : quand le retrieval trouve le bon numéro, il trouve
aussi le bon code. C'est un garde-fou de correction, pas un correctif de chiffres.

Limite assumée : 8 questions hors-périmètre est un échantillon mince. 8/8
signifie « aucun échec connu », pas « robuste ». Élargir le gold set à ~20
hors-périmètre avant de considérer ce chiffre comme solide.

## Note étape 7 — boucle d'enrichissement + gold set élargi

**Boucle d'enrichissement** (`scripts/propose_lexique_terms.py`). Mise en œuvre de
l'idée de l'expert : se servir de l'embedding pour *construire le dictionnaire*,
pas pour chercher. Pour chaque question où le gate répond `no_term_recognized`,
on lance la passe vectorielle et on extrait les termes faisant le **pont** entre
la question et les passages remontés (présents dans les deux, à la variation
morphologique près). Un terme du corpus absent de la question ne sert à rien pour
le gating — d'où ce filtre.

Résultat sur `hydro-abandon-puits`, seule in-domain non reconnue : le vectoriel
identifie le domaine à 100 %, et propose `hydrocarbures`, `abandon`, `opérateur`,
`obligations`, chacun avec son article justificatif. Validation « juriste » : on
retient `hydrocarbures` et `abandon` (caractéristiques), on écarte `opérateur` et
`obligations` (vocabulaire administratif transverse). La question passe de
`no_term_recognized` à `covered` → **32/32 in-domain reconnues**.

Le script n'écrit jamais dans `lexique.yaml` : il produit
`lexique.propositions.yaml`, chaque terme accompagné de la question déclenchante
et de l'article source. C'est la validation humaine tracée qui rend le lexique
défendable.

**Gold set élargi : 40 → 60 questions, hors-périmètre 8 → 28.** Le 8/8 précédent
était trop optimiste, comme la limite le laissait craindre. Testé à blanc sur 20
questions inédites (formulations indirectes sans le mot « code X », juridictions
Sénégal/Cameroun/Belgique/UE, OHADA/CIMA/COBAC, millésimes sur d'autres codes) :

| passe | bloquées | bon motif |
|---|---|---|
| avant correction | 17/20 | 17/20 |
| après correction du lexique | **19/20** | **20/20** |

Les 3 échecs initiaux étaient des défauts de **contenu**, pas d'architecture :
- `dommage` (communication) et `enfants` (impots/sante/travail) polluaient le
  vocabulaire positif → faisaient croire à tort à une couverture. Retirés.
- `bailleur`, `locataire`, `adoption` manquaient au lexique négatif. Ajoutés.
- `bail` a dû être retiré du négatif : le CGI traite la fiscalité des baux.
  L'invariant `test_negative_lexicon_disjoint_from_positive` l'a détecté et a
  évité de bloquer des questions fiscales légitimes.

**Métriques finales (60 questions)**

| métrique | valeur | cible |
|---|---|---|
| `cross_domain_empty_rate` | **27/28 (0.96)** | ≥ 0.95 |
| `cross_domain_right_reason` | **1.00** | ≥ 0.875 |
| `in_domain_blocked_rate` | **0/32 (0.00)** | 0.00 (dur) |
| Recall@5 in-domain | 0.203 | non-régression |

Le cas non bloqué (`hp-civil-responsabilite`, « qui doit réparer le dommage causé
par la chute d'un mur ») tombe en `no_term_recognized` : non bloquant, donc sans
danger. Le forcer au refus exigerait des marqueurs négatifs trop généraux qui
casseraient des questions légitimes. Le compromis est délibérément placé du côté
de la prudence, et le cas est annoté comme tel dans le gold set.

## Note étape 8 — correction des annotations du gold set

Le Recall@5 de 0.203 mesurait en grande partie la qualité du jeu de test, pas
celle du moteur. Vérification faite en lisant le texte intégral des articles
déclarés « bonne réponse » : **8 annotations sur 32 désignaient des articles
sans rapport avec la question**.

| question | attendait… | qui traite en réalité de | corrigé en |
|---|---|---|---|
| travail-conges-payes | 149-150 | conventions collectives | **222, 224** |
| fiscal-amortissements | 13-14 | (générique) | **38** |
| marche-avance-demarrage | 117-118 | appels d'offres infructueux | **211, 213** |
| marche-resiliation | 137-139 | prestations intellectuelles | **229, 230** |
| sante-vaccination-obligations | 271-272 | compétences des sage-femmes | **516, 521** |
| sante-don-organes | 50-52 | ministère / conseil national | **164, 167** |
| douane-entrepot | 150-152 | (art.152 absent) | **176, 191** |
| hydro-abandon-puits | 115-116 | (non pertinents) | **173** |

Les articles de remplacement ont été trouvés par recherche plein-texte dans le
bon code, puis vérifiés un par un. Exemple : l'art.222 du Code du travail dit
« le travailleur acquiert droit au congé … à raison de deux (2) jours ouvrables
par mois de service effectif » — exactement la question posée.

**4 questions sont hors de portée du moteur** et sont désormais marquées
`known_gap: true`, donc comptées à part :
- `comm-droit-rectification`, `comm-publicite-commerciale`, `comm-presse-ligne` :
  les articles attendus (60-62, 80-81) **n'existent pas** — le PDF du Code de la
  communication indexé s'arrête à l'article 55.
- `fiscal-prescription` : la prescription est bien dans le CGI, mais noyée dans
  l'article 815, **un chunk de 185 666 caractères**.

**Défaut de découpage découvert au passage** : 9 chunks sur 3277 (0,3 %) portent
**16 % du texte total** du corpus. Le plus gros (CGI art.815) fait à lui seul
plus de 10 % du corpus, contre une médiane de 361 caractères. Un tel chunk est
illisible pour un embedding — son vecteur est une moyenne diluée qui ne ressemble
à aucune question précise. C'est une cause structurelle de silence, indépendante
du ranking.

| chunk | taille |
|---|---|
| CGI art.815 | 185 666 car. |
| Hydrocarbures art.9 | 21 196 car. |
| CGI art.271 | 20 091 car. |
| Marché public art.2 | 18 602 car. |
| *(médiane du corpus)* | *361 car.* |

**Métriques après correction**

| périmètre | R@5 | R@10 | MRR |
|---|---|---|---|
| avant correction (32 q) | 0.203 | 0.229 | 0.225 |
| toutes questions (32 q) | 0.375 | — | — |
| **corpus atteignable (28 q)** | **0.429** | **0.458** | **0.419** |

Le moteur est donc **deux fois meilleur** que ce que le chiffre historique
laissait croire : 0.429 contre 0.203, sans qu'une seule ligne du pipeline de
recherche ait été modifiée. Les comparaisons avec les étapes 1 à 7 ne sont plus
valides — c'est une rebaseline.

Refus inchangés : `cross_domain_empty_rate` 27/28, `in_domain_blocked_rate` 0/32.

Prochain levier mesurable : le pool remis au cross-encoder. `_hybrid_rescore`
coupe à 12 les 24 candidats récupérés, donc le reranker ne voit jamais les rangs
13-24 — or plusieurs bons articles s'y trouvent (rangs 7 à 21 constatés). Les
réglages `rag_fetch_pool` / `rag_rerank_pool` ont été ajoutés à `config.py` pour
permettre cette mesure ; **elle n'a pas encore été faite**.

## Note étape 9 — pool du cross-encoder : hypothèse INVALIDÉE

Hypothèse testée : `_hybrid_rescore` coupant à 12 les 24 candidats, le reranker
ne verrait jamais les rangs 13-24, où plusieurs bons articles ont été observés
(rangs 7 à 21). Élargir le pool devait donc améliorer le rappel.

**C'est faux.** Trois mesures successives, sur les 28 questions atteignables :

| configuration | R@5 | R@10 | MRR | s/q |
|---|---|---|---|---|
| **24 / 12 (référence)** | **0.429** | **0.458** | **0.419** | 4.5 |
| fetch 40 / rerank 20 | 0.405 | 0.446 | 0.440 | 5.8 |
| fetch 60 / rerank 30 | 0.405 | 0.446 | 0.440 | 12.5 |
| sortie reranker élargie à 12 | 0.292 | 0.440 | 0.333 | 4.5 |

Trois enseignements :

1. **Élargir le pool dégrade le R@5** (-5.6 %) tout en améliorant le MRR
   (0.419 → 0.440). Le reranker classe mieux le premier résultat quand il voit
   plus de candidats, mais le seuil `rag_min_score` — appliqué au score hybride
   normalisé **min-max sur le pool** — ne coupe alors plus au même endroit.
   Pool et seuil interagissent : on ne peut pas régler l'un sans l'autre.

2. **60/30 donne exactement 40/20** (chiffres identiques au millième). Cause
   trouvée : `merged = merged[:k_eff]` dans `search_expanded` coupe à
   `rag_top_k` = 12 avant le reranker, quelle que soit la taille du pool amont.
   Les réglages `rag_fetch_pool` / `rag_rerank_pool` ajoutés à `config.py`
   n'agissent donc que sur `search_main`, en amont de cette coupe.

3. **Élargir la sortie du reranker est nettement pire** : `top_k_llm` porté de
   6 à 12 fait chuter le R@5 de 0.429 à 0.292 (-32 %), le R@10 restant stable
   (0.440). Le cross-encoder réordonne alors le top-5, et son classement y est
   moins bon que le score hybride. `top_k_llm = 6` n'était pas arbitraire.

**Le pipeline est restauré à l'identique** (24/12, `top_k_llm` = 6) et re-mesuré :
R@5 = 0.429, R@10 = 0.458, MRR = 0.419. Un commentaire d'avertissement a été
ajouté dans `retriever.py` pour éviter qu'on « corrige » ce plafond sans mesurer.

Conclusion pour la suite : le ranking n'est pas le levier. Les gains restants
sont ailleurs — au chunking (9 chunks portent 16 % du corpus, dont un de 185 666
caractères) et au corpus lui-même (Code de la communication tronqué à l'art. 55).

## Note étape 10 — correction du chunking (préfixes de livre)

Diagnostic des 9 chunks géants (0,3 % des chunks portant 16 % du texte) : **deux
causes distinctes**, pas une.

**(a) Bug de détection — corrigé.** Le CGI art.815 (185 666 car.) contenait
encore **336 en-têtes d'article non détectés**, au format `Art.P‐816.‐` : le
Livre 5 « Procédures fiscales » préfixe ses articles d'un `P` et sépare avec un
tiret Unicode `‐` (U+2010). `_ARTICLE_HEADER_RE` exigeait le numéro directement
après `article|art.`, donc tout le livre restait soudé. Le Code de la
communication art.2 (11 en-têtes internes) souffrait du même défaut.

Correction : troisième forme dans `_ARTICLE_HEADER_RE` acceptant un préfixe de
lettre, et `_normalize_article_number` normalisant « P ‐ 816 » → « p-816 ». Le
préfixe est **conservé** dans le numéro : sans lui, l'article P-816 des
Procédures fiscales collisionnerait avec l'article 816 d'un autre livre.

**(b) Articles de définitions — non corrigés, délibérément.** Les 8 autres gros
chunks (Hydrocarbures art.9, CGI art.271, Marché public art.2, Santé art.4…) ne
contiennent aucun en-tête interne : ce sont de véritables articles-glossaires,
longs par nature. L'ingestion utilise `one_per_article=True` (choix T2.1 : un
chunk = un article citable). Les scinder ferait passer le corpus de 2780 à 3037
chunks pour les 5 codes testés, avec un maximum ramené de ~20 000 à ~1 520 car.
Non appliqué ici : cela change l'unité de citation, donc mérite sa propre
mesure.

**Effet mesuré**

| | avant | après |
|---|---|---|
| chunks indexés | 3 277 | **3 613** |
| plus gros chunk | 185 666 car. | **21 196 car.** |
| chunks > 10 000 car. | 9 | 8 |
| articles du Livre 5 (P-xxx) indexés | **0** | **336** |
| médiane | 361 car. | 366 car. |

**Gain concret et vérifié.** `fiscal-prescription` était classée `known_gap`
(insatisfiable). L'article P-872 — « L'action en recouvrement des droits se
prescrit : 1° après un délai de 5 ans… » — est désormais un chunk autonome de
1 281 caractères. La question est réintégrée à l'évaluation, et le moteur la
résout avec **Recall@5 = 1.00** (P-872 et P-992 tous deux dans le top-5).

| périmètre | R@5 | R@10 | MRR |
|---|---|---|---|
| 28 q atteignables (étape 8) | 0.429 | 0.458 | 0.419 |
| **29 q atteignables (étape 10)** | **0.448** | **0.477** | **0.422** |

Invariant de non-régression respecté : `code-travail-2021.pdf` donne toujours
**415 numéros uniques** — 453 segments = 417 articles distincts + 36 suites
d'articles longs, conforme à CLAUDE.md.

Refus inchangés : `cross_domain_empty_rate` 27/28, `in_domain_blocked_rate` 0/32.

Reste hors portée : 3 questions sur le Code de la communication, dont le PDF
indexé s'arrête à l'article 55 (articles 60-62 et 80-81 attendus absents). C'est
un trou de **corpus**, pas de moteur : il faut un PDF complet.

## Note étape 11 — articles-glossaires : découpage TESTÉ et REJETÉ

Hypothèse : les 8 articles de définitions restants (« Au sens de la présente
loi, on entend par : … ») atteignent 21 196 caractères, soit 58x la médiane
(366). Leur vecteur d'embedding est une moyenne diluée sur ~100 définitions,
donc ne ressemble à aucune question précise. Les scinder devait améliorer le
rappel.

**Le découpage fonctionne techniquement, mais dégrade le résultat.**

| | one_per_article=True | scindé |
|---|---|---|
| chunks Chroma | 3 613 | 3 954 |
| plus gros chunk | 21 196 car. | **1 528 car.** |
| chunks > 2 000 car. | 78 | **0** |
| **Recall@5 (29 q)** | **0.448** | **0.362 (-19 %)** |
| Recall@10 | 0.477 | 0.391 |
| MRR | 0.422 | 0.368 |

Cause : les 341 sous-chunks créés sont denses en vocabulaire juridique et
**saturent le top-5**, évinçant les articles courts et précis qui étaient les
bonnes réponses. 14 questions sur 29 tombent à R@5 = 0, dont des cas auparavant
réussis (travail-duree-hebdo, hydro-redevance-miniere). On échange de la
précision contre du volume.

C'est la même leçon qu'à l'étape 9 sur le pool du cross-encoder : **plus de
candidats ne veut pas dire meilleur rappel**. Le réglage d'origine était juste.

Deux corrections de `chunk_long_article` sont CONSERVÉES, car justes
indépendamment de ce choix (elles servent dès qu'un article dépasse max_chars,
notamment sur les 36 suites du Code du travail) :
  - frontières de coupure élargies aux puces « -x » et « §x » : les articles de
    définitions sont des listes sans point final, la coupure tombait en plein mot ;
  - le recouvrement se recale sur la frontière de mot suivante : il repartait
    `overlap` caractères en arrière sans égard aux mots (« …autorise » →
    « orise le contracteur… »), produisant un chunk ouvrant sur un fragment
    illisible.

Deux tests verrouillent ces corrections (`test_long_article_chunks_start_on_word_boundary`,
`test_long_article_keeps_article_number_on_every_part`).

Un commentaire dans `scripts/ingest_pdfs.py` documente le résultat pour éviter
qu'on « corrige » ce point sans re-mesurer.

Note sur les deux artefacts produits : `articles_ingest.jsonl` (upsert SQL,
affichage /textes/) contient les articles ENTIERS via `parse_pdf_articles`,
indépendamment du mode de chunking Chroma. Un juriste lit un article complet ;
l'embedding travaille sur l'unité qui le sert le mieux. Les deux usages sont
distincts et ne doivent pas être confondus.

Index restauré et re-mesuré : R@5 = 0.448, R@10 = 0.477, MRR = 0.422.

## Note — coût et apport du cross-encoder — 2027-01-01

Comparaison question par question, même index (3 613 chunks), 29 questions dont
la réponse est dans le corpus. Query rewriter désactivé (pas de clé API locale),
une seule exécution par configuration, sur Mac.

| | avec (6 extraits) | sans (12 extraits) | écart, IC 95 % bootstrap |
|---|---|---|---|
| Recall@5 | 0.448 | 0.299 | -0.149 [-0.247 ; -0.069] |
| MRR | 0.422 | 0.332 | -0.090 [-0.175 ; -0.010] |
| Rappel sur tous les extraits remis au LLM | 0.477 | 0.517 | +0.040 [0.000 ; +0.092] |
| Texte moyen remis au LLM | 8 700 car. | 17 000 car. | x 2 |
| Durée médiane d'une recherche | 6,1 s | 0,05 s | |
| Pic mémoire | 1 675 Mo | 1 416 Mo | |

Le cross-encoder classe mieux (9 questions perdent en R@5 sans lui, aucune n'y
gagne). Sans lui, le LLM reçoit malgré tout les bons articles aussi souvent, mais
plus bas dans une liste deux fois plus longue. L'effet sur la réponse finale
d'Ama'IA n'a PAS été mesuré. Réglage : `USE_CROSS_ENCODER` ; défaut inchangé.

## Note — lecture du score « Lot 1 corpus » — 2027-01-01

La hausse de 0.448 à 0.651 vient de la CORRECTION DES QUESTIONS, pas du moteur,
qui n'a pas changé. Ne pas comparer ce score aux précédents.

| Recall@5 | avec reclassement | sans |
|---|---|---|
| 29 questions d'origine, réponses corrigées | 0.580 | 0.454 |
| 13 questions ajoutées, plus simples | 0.808 | 0.808 |
| **42 questions** | **0.651** | **0.563** |

Hors périmètre refusées : 27/28. Questions légitimes bloquées : 0/42.
Mesuré sur une copie de l'index où le Code du travail vient du JO n° 163 Bis ;
query rewriter désactivé, une exécution. Trois questions « presse en ligne »,
« droit de rectification », « publicité » retirées : le Code complet de la
communication n'est pas dans le corpus et leurs numéros attendus étaient inventés.
Suivre la ligne des 29 questions d'origine, moins flatteuse que le total.

## Note — lecture du score « Lot 2 corpus » — 2027-01-01

Point de comparaison : 0.651 (note précédente), et non 0.62 du tableau.
Mesuré sur un index temporaire de 3 993 passages ; query rewriter désactivé.

| Recall@5 | avant | après | après, avec chapitre et section dans le texte indexé |
|---|---|---|---|
| avec reclassement | 0.651 | **0.710** | 0.683 |
| sans reclassement | 0.563 | 0.567 | 0.579 |

Écart non établi statistiquement sur 42 questions. Sans reclassement, le
découpage seul ne change presque rien. Piste suivante : `search_expanded` trie
la fusion sur le score vectoriel seul et perd l'apport de BM25 (Travail 195 :
5e au score hybride, puis hors des 12 extraits).

## Note — fusion sur le score hybride — 2027-01-01

`search_expanded` additionne les scores hybrides des variantes au lieu de trier
sur le score vectoriel seul. Même index temporaire, query rewriter désactivé.
Moyennes PAR QUESTION ; le tableau « Mesures » moyenne le rappel PAR DOMAINE,
d'où 0.72 au lieu de 0.734 (et 0.62 au lieu de 0.651 au lot 1).

| | avant | après |
|---|---|---|
| Recall@5 avec reclassement | 0.710 | **0.734** |
| dont 29 questions d'origine | 0.598 | 0.632 |
| Recall@5 sans reclassement | 0.567 | 0.591 |
| Rappel sur les 12 extraits, sans reclassement | 0.762 | 0.786 |
| MRR sans reclassement | 0.525 | 0.608 |

Gain faible : avec reclassement, une seule question change (Travail 195, 0 → 1).
Aucune ne recule. Écart non établi statistiquement. Somme, maximum et RRF sur le
score hybride donnent le même Recall@5 ; la somme a le meilleur MRR.
