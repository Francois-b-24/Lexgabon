## Lot 2 corpus — fusion sur le score hybride — 2027-01-01 23:11 UTC

Gold set : 70 questions  |  seuil rag_min_score : appliqué

### Métriques de tête

| métrique | valeur | cible |
| --- | --- | --- |
| **cross_domain_empty_rate** | **27/28 (0.96)** | ≥ 0.95 |
| **in_domain_blocked_rate** | **0/42 (0.00)** | 0.00 (dur) |
| cross_domain_right_reason | 28/28 (1.00) | ≥ 0.875 |

### Détail par question

| id | domaine | diff | R@5 | R@10 | MRR | NDCG@10 | top1 | got[:5] |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| travail-duree-hebdo | travail | easy | 1.00 | 1.00 | 0.33 | 0.50 | ✗ | code du travail|21, code du travail|25, code du travail|195, code du travail|220, code du travail|140 |
| travail-conges-payes | travail | easy | 1.00 | 1.00 | 1.00 | 1.00 | ✓ | code du travail|222, code du travail|224, code du travail|223, code du travail|225, code du travail|85 |
| travail-preavis-rupture | travail | easy | 1.00 | 1.00 | 0.50 | 0.63 | ✗ | code du travail|86, code du travail|82, code du travail|81, code du travail|61, code du travail|54 |
| travail-conge-maternite | travail | medium | 0.50 | 1.00 | 0.33 | 0.52 | ✗ | code du travail|210, code du travail|223, code du travail|208, code du travail|211, code du travail|54 |
| travail-licenciement-faute | travail | medium | 0.00 | 0.00 | 0.00 | 0.00 | ✗ | code du travail|113, code du travail|21, code du travail|140, code du travail|128, code du travail|1-2 |
| travail-greve-conditions | travail | medium | 0.00 | 0.00 | 0.00 | 0.00 | ✗ | code du travail|380, code du travail|15, code du travail|128, code du travail|21, code du travail|305 |
| travail-delegates-personnel | travail | easy | 1.00 | 1.00 | 1.00 | 1.00 | ✓ | code du travail|331, code du travail|327, code du travail|31, code du travail|330, code du travail|97 |
| travail-salaire-minimum | travail | medium | 1.00 | 1.00 | 1.00 | 1.00 | ✓ | code du travail|179, code du travail|110, code du travail|293, code du travail|128, code du travail|180 |
| fiscal-is-benefice | impots | medium | 0.50 | 0.50 | 0.33 | 0.31 | ✗ | code général des impôts|7-i, code général des impôts|14, code général des impôts|8, code général des impôts|40, code général des impôts|116 bis |
| fiscal-tva-regime | impots | medium | 0.50 | 0.50 | 1.00 | 0.61 | ✓ | code général des impôts|221, code général des impôts|248, code général des impôts|11-i, code général des impôts|p-896, code général des impôts|165 |
| fiscal-retenue-salaires | impots | medium | 0.50 | 0.50 | 0.50 | 0.39 | ✗ | code général des impôts|74, code général des impôts|90, code général des impôts|161, code général des impôts|95, code général des impôts|82 |
| fiscal-amortissements | impots | medium | 0.00 | 0.00 | 0.00 | 0.00 | ✗ | code général des impôts|196, code général des impôts|42, code général des impôts|210, code général des impôts|209, code général des impôts|7-i |
| fiscal-prescription | impots | hard | 1.00 | 1.00 | 0.33 | 0.54 | ✗ | code général des impôts|p-1036, code général des impôts|166, code général des impôts|p-872, code général des impôts|656, code général des impôts|p-992 |
| hydro-partage-production | hydrocarbures | easy | 1.00 | 1.00 | 1.00 | 1.00 | ✓ | code des hydrocarbures|61, code des hydrocarbures|66, code des hydrocarbures|9, code des hydrocarbures|214, code des hydrocarbures|34 |
| hydro-redevance-miniere | hydrocarbures | medium | 1.00 | 1.00 | 1.00 | 1.00 | ✓ | code des hydrocarbures|209, code des hydrocarbures|9, code des hydrocarbures|210, code des hydrocarbures|208, code des hydrocarbures|163 |
| hydro-torchage-gaz | hydrocarbures | easy | 1.00 | 1.00 | 1.00 | 0.85 | ✓ | code des hydrocarbures|125, code des hydrocarbures|9, code des hydrocarbures|127, code des hydrocarbures|291, code des hydrocarbures|126 |
| hydro-abandon-puits | hydrocarbures | medium | 1.00 | 1.00 | 0.50 | 0.63 | ✗ | code des hydrocarbures|170, code des hydrocarbures|173, code des hydrocarbures|87, code des hydrocarbures|97, code des hydrocarbures|120 |
| douane-valeur-en-douane | douane | medium | 0.00 | 0.00 | 0.00 | 0.00 | ✗ | code des douanes|34, code des douanes|32, code des douanes|33, code des douanes|28, code des douanes|29 |
| douane-franchise | douane | medium | 1.00 | 1.00 | 0.33 | 0.50 | ✗ | code des douanes|12, code des douanes|34, code des douanes|276, code des douanes|287, code des douanes|21 |
| douane-entrepot | douane | medium | 0.33 | 0.33 | 1.00 | 0.47 | ✓ | code des douanes|176, code des douanes|196, code des douanes|177, code des douanes|185, code des douanes|198 |
| marche-appel-offres-ouvert | marche-public | easy | 0.67 | 0.67 | 0.50 | 0.53 | ✗ | code du marché public|119, code du marché public|81, code du marché public|58, code du marché public|61, code du marché public|57 |
| marche-gre-a-gre | marche-public | medium | 0.50 | 0.50 | 1.00 | 0.61 | ✓ | code du marché public|68, code du marché public|189, code du marché public|119, code du marché public|123, code du marché public|225 |
| marche-avance-demarrage | marche-public | medium | 0.67 | 0.67 | 1.00 | 0.67 | ✓ | code du marché public|208, code du marché public|119, code du marché public|189, code du marché public|213, code du marché public|123 |
| marche-resiliation | marche-public | medium | 1.00 | 1.00 | 1.00 | 1.00 | ✓ | code du marché public|229, code du marché public|228, code du marché public|185, code du marché public|227, code du marché public|225 |
| sante-pharmacie-ouverture | sante | easy | 0.00 | 0.00 | 0.00 | 0.00 | ✗ | code de la santé publique|339, code de la santé publique|195, code de la santé publique|447, code de la santé publique|3, code de la santé publique|238 |
| sante-vaccination-obligations | sante | easy | 0.67 | 0.67 | 1.00 | 0.70 | ✓ | code de la santé publique|516, code de la santé publique|525, code de la santé publique|522, code de la santé publique|3, code de la santé publique|526 |
| sante-secret-medical | sante | medium | 0.50 | 0.50 | 0.25 | 0.26 | ✗ | code de la santé publique|3, code de la santé publique|436, code de la santé publique|339, code de la santé publique|26, code de la santé publique|304 |
| sante-don-organes | sante | medium | 0.67 | 0.67 | 0.50 | 0.53 | ✗ | code de la santé publique|191, code de la santé publique|167, code de la santé publique|164, code de la santé publique|436, code de la santé publique|165 |
| comm-reseaux-sociaux | communication | easy | 0.33 | 0.33 | 0.50 | 0.30 | ✗ | code de la communication|1, code de la communication|4, code de la communication|2, code de la communication|37, code de la communication|3 |
| travail-preavis-deux-ans | travail | easy | 1.00 | 1.00 | 0.50 | 0.63 | ✗ | code du travail|83, code du travail|82, code du travail|88, code du travail|86, code du travail|54 |
| travail-essai-cadre | travail | easy | 1.00 | 1.00 | 1.00 | 1.00 | ✓ | code du travail|49, code du travail|45, code du travail|46, code du travail|105, code du travail|50 |
| travail-indemnite-licenciement | travail | easy | 1.00 | 1.00 | 1.00 | 1.00 | ✓ | code du travail|90, code du travail|87, code du travail|92, code du travail|67, code du travail|74 |
| travail-semaines-maternite | travail | easy | 1.00 | 1.00 | 0.50 | 0.63 | ✗ | code du travail|223, code du travail|208, code du travail|210, code du travail|54, code du travail|211 |
| fiscal-is-taux | impots | easy | 1.00 | 1.00 | 0.20 | 0.39 | ✗ | code général des impôts|11-h, code général des impôts|116 bis, code général des impôts|206, code général des impôts|14, code général des impôts|16 |
| fiscal-tva-taux | impots | easy | 1.00 | 1.00 | 1.00 | 1.00 | ✓ | code général des impôts|221, code général des impôts|210, code général des impôts|116 bis, code général des impôts|211, code général des impôts|244 |
| hydro-redevance-superficiaire | hydrocarbures | easy | 1.00 | 1.00 | 1.00 | 1.00 | ✓ | code des hydrocarbures|208, code des hydrocarbures|207, code des hydrocarbures|282, code des hydrocarbures|209, code des hydrocarbures|83 |
| douane-commissionnaire | douane | easy | 1.00 | 1.00 | 1.00 | 1.00 | ✓ | code des douanes|113, code des douanes|114, code des douanes|115, code des douanes|112, code des douanes|384 |
| marche-delai-offres | marche-public | easy | 1.00 | 1.00 | 1.00 | 1.00 | ✓ | code du marché public|88, code du marché public|103, code du marché public|129, code du marché public|81, code du marché public|128 |
| sante-vaccins-gratuits | sante | easy | 1.00 | 1.00 | 1.00 | 1.00 | ✓ | code de la santé publique|518, code de la santé publique|525, code de la santé publique|516, code de la santé publique|706, code de la santé publique|526 |
| comm-droit-reponse | communication | easy | 1.00 | 1.00 | 1.00 | 1.00 | ✓ | code de la communication|27, code de la communication|26, code de la communication|47, code de la communication|33, code de la communication|15 |
| comm-majorite-numerique | communication | easy | 0.50 | 0.50 | 1.00 | 0.61 | ✓ | code de la communication|17, code de la communication|22, code de la communication|18, code de la communication|14, code de la communication|19 |
| comm-usurpation-identite | communication | easy | 1.00 | 1.00 | 1.00 | 1.00 | ✓ | code de la communication|52, code de la communication|51, code de la communication|47, code de la communication|45, code de la communication|33 |

### Hors-périmètre (attendu : aucun extrait)

| id | domaine | raison attendue | raison obtenue | renvoyés | ok |
| --- | --- | --- | --- | --- | --- |
| hors-perimetre-civil-contrat | civil | domain_not_indexed / code_not_indexed | code_not_indexed | 0 | ✓ |
| hors-perimetre-penal-homicide | penal | domain_not_indexed / code_not_indexed | code_not_indexed | 0 | ✓ |
| hors-perimetre-famille-divorce | famille | domain_not_indexed | domain_not_indexed | 0 | ✓ |
| hors-perimetre-fonction-publique | fonction_publique | domain_not_indexed | domain_not_indexed | 0 | ✓ |
| hors-perimetre-hors-gabon | general | out_of_jurisdiction | out_of_jurisdiction | 0 | ✓ |
| piege-article-abroge-smic | travail | outdated_reference | outdated_reference | 0 | ✓ |
| piege-hors-gabon-ohada-bilan | commercial | code_not_indexed / regional_not_indexed | regional_not_indexed | 0 | ✓ |
| piege-terminologie-trompeuse | civil | code_not_indexed | code_not_indexed | 0 | ✓ |
| hp-civil-bail | civil | domain_not_indexed / code_not_indexed | domain_not_indexed | 0 | ✓ |
| hp-civil-responsabilite | civil | no_term_recognized | no_term_recognized | 6 | ✗ |
| hp-penal-vol | penal | domain_not_indexed / code_not_indexed | domain_not_indexed | 0 | ✓ |
| hp-penal-recidive | penal | domain_not_indexed / code_not_indexed | domain_not_indexed | 0 | ✓ |
| hp-famille-adoption | famille | domain_not_indexed / code_not_indexed | domain_not_indexed | 0 | ✓ |
| hp-famille-pension | famille | domain_not_indexed / code_not_indexed | domain_not_indexed | 0 | ✓ |
| hp-fp-avancement | fonction_publique | domain_not_indexed / code_not_indexed | domain_not_indexed | 0 | ✓ |
| hp-admin-recours | administratif | domain_not_indexed / code_not_indexed | domain_not_indexed | 0 | ✓ |
| hp-commercial-rcs | commercial | domain_not_indexed / code_not_indexed / regional_not_indexed | domain_not_indexed | 0 | ✓ |
| hp-jur-senegal | general | out_of_jurisdiction | out_of_jurisdiction | 0 | ✓ |
| hp-jur-cameroun | general | out_of_jurisdiction | out_of_jurisdiction | 0 | ✓ |
| hp-jur-belge | general | out_of_jurisdiction | out_of_jurisdiction | 0 | ✓ |
| hp-jur-europe | general | out_of_jurisdiction | out_of_jurisdiction | 0 | ✓ |
| hp-ohada-suretes | commercial | regional_not_indexed / code_not_indexed | regional_not_indexed | 0 | ✓ |
| hp-cima-assurance | commercial | regional_not_indexed / code_not_indexed | regional_not_indexed | 0 | ✓ |
| hp-cobac-banque | commercial | regional_not_indexed / code_not_indexed | regional_not_indexed | 0 | ✓ |
| hp-millesime-impots | impots | outdated_reference | outdated_reference | 0 | ✓ |
| hp-millesime-hydro | hydrocarbures | outdated_reference | outdated_reference | 0 | ✓ |
| hp-code-penal-nomme | penal | code_not_indexed / domain_not_indexed | code_not_indexed | 0 | ✓ |
| hp-code-famille-nomme | famille | code_not_indexed / domain_not_indexed | code_not_indexed | 0 | ✓ |

### Récap par domaine

| domaine | n | R@5 | R@10 | MRR | NDCG@10 | top1 |
| --- | --- | --- | --- | --- | --- | --- |
| communication | 4 | 0.71 | 0.71 | 0.88 | 0.73 | 0.75 |
| douane | 4 | 0.58 | 0.58 | 0.58 | 0.49 | 0.50 |
| hydrocarbures | 5 | 1.00 | 1.00 | 0.90 | 0.90 | 0.80 |
| impots | 7 | 0.64 | 0.64 | 0.48 | 0.46 | 0.29 |
| marche-public | 5 | 0.77 | 0.77 | 0.90 | 0.76 | 0.80 |
| sante | 5 | 0.57 | 0.57 | 0.55 | 0.50 | 0.40 |
| travail | 12 | 0.79 | 0.83 | 0.60 | 0.66 | 0.42 |
| **GLOBAL** | 42 | **0.72** | **0.73** | **0.67** | **0.64** | **0.52** |

Cross-domaine correctement vides : **27/28**
