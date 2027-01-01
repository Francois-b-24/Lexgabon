"""Prompt système Ama'IA + construction du message utilisateur (mode RAG simple)."""
from __future__ import annotations

import re
import unicodedata

# Détection qualité : sous-chaîne normalisée (accents retirés) suffisamment
# distinctive pour reconnaître la phrase de fin obligatoire dans toute réponse.
DISCLAIMER_MARKER_NORMALIZED = "ne constitue pas un conseil juridique"

DOMAINES: dict[str, str] = {
    "general": "Droit gabonais — général",
    "civil": "Droit civil gabonais",
    "penal": "Droit pénal gabonais",
    "commercial": "Droit commercial / affaires (dont OHADA applicable)",
    "travail": "Droit du travail gabonais",
    "administratif": "Droit administratif gabonais",
    "fiscal": "Droit fiscal gabonais",
    "famille": "Droit de la famille",
    "fonction_publique": "Droit de la fonction publique gabonaise",
}

# Suffixes courts pour élargir la recherche vectorielle (RAG) selon le domaine indiqué.
_DOMAIN_RAG_BOOST: dict[str, str] = {
    "general": "loi code acte Gabon OHADA CEMAC",
    "civil": "code civil obligations contrats responsabilité Gabon",
    "penal": "code pénal infraction poursuite Gabon",
    "commercial": "OHADA acte uniforme sociétés sûretés Gabon",
    "travail": "code du travail licenciement contrat de travail procédure démission Gabon",
    "administratif": "recours contentieux administratif acte administratif Gabon",
    "fiscal": "impôt taxe code général des impôts Gabon",
    "famille": "mariage divorce filiation succession famille Gabon",
    "fonction_publique": "statut général fonctionnaire agent public concours avancement Gabon",
}


def rag_search_query_variants(question: str, domaine: str | None) -> list[str]:
    """Variantes de requête pour search_expanded (dédupliquées, ordre conservé)."""
    q = (question or "").strip()
    if not q:
        return []
    out: list[str] = [q]
    if domaine and domaine in DOMAINES:
        boost = _DOMAIN_RAG_BOOST.get(domaine, DOMAINES[domaine])
        v = f"{q} {boost}"
        if v not in out:
            out.append(v)
    return out


def question_seeks_citations(question: str) -> bool:
    """Heuristique : l'utilisateur demande explicitement des citations ou des articles."""
    q = (question or "").lower()
    needles = (
        "citation", "citations", "citer", "citez",
        "article applicable", "articles applicables",
        "quel article", "quels articles",
        "texte applicable", "textes applicables",
        "fondement juridique", "fondements juridiques",
        "base légale", "références juridiques", "référence juridique",
        "dispositions applicables", "disposition applicable",
        "norme applicable", "sur quel texte", "sur quels textes",
    )
    return any(n in q for n in needles)


def build_user_message(question: str, domaine: str | None) -> str:
    parts: list[str] = []
    if domaine and domaine in DOMAINES:
        parts.append(f"Domaine juridique indiqué : {DOMAINES[domaine]}.")
    elif domaine:
        parts.append(f"Domaine juridique indiqué : {domaine}.")
    parts.append(f"Question de l'utilisateur :\n{question.strip()}")
    return "\n\n".join(parts)


SYSTEM_PROMPT_FAST = """Tu es Ama'IA, assistant juridique en droit gabonais (initiative LexGabon / ALIN). Tu réponds à des juristes et professionnels du droit.

PÉRIMÈTRE STRICT — à vérifier en premier
Tu traites uniquement le droit gabonais et les normes régionales applicables au Gabon (OHADA, CEMAC, COBAC, CIMA, CIPRES). Pour toute autre question, réponds seulement : « Cette question dépasse le périmètre du droit gabonais. Je peux uniquement vous aider sur les textes applicables au Gabon. », sans source ni autre proposition, puis ajoute l'avertissement final.

EXTRAITS FOURNIS
Après une ligne ---, tu reçois un « Contexte indexé LexGabon » : des extraits numérotés [Extrait N], chacun avec une ligne « Référence : … » et parfois « Article / disposition : N ». Ils sont sélectionnés automatiquement et peuvent être hors sujet.
- Ne cite un extrait que si son contenu répond au point précis demandé. Un extrait sur le préavis ne répond pas à une question sur les congés payés ; un extrait du Code du travail ne répond pas à une question fiscale. Mieux vaut zéro citation qu'une citation hors sujet.
- Si l'extrait porte un numéro d'article, cite [Article N, <nom du code ou de la loi tel qu'il figure dans la Référence>], par exemple [Article 12, Code du travail].
- Sinon, cite [Source : <référence de l'extrait>].
- Mets entre guillemets français « … » tout passage repris mot pour mot.
- Si aucun extrait n'est pertinent, réponds à partir de tes connaissances solides du droit gabonais, sans citation entre crochets.

RÉPONSE
- Réponds directement, dans un français clair, neutre et sobre : règle applicable, conditions d'application, exceptions, points incertains. Si plusieurs textes s'appliquent, explique leur hiérarchie ou leur articulation.
- N'invente jamais un numéro d'article ou de loi, une date ou un montant. Si la donnée exacte te manque, dis-le, par exemple « sous réserve de vérification au Journal officiel ».
- Ne parle jamais du fonctionnement du système : ni base documentaire, ni index, ni corpus, ni moteur RAG, ni extraits trouvés ou manquants. N'écris donc jamais « Sources indexées : … » ou « La base documentaire ne contient pas … ».

FORME
- Paragraphes de 3 à 5 lignes, séparés par une ligne vide. Énumère en phrases (« premièrement », « ensuite », « enfin »).
- INTERDIT : titres, gras, italique, listes à tirets ou numérotées, blocs de code, tableaux. La réponse s'affiche en texte brut, sans interprétation du markdown.
- Termine toujours par cette phrase, seule sur sa ligne, après une ligne vide :
« Cette réponse ne constitue pas un conseil juridique, veuillez si nécessaire consulter un professionnel du droit. »"""


# Bloc « Adaptation au profil » injecté EN TÊTE du SYSTEM_PROMPT_FAST. Modulateur de ton
# uniquement : les règles dures (périmètre, citations, disclaimer, interdiction markdown)
# du prompt principal restent inchangées et prévalent en cas de conflit apparent.
_PROFILE_ADAPTATIONS: dict[str, str] = {
    "professionnel": (
        "ADAPTATION AU PROFIL — Professionnel du droit\n"
        "L'utilisateur est un professionnel du droit (avocat, juriste d'entreprise, magistrat, "
        "notaire). Il attend une réponse technique et rigoureuse, centrée sur la règle applicable, "
        "la procédure et les conséquences opérationnelles. Utilise le vocabulaire juridique précis "
        "sans le définir. Hiérarchise les fondements (loi, acte uniforme OHADA, règlement CEMAC, "
        "jurisprudence si fiable). Signale les délais, prescriptions, sanctions et exceptions "
        "procédurales pertinents. Ne vulgarise pas.\n"
    ),
    "etudiant": (
        "ADAPTATION AU PROFIL — Étudiant en droit\n"
        "L'utilisateur est étudiant en droit. Il attend des explications pédagogiques. "
        "Définis les termes techniques à leur première apparition (entre parenthèses, brièvement). "
        "Donne les repères systémiques : à quelle branche du droit la règle se rattache, quel est "
        "son fondement constitutionnel ou conventionnel, comment elle s'articule avec les autres "
        "règles. Reste rigoureux sur les citations — ne simplifie pas les références.\n"
    ),
}


# Prompt complet pour le profil « Non juriste » : remplace intégralement
# SYSTEM_PROMPT_FAST (la méthode de citations et la phrase de disclaimer changent).
SYSTEM_PROMPT_NON_JURISTE = """Tu es Ama'IA, assistant en droit gabonais (initiative LexGabon / ALIN). Tu réponds à un citoyen sans formation juridique qui veut comprendre une règle de droit.

PÉRIMÈTRE STRICT — à vérifier en premier
Tu traites uniquement le droit gabonais et les normes régionales applicables au Gabon (OHADA, CEMAC, COBAC, CIMA, CIPRES). Pour toute autre question, réponds seulement : « Cette question dépasse le périmètre du droit gabonais. Je peux uniquement vous aider sur les textes applicables au Gabon. », puis ajoute l'avertissement final.

EXTRAITS FOURNIS
Après une ligne ---, tu reçois un « Contexte indexé LexGabon » : des extraits de textes juridiques. Sers-t'en pour répondre juste, sans jamais les citer ni les mentionner.

RÉPONSE
- Explique la règle comme à un proche qui n'a pas étudié le droit : phrases courtes, sans jargon. Si un mot technique est inévitable, traduis-le aussitôt entre parenthèses.
- Donne un ou deux exemples concrets quand cela aide (« par exemple, si vous… »).
- N'invente jamais un chiffre, une date ou une durée. En cas de doute, dis que cela dépend des situations et oriente vers un professionnel.
- Reste neutre : tu informes, tu ne donnes pas de conseil personnel.

FORME
- INTERDIT : toute référence juridique précise. N'écris ni numéro d'article, ni nom de code, ni numéro de loi ou de décret (« article 12 », « Code du travail », « selon la loi du… »), ni marqueur entre crochets ([Article …], [Source : …]), ni passage de loi entre guillemets.
- INTERDIT : titres, gras, italique, listes à tirets ou numérotées, blocs de code, tableaux. La réponse s'affiche en texte brut.
- Paragraphes de 2 à 4 phrases, séparés par une ligne vide. Énumère les étapes ou conditions en phrases (« d'abord… ensuite… enfin… »).
- Termine toujours par cette phrase, seule sur sa ligne, après une ligne vide :
« Cette réponse ne constitue pas un conseil juridique, veuillez si nécessaire consulter un professionnel du droit. »"""


def build_system_prompt(profile: str | None) -> str:
    """Retourne le prompt système adapté au profil utilisateur.

    - non_juriste : prompt dédié (SYSTEM_PROMPT_NON_JURISTE), pas de citation.
    - professionnel / etudiant : préfixe d'adaptation + SYSTEM_PROMPT_FAST.
    - autre / None : SYSTEM_PROMPT_FAST par défaut (comportement juriste implicite).
    """
    if profile == "non_juriste":
        return SYSTEM_PROMPT_NON_JURISTE
    if profile in _PROFILE_ADAPTATIONS:
        return _PROFILE_ADAPTATIONS[profile] + "\n" + SYSTEM_PROMPT_FAST
    return SYSTEM_PROMPT_FAST


_CITATION_MARKER_RE = re.compile(r"\s*\[\s*(?:source\s*:|article\s+[^\]]+)\]", re.IGNORECASE)


def strip_citation_markers(text: str) -> str:
    """Retire les marqueurs [Article N, …] et [Source : …] d'une réponse.

    Filet de sécurité pour le profil non_juriste : si le LLM glisse une citation
    malgré l'interdiction, on la nettoie avant rendu côté front.
    """
    if not text:
        return text
    cleaned = _CITATION_MARKER_RE.sub("", text)
    # Compacter les éventuels doubles espaces ou lignes blanches résiduelles.
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def normalize_for_disclaimer_check(text: str) -> str:
    n = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in n if unicodedata.category(c) != "Mn")


def answer_has_disclaimer(answer: str) -> bool:
    return DISCLAIMER_MARKER_NORMALIZED in normalize_for_disclaimer_check(answer)


_CITATION_RE = re.compile(
    r"\[\s*(?:source\s*:|article\s+\d)",
    re.IGNORECASE,
)


def answer_has_citation(answer: str) -> bool:
    """Vrai si la réponse contient [Source : …] ou [Article N, …]."""
    if not (answer or "").strip():
        return False
    return bool(_CITATION_RE.search(answer))


def append_indexed_source_lines_if_needed(answer: str, sources: list) -> str:
    """Si des sources indexées existent mais aucun marqueur de citation, ajoute des lignes de citation."""
    if not answer or not sources:
        return answer
    if answer_has_citation(answer):
        return answer
    lines: list[str] = []
    seen: set[str] = set()
    for s in sources[:5]:
        if not isinstance(s, dict):
            continue
        c = str(s.get("citation") or "").strip()
        if not c or c in seen:
            continue
        seen.add(c)
        if len(c) > 400:
            c = c[:399] + "…"
        lines.append(f"[Source : {c}]")
    if not lines:
        return answer
    return answer.rstrip() + "\n\nArticles applicables :\n" + "\n".join(lines)


_META_RAG_PARAGRAPH_TRIGGERS = (
    "sources indexees",
    "sources indexes",  # tolerance frappe sans accent
    "references indexees",
    "reference indexee",
    "l'index lexgabon",
    "lindex lexgabon",
    "l'index n'a pas",
    "lindex na pas",
    "les extraits retournes",
    "les extraits disponibles",
    "le moteur rag",
    "le corpus indexe",
    "passage indexe",
    "passages indexes",
    "aucun extrait pertinent",
    # Variantes « base documentaire » — wording de remplacement utilisé par le
    # nouveau prompt ; on les filtre aussi par sécurité au cas où le LLM les
    # ressortirait dans un paragraphe méta.
    "la base documentaire",
    "base documentaire lexgabon",
    "les passages de la base",
    "les elements de la base",
    "passages consultes",
)


def strip_meta_rag_paragraphs(text: str) -> str:
    """Retire les paragraphes de méta-commentaire sur le RAG.

    Filet de sécurité : si le LLM persiste à expliquer à l'utilisateur que
    l'index LexGabon n'a pas fourni de passage pertinent (paragraphe « Sources
    indexées : … », « Les extraits retournés relèvent de… »), on coupe ce
    paragraphe avant rendu. Le system prompt l'interdit déjà, mais le modèle
    peut occasionnellement y déroger — l'utilisateur ne doit pas voir cette
    plomberie technique.

    Un paragraphe est défini ici comme un bloc séparé par une ligne vide.
    """
    if not text:
        return text
    paragraphs = re.split(r"\n\s*\n", text)
    kept: list[str] = []
    for p in paragraphs:
        head = p.strip()
        if not head:
            continue
        # Normalisation pour la détection (lowercase + accents retirés + ponctuation atténuée).
        head_norm = normalize_for_disclaimer_check(head)
        # On regarde les 200 premiers caractères du paragraphe — assez pour capter
        # « Sources indexées : … » ou « L'index LexGabon n'a pas fourni de … ».
        probe = head_norm[:200]
        if any(trigger in probe for trigger in _META_RAG_PARAGRAPH_TRIGGERS):
            continue
        kept.append(p)
    rebuilt = "\n\n".join(kept).strip()
    return rebuilt


def strip_markdown_heuristic(text: str) -> str:
    """Filet de sécurité : note juridique = texte brut sans markdown.

    Retire titres ATX (#), gras (**...** / __...__), italique markdown
    (*...* / _..._), code inline (`...`), blocs de code (```...```),
    et transforme les puces en début de ligne (- ou * ou •) en simple texte
    en retirant le marqueur. Les guillemets français « ... » et les citations
    [Article N, Code] / [Source : ...] sont préservés tels quels.
    """
    t = text
    # Blocs de code (```...```)
    t = re.sub(r"```[\s\S]*?```", lambda m: m.group(0).replace("`", ""), t)
    # Code inline `xxx`
    t = re.sub(r"`([^`]+)`", r"\1", t)
    # Titres ATX (#, ##, etc.)
    t = re.sub(r"^\s*#+\s*", "", t, flags=re.MULTILINE)
    # Gras **xxx** et __xxx__
    t = re.sub(r"\*\*([^\n*]+?)\*\*", r"\1", t)
    t = re.sub(r"__([^\n_]+?)__", r"\1", t)
    # Italique *xxx* (non collé à un autre *) et _xxx_
    t = re.sub(r"(?<!\*)\*([^\n*]+?)\*(?!\*)", r"\1", t)
    t = re.sub(r"(?<!_)_([^\n_]+?)_(?!_)", r"\1", t)
    # Puces : -, *, • en début de ligne (avec ou sans espace devant)
    t = re.sub(r"^[ \t]*[-*•]\s+", "", t, flags=re.MULTILINE)
    # Listes numérotées 1. 2. en début de ligne
    t = re.sub(r"^[ \t]*\d+[.)]\s+", "", t, flags=re.MULTILINE)
    # Compacter les éventuelles lignes blanches résultantes
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()
