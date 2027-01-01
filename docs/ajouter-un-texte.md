# Ajouter un texte au corpus

Commandes Python depuis `backend/`, environnement activé ; commandes `npm` depuis la racine.

## 1. Déposer le PDF

Dans `backend/corpus/pdfs/`, en minuscules avec tirets et sans accents : `code-civil-1972.pdf`. Vérifier que c'est le **texte complet et en vigueur**, pas une loi modificative ni une version retirée par un Journal officiel ultérieur.

Contrôler que le texte est lisible :

```bash
PYTHONPATH=. python3 -c "from src.rag.pdf_parser import parse_pdf_articles as p; print(len(p(open('corpus/pdfs/MON-FICHIER.pdf','rb').read())))"
```

Un code complet donne des centaines d'articles. `0` ou `1` : c'est sans doute un scan, à passer d'abord par `ocrmypdf entree.pdf sortie.pdf`.

## 2. Le déclarer

Dans `backend/corpus/pdfs/manifest.yaml`, sous `files` (champs décrits en tête du fichier). **Seuls les PDF de cette section sont ingérés** ; ranger les autres sous `en_attente` ou `ecartes`, avec un `motif`.

```yaml
  code-civil-1972.pdf:
    slug: "code-civil-1972"       # unique, devient l'adresse de la page
    source_code: "JOG"            # voir lib/sources.ts
    type: "loi"
    domaine: "civil"              # parmi SUPPORTED_DOMAINES, lib/search-service.ts
    titre: "Code civil de la République gabonaise"
    code: "Code civil"            # nom court, repris dans les citations d'Ama'IA
    autorite: "République gabonaise"
    date: "1972-07-29"
    reference: "Loi n° 15/72 du 29 juillet 1972"
```

Pour une nouvelle matière, mettre aussi à jour `corpus/lexique.yaml` : sinon Ama'IA peut continuer à refuser ces questions.

## 3. Ingérer et vérifier

```bash
PYTHONPATH=. python3 scripts/ingest_pdfs.py --skip-duplicates   # Chroma + JSONL, relançable sans risque
PYTHONPATH=. python3 scripts/verify_corpus.py
```

Puis, depuis la racine, pour les pages du site :

```bash
DATABASE_URL="..." npm run db:ingest-articles
DATABASE_URL="..." MEILISEARCH_HOST="..." MEILISEARCH_API_KEY="..." npm run search:index
```

Contrôles : `/fr/textes/<source>/<slug>` affiche les articles, `/fr/recherche` les trouve, et Ama'IA cite `[Article N, <code>]`.

## 4. Mettre en production

1. Fusionner le PDF et le manifeste dans `main` ; Render redéploie.
2. Dans le shell Render, à la racine du backend, relancer `ingest_pdfs.py`. Si la mémoire sature, passer `WARM_RAG_ON_STARTUP=false` pendant l'opération.
3. Relancer les deux commandes `npm` avec les variables de production.

## En cas de problème

| Symptôme | Cause probable |
|---|---|
| Lettres espacées (« L a  l o i ») | Ajouter `extraction_mode: "layout"` au manifeste |
| Articles mal découpés | Mise en page inhabituelle ; lire la section *Chunking* de `CLAUDE.md` avant de toucher à la regex |
| Citation vide | Champ `code` manquant |
| Texte absent d'un filtre | `domaine` absent de `SUPPORTED_DOMAINES` ou des traductions |
