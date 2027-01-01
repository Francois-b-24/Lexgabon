# Corpus et découpage — fiche de cadrage

Validée le 1er janvier 2027. Méthode 4D, niveau complet : un accord par lot.

- **Besoin** : Ama'IA doit répondre juste, à partir du bon article en vigueur.
- **À préserver** : les 7 matières, les citations, le refus hors périmètre, les liens vers les articles.
- **Hors périmètre** : Render, base Supabase, design du site, choix du modèle d'IA.
- **Terminé quand** :
  1. aucun passage utile n'est coupé avant d'être transmis à Claude ;
  2. chaque numéro d'article manquant est expliqué ;
  3. au moins 70 % des articles attendus sortent dans les 5 premiers résultats ;
  4. aucune question légitime n'est refusée, et au moins 95 % des questions hors périmètre le sont ;
  5. 30 vraies réponses sont relues, dont une partie par un juriste.
- **Exemple** : « Quel préavis après 2 ans d'ancienneté ? » → 1 mois, art. 82 du Code du travail.
- **Hypothèse** : seuls les fichiers déclarés sous `files` dans le manifeste sont ingérés.

| Lot | Contenu | État |
|---|---|---|
| 1. Mesure et tri | Textes retenus, questions corrigées, score de départ | Fait, réponses validées |
| 2. Extraction et découpage | Numéros d'articles éclatés, en-têtes du JO, chapitres, articles longs, coupure à 900 caractères | Fait |
| 3. Nouveaux textes | Nationalité, fonction publique, aviation, protection sociale (scan) | À autoriser |
| 4. Réponses réelles | 30 questions avec Claude, puis index de production | À autoriser |

## PASSATION — lot 1

**Fait**
- `manifest.yaml` : 7 textes retenus, 5 en attente, 7 écartés, avec le motif.
- `ingest_pdfs.py` n'ingère que les textes retenus et remplace les extraits d'un texte quand son fichier change.
- Code du travail : version du JO n° 163 Bis, qui retire celle du JO n° 139.
- 29 questions corrigées, 13 ajoutées, 3 retirées ; 14 prêtes pour les textes en attente. Chaque réponse porte le passage qui la justifie.

**Score de départ** (42 questions, avec reclassement) : 65,1 %. Sur les 29 questions d'origine : 58,0 %. Le moteur n'a pas changé ; l'ancien 44,8 % était faussé par de mauvaises réponses attendues.

**Décisions et raisons**
- Les questions sur des articles mal découpés (hydrocarbures 208 et 209, impôts 11) comptent comme des échecs : le lot 2 doit les réparer.
- L'index local n'a pas été modifié : il contient encore l'ancien Code du travail.

**Pistes écartées** : scinder les articles longs (Recall@5 de 0,448 à 0,362, ancien jeu).

**Limites**
- 42 questions : un écart de quelques points n'est pas significatif.
- Plusieurs livres du Code des impôts réutilisent les mêmes numéros (11 articles « 8 ») : le score ne les distingue pas.
- Un passage transmis à Claude est coupé à 900 caractères : trouver le bon article ne garantit pas une bonne réponse.

**Reste à trancher**
- Valider [les réponses attendues](corpus-questions-a-valider.md).
- Le PDF « communication » contient trois ordonnances, toutes citées à tort « Code de la communication ».
- Le Code des impôts est cité « 2009 » alors qu'il est à jour de la loi de finances 2025.
- Vérifier que le statut de la fonction publique de 2005 est toujours en vigueur.
- Trouver les versions complètes du Code civil, du Code pénal et du Code de la communication.

**Fichiers** : `backend/corpus/pdfs/manifest.yaml`, `backend/src/rag/corpus_manifest.py`, `backend/scripts/ingest_pdfs.py`, `backend/evals/gold_set.yaml`, `backend/evals/gold_set_en_attente.yaml`, `backend/evals/history.md`.

## PASSATION — lot 2

**Fait**
- Numéros coupés par une espace (« Article 20 8 »), plages abrogées, sous-articles du Code des impôts (11-V-a), titres des douanes : reconnus.
- En-têtes du Journal officiel retirés ; livre, titre, chapitre et section rangés dans `titre_section`.
- Textes étrangers au code écartés par `premier_texte_seulement` : décret sur le Haut-Commissariat à l'Environnement, décrets de promulgation.
- Articles de plus de 1 800 caractères indexés en passages. La recherche garde le meilleur par article, puis transmet l'article entier (6 000 caractères au plus, coupures signalées par « […] »).
- Coupure à 900 caractères supprimée.
- Citations « P-872 » et « 11-V-a » reconnues, donc leurs sources restent affichées.

**Numéros manquants**

| Texte | Avant | Après | Explication |
|---|---|---|---|
| Impôts | 357 | 0 | 816 à 1129 sont imprimés « P-816 » à « P-1129 » |
| Hydrocarbures | 75 | 0 | |
| Douanes | 14 | 0 | |
| Communication | 4 | 0 | |
| Marchés publics | 2 | 0 | |
| Santé | 2 | 1 | l'article 644 est imprimé « 611 » dans le PDF : il sera cité sous ce numéro |
| Travail | 0 | 0 | |

**Score** (42 questions, articles attendus dans les 5 premiers, réécriture de question désactivée)

| | Avant | Après |
|---|---|---|
| Avec reclassement | 65,1 % | 71,0 % |
| Avec reclassement, 29 questions d'origine | 58,0 % | 59,8 % |
| Sans reclassement | 56,3 % | 56,7 % |

Passages justificatifs transmis sans coupure : 49 sur 49 parmi les articles trouvés (sans reclassement).

**Décisions et raisons**
- Titres de chapitre non ajoutés au texte indexé : 68,3 % contre 71,0 %.
- `fiscal-amortissements` attend 11-V-a au lieu de 11 : même passage validé, nouveau numéro.

**Limites**
- L'écart de 6 points porte sur 42 questions : il n'est pas statistiquement établi.
- Le seuil de 70 % n'est atteint qu'avec le reclassement, environ 9 s par recherche sur le Mac. La configuration conseillée pour Render est sans reclassement.
- Cinq questions n'ont aucun article attendu dans les 5 premiers : licenciement pour faute, grève, amortissements, valeur en douane, ouverture d'une pharmacie.
- Aucune réponse réelle de Claude n'a été relue : c'est le lot 4.

**Complément : fusion des résultats.** `search_expanded` triait la fusion sur le score vectoriel seul et perdait le classement par mots-clés. Elle additionne maintenant les scores combinés.

| | Avant lot 2 | Découpage | Découpage et fusion |
|---|---|---|---|
| Avec reclassement | 65,1 % | 71,0 % | 73,4 % |
| Avec reclassement, 29 questions d'origine | 58,0 % | 59,8 % | 63,2 % |
| Sans reclassement | 56,3 % | 56,7 % | 59,1 % |

Gain faible : avec reclassement, seule la question sur la durée du travail (art. 195) change. Aucune ne recule.

**Reste à faire** : ré-ingérer l'index local (`backend/data/chroma` n'a pas été modifié et garde l'ancien découpage), puis lots 3 et 4.

**Fichiers** : `backend/src/rag/chunking.py`, `pdf_parser.py`, `retriever.py`, `backend/src/agent/chat_engine.py`, `backend/scripts/ingest_pdfs.py`, `backend/corpus/pdfs/manifest.yaml`, `backend/tests/test_extraction_defects.py`.
