from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


CHEMIN_DOCUMENT = Path(__file__).with_name(
    "connaissances_psy.txt"
)


def charger_documents():
    """Charge et découpe la base de connaissances."""

    if not CHEMIN_DOCUMENT.exists():
        raise FileNotFoundError(
            "Le fichier connaissances_psy.txt est introuvable."
        )

    texte = CHEMIN_DOCUMENT.read_text(
        encoding="utf-8"
    )

    # Chaque partie séparée par --- devient un document
    documents = [
        document.strip()
        for document in texte.split("---")
        if document.strip()
    ]

    return documents


DOCUMENTS = charger_documents()

VECTORIZER = TfidfVectorizer(
    lowercase=True,
    strip_accents="unicode",
    ngram_range=(1, 2),
)

MATRICE_DOCUMENTS = VECTORIZER.fit_transform(
    DOCUMENTS
)


def rechercher_contexte(question, nombre_resultats=2):
    """
    Recherche les passages les plus proches de la question.
    """

    question_vectorisee = VECTORIZER.transform(
        [question]
    )

    scores = cosine_similarity(
        question_vectorisee,
        MATRICE_DOCUMENTS,
    )[0]

    meilleurs_indices = scores.argsort()[::-1][
        :nombre_resultats
    ]

    passages = []

    for indice in meilleurs_indices:
        score = float(scores[indice])

        # Ne pas utiliser un passage sans rapport
        if score >= 0.05:
            passages.append(DOCUMENTS[indice])

    return "\n\n---\n\n".join(passages)