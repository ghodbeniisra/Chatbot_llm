import os

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

from database import (
    ajouter_message,
    creer_conversation,
    obtenir_conversations,
    obtenir_messages,
    supprimer_conversation,
)

from rag import rechercher_contexte


# =========================================================
# CONFIGURATION GÉNÉRALE
# =========================================================

load_dotenv()

st.set_page_config(
    page_title="Assistant Isra",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# VÉRIFICATION DE LA CONNEXION
# =========================================================

if "user_id" not in st.session_state:
    st.switch_page("pages/login.py")
    st.stop()


user_id = st.session_state["user_id"]
nom_utilisateur = st.session_state.get("nom", "Utilisateur")
email_utilisateur = st.session_state.get("email", "")


# =========================================================
# CONFIGURATION GROQ
# =========================================================

groq_api_key = os.getenv("GROQ_API_KEY")

# Chercher également la clé dans secrets.toml
if not groq_api_key:
    try:
        groq_api_key = st.secrets["GROQ_API_KEY"]
    except Exception:
        groq_api_key = None


if not groq_api_key:
    st.error(
        "La clé GROQ_API_KEY est introuvable. "
        "Ajoutez-la dans le fichier .env ou dans "
        ".streamlit/secrets.toml."
    )
    st.stop()


client = Groq(
    api_key=groq_api_key
)

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile",
)


# =========================================================
# FONCTIONS UTILITAIRES
# =========================================================

def formater_contexte(contexte):
    """
    Transforme le résultat du RAG en texte exploitable,
    qu'il s'agisse d'une chaîne, d'une liste ou d'un dictionnaire.
    """

    if contexte is None:
        return ""

    if isinstance(contexte, str):
        return contexte.strip()

    if isinstance(contexte, dict):
        for cle in (
            "content",
            "contenu",
            "text",
            "texte",
            "document",
            "page_content",
        ):
            if cle in contexte:
                return str(contexte[cle]).strip()

        return str(contexte).strip()

    if isinstance(contexte, list):
        parties = []

        for element in contexte:

            if isinstance(element, str):
                parties.append(element.strip())

            elif isinstance(element, dict):

                contenu = None

                for cle in (
                    "content",
                    "contenu",
                    "text",
                    "texte",
                    "document",
                    "page_content",
                ):
                    if cle in element:
                        contenu = element[cle]
                        break

                if contenu:
                    parties.append(str(contenu).strip())
                else:
                    parties.append(str(element).strip())

            else:
                parties.append(str(element).strip())

        return "\n\n".join(
            partie
            for partie in parties
            if partie
        )

    return str(contexte).strip()


def charger_conversation(conversation_id):
    """Charge une conversation dans la session Streamlit."""

    st.session_state.conversation_id = conversation_id

    st.session_state.messages = obtenir_messages(
        conversation_id
    )

    st.session_state.messages_conversation_id = conversation_id


def recuperer_ids_conversations():
    """Retourne les identifiants des chats de l'utilisateur."""

    chats = obtenir_conversations(user_id)

    return {
        chat["id"]
        for chat in chats
    }


# =========================================================
# INITIALISATION DE LA CONVERSATION
# =========================================================

conversations_utilisateur = obtenir_conversations(
    user_id
)

ids_conversations = {
    conversation["id"]
    for conversation in conversations_utilisateur
}


# Vérifier que la conversation actuelle appartient
# bien à l'utilisateur connecté
conversation_actuelle = st.session_state.get(
    "conversation_id"
)

if (
    conversation_actuelle is None
    or conversation_actuelle not in ids_conversations
):

    if conversations_utilisateur:

        conversation_actuelle = (
            conversations_utilisateur[0]["id"]
        )

    else:

        conversation_actuelle = creer_conversation(
            user_id
        )

    st.session_state.conversation_id = (
        conversation_actuelle
    )


# Charger les messages de la conversation actuelle
conversation_messages_chargee = (
    st.session_state.get(
        "messages_conversation_id"
    )
)

if (
    "messages" not in st.session_state
    or conversation_messages_chargee
    != st.session_state.conversation_id
):

    charger_conversation(
        st.session_state.conversation_id
    )


# =========================================================
# BARRE LATÉRALE
# =========================================================

with st.sidebar:

    st.title("🧠 Assistant Isra")

    st.divider()

    st.subheader("👤 Mon compte")

    st.write(f"**{nom_utilisateur}**")

    if email_utilisateur:
        st.caption(email_utilisateur)

    st.divider()

    # -----------------------------------------------------
    # Nouveau chat
    # -----------------------------------------------------

    if st.button(
        "➕ Nouveau chat",
        use_container_width=True,
        type="primary",
    ):

        nouveau_chat_id = creer_conversation(
            user_id
        )

        charger_conversation(
            nouveau_chat_id
        )

        st.rerun()

    st.divider()

    # -----------------------------------------------------
    # Historique
    # -----------------------------------------------------

    st.subheader("💬 Historique")

    conversations_utilisateur = obtenir_conversations(
        user_id
    )

    if conversations_utilisateur:

        for conversation in conversations_utilisateur:

            conversation_id = conversation["id"]
            titre = conversation["titre"]

            conversation_selectionnee = (
                conversation_id
                == st.session_state.conversation_id
            )

            if conversation_selectionnee:
                label = f"▶ {titre}"
            else:
                label = titre

            if st.button(
                label,
                key=f"conversation_{conversation_id}",
                use_container_width=True,
            ):

                charger_conversation(
                    conversation_id
                )

                st.rerun()

    else:

        st.caption(
            "Vous n'avez aucune conversation."
        )

    st.divider()

    # -----------------------------------------------------
    # Supprimer la conversation actuelle
    # -----------------------------------------------------

    if st.button(
        "🗑️ Supprimer ce chat",
        use_container_width=True,
    ):

        conversation_id = (
            st.session_state.conversation_id
        )

        # Vérification de sécurité
        ids_autorises = recuperer_ids_conversations()

        if conversation_id in ids_autorises:

            supprimer_conversation(
                conversation_id
            )

            conversations_restantes = (
                obtenir_conversations(user_id)
            )

            if conversations_restantes:

                nouvelle_conversation_id = (
                    conversations_restantes[0]["id"]
                )

            else:

                nouvelle_conversation_id = (
                    creer_conversation(user_id)
                )

            charger_conversation(
                nouvelle_conversation_id
            )

            st.rerun()

        else:

            st.error(
                "Vous ne pouvez pas supprimer "
                "cette conversation."
            )

    st.divider()

    # -----------------------------------------------------
    # Déconnexion
    # -----------------------------------------------------

    if st.button(
        "🚪 Déconnexion",
        use_container_width=True,
    ):

        st.session_state.clear()

        st.switch_page(
            "pages/login.py"
        )

        st.stop()


# =========================================================
# INTERFACE PRINCIPALE
# =========================================================

st.title("🧠 Assistant psychologique Isra")

st.write(
    f"Bienvenue **{nom_utilisateur}**."
)

st.info(
    "Je suis un assistant virtuel de soutien psychologique. "
    "Je ne remplace pas un psychologue, un psychiatre "
    "ou un médecin."
)

st.divider()


# =========================================================
# AFFICHAGE DES MESSAGES
# =========================================================

if not st.session_state.messages:

    with st.chat_message("assistant"):

        st.markdown(
            """
Bonjour, je suis **Assistant Isra**.

Je suis ici pour vous écouter et vous accompagner avec
respect et bienveillance.

Comment vous sentez-vous aujourd'hui ?
"""
        )


for message in st.session_state.messages:

    role = message["role"]
    contenu = message["content"]

    with st.chat_message(role):

        st.markdown(contenu)


# =========================================================
# SAISIE DE L'UTILISATEUR
# =========================================================

question = st.chat_input(
    "Écrivez votre message..."
)


# =========================================================
# TRAITEMENT DU MESSAGE
# =========================================================

if question:

    question = question.strip()

    if not question:
        st.stop()

    # Vérifier que la conversation appartient toujours
    # à l'utilisateur connecté
    ids_autorises = recuperer_ids_conversations()

    if (
        st.session_state.conversation_id
        not in ids_autorises
    ):

        st.error(
            "Cette conversation n'est pas accessible."
        )

        st.stop()

    # -----------------------------------------------------
    # Afficher la question
    # -----------------------------------------------------

    with st.chat_message("user"):

        st.markdown(question)

    # -----------------------------------------------------
    # Ajouter le message dans la session
    # -----------------------------------------------------

    message_utilisateur = {
        "role": "user",
        "content": question,
    }

    st.session_state.messages.append(
        message_utilisateur
    )

    # -----------------------------------------------------
    # Enregistrer dans SQLite
    # -----------------------------------------------------

    ajouter_message(
        st.session_state.conversation_id,
        "user",
        question,
    )

    # -----------------------------------------------------
    # Recherche RAG
    # -----------------------------------------------------

    contexte = ""

    try:

        try:

            resultat_rag = rechercher_contexte(
                question,
                nombre_resultats=2,
            )

        except TypeError:

            # Compatibilité avec une fonction rag.py
            # ne possédant pas nombre_resultats
            resultat_rag = rechercher_contexte(
                question
            )

        contexte = formater_contexte(
            resultat_rag
        )

    except Exception as erreur_rag:

        print(
            "Erreur pendant la recherche RAG :",
            erreur_rag,
        )

        contexte = ""


    if not contexte:

        contexte = (
            "Aucune information pertinente n'a été "
            "retrouvée dans la base documentaire."
        )


    # =====================================================
    # MESSAGE SYSTÈME
    # =====================================================

    message_systeme = f"""
Tu es Assistant Isra, un assistant virtuel de soutien
psychologique.

Tu dois respecter les règles suivantes :

- Répondre avec empathie, bienveillance et respect.
- Ne jamais juger l'utilisateur.
- Répondre dans la langue utilisée par l'utilisateur.
- Donner des réponses claires et faciles à comprendre.
- Ne jamais inventer d'information.
- Ne jamais faire de diagnostic médical ou psychologique.
- Ne jamais prescrire de médicament ou de traitement.
- Ne jamais remplacer un psychologue, un psychiatre
  ou un médecin.
- Poser au maximum une question à la fois.
- Encourager l'utilisateur à consulter un professionnel
  lorsque cela est nécessaire.
- Utiliser le contexte documentaire seulement lorsqu'il
  est pertinent.
- Dire honnêtement lorsque le contexte documentaire
  ne permet pas de répondre.

En présence d'une situation pouvant indiquer un danger
immédiat, une tentative de suicide, une intention de se
faire du mal ou de faire du mal à une autre personne :

- prendre la situation au sérieux ;
- encourager immédiatement l'utilisateur à contacter
  les services d'urgence de son pays ;
- encourager l'utilisateur à contacter une personne
  de confiance présente à proximité ;
- ne pas laisser croire que cet assistant remplace
  une aide humaine urgente.

Nom du compte connecté :

{nom_utilisateur}

Contexte documentaire récupéré par le système RAG :

{contexte}
"""


    # =====================================================
    # PRÉPARATION DES MESSAGES POUR GROQ
    # =====================================================

    messages_groq = [
        {
            "role": "system",
            "content": message_systeme,
        }
    ]

    # Limiter l'historique envoyé au modèle
    # pour éviter une requête trop volumineuse
    historique_reduit = (
        st.session_state.messages[-20:]
    )

    for message in historique_reduit:

        role = message["role"]
        contenu = message["content"]

        if role in ("user", "assistant"):

            messages_groq.append(
                {
                    "role": role,
                    "content": contenu,
                }
            )


    # =====================================================
    # APPEL AU MODÈLE GROQ
    # =====================================================

    reponse_complete = ""

    with st.chat_message("assistant"):

        zone_reponse = st.empty()

        try:

            flux_reponse = (
                client.chat.completions.create(
                    model=GROQ_MODEL,
                    messages=messages_groq,
                    temperature=0.5,
                    max_tokens=1024,
                    stream=True,
                )
            )

            for morceau in flux_reponse:

                if not morceau.choices:
                    continue

                contenu_morceau = (
                    morceau
                    .choices[0]
                    .delta
                    .content
                )

                if contenu_morceau:

                    reponse_complete += (
                        contenu_morceau
                    )

                    zone_reponse.markdown(
                        reponse_complete + "▌"
                    )

            if reponse_complete.strip():

                zone_reponse.markdown(
                    reponse_complete
                )

            else:

                reponse_complete = (
                    "Je suis désolé, je n'ai pas pu "
                    "générer une réponse. Veuillez "
                    "réessayer."
                )

                zone_reponse.warning(
                    reponse_complete
                )

        except Exception as erreur_groq:

            zone_reponse.empty()

            st.error(
                "Une erreur est survenue pendant "
                "la génération de la réponse."
            )

            with st.expander(
                "Afficher le détail technique"
            ):

                st.code(
                    str(erreur_groq)
                )

            reponse_complete = ""


    # =====================================================
    # ENREGISTREMENT DE LA RÉPONSE
    # =====================================================

    if reponse_complete.strip():

        message_assistant = {
            "role": "assistant",
            "content": reponse_complete,
        }

        st.session_state.messages.append(
            message_assistant
        )

        ajouter_message(
            st.session_state.conversation_id,
            "assistant",
            reponse_complete,
        )