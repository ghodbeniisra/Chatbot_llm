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


# Charger la clé API depuis le fichier .env
load_dotenv()


# Configuration de la page Streamlit
st.set_page_config(
    page_title="Assistant Psychologique Isra",
    page_icon="🧠",
    layout="centered",
)


# Vérifier la clé API Groq
try:
    groq_api_key = st.secrets["GROQ_API_KEY"]
except (KeyError, FileNotFoundError):
    st.error("La clé GROQ_API_KEY n’est pas configurée.")
    st.stop()

client = Groq(api_key=groq_api_key)


# Réponse spéciale concernant maman
REPONSE_MAMAN = (
    "La plus belle femme du monde, c'est ta maman ❤️"
)

PHOTO_MAMAN = (
    "WhatsApp Image 2026-07-22 at 5.37.19 PM.jpeg"
)


# Sélectionner ou créer une conversation
if "conversation_id" not in st.session_state:
    conversations_existantes = obtenir_conversations()

    if conversations_existantes:
        st.session_state.conversation_id = (
            conversations_existantes[0]["id"]
        )
    else:
        st.session_state.conversation_id = (
            creer_conversation()
        )


# Charger les messages du chat sélectionné
if "messages" not in st.session_state:
    st.session_state.messages = obtenir_messages(
        st.session_state.conversation_id
    )


# Titre de l'application
st.title("🧠 Assistant Psychologique Isra")

st.info(
    "Je peux vous écouter et vous apporter un soutien général. "
    "Je ne remplace pas un psychologue, un psychiatre ou un médecin."
)


# Afficher l'image principale si elle existe
if os.path.exists("images.jpg"):
    st.image("images.jpg", width=200)


# Barre latérale
with st.sidebar:
    st.title("🧠 Assistant Isra")

    st.write(
        "Bienvenue dans votre espace de soutien psychologique."
    )

    # Créer un nouveau chat
    nouveau_chat = st.button(
        "➕ Nouveau chat",
        use_container_width=True,
    )

    if nouveau_chat:
        nouvelle_conversation_id = creer_conversation()

        st.session_state.conversation_id = (
            nouvelle_conversation_id
        )
        st.session_state.messages = []

        st.rerun()

    # Menu de navigation
    menu = st.radio(
        "Menu",
        [
            "💬 Discussion",
            "ℹ️ À propos",
        ],
    )

    st.divider()
    st.subheader("⚙️ Paramètres")

    nom_utilisateur = st.text_input(
        "Votre prénom",
        placeholder="Écrivez votre prénom",
    )

    style_reponse = st.selectbox(
        "Style des réponses",
        [
            "Simple",
            "Amical",
            "Professionnel",
        ],
    )

    temperature = st.slider(
        "Température",
        min_value=0.0,
        max_value=1.0,
        value=0.5,
        step=0.1,
    )

    afficher_contexte_rag = st.checkbox(
        "Afficher le contexte trouvé par le RAG",
        value=False,
    )

    st.divider()

    # Bouton de suppression
    effacer = st.button(
        "🗑️ Supprimer le chat actuel",
        use_container_width=True,
    )

    st.divider()
    st.subheader("💬 Historique des conversations")

    conversations = obtenir_conversations()

    if conversations:
        for conversation in conversations:
            chat_id = conversation["id"]
            titre = conversation["titre"]

            if chat_id == st.session_state.conversation_id:
                titre_bouton = f"🟢 {titre}"
            else:
                titre_bouton = f"💬 {titre}"

            if st.button(
                titre_bouton,
                key=f"chat_{chat_id}",
                use_container_width=True,
            ):
                st.session_state.conversation_id = chat_id

                st.session_state.messages = obtenir_messages(
                    chat_id
                )

                st.rerun()

    else:
        st.caption(
            "Aucune conversation pour le moment."
        )


# Supprimer la conversation actuelle
if effacer:
    supprimer_conversation(
        st.session_state.conversation_id
    )

    conversations_restantes = obtenir_conversations()

    if conversations_restantes:
        prochain_chat_id = (
            conversations_restantes[0]["id"]
        )
    else:
        prochain_chat_id = creer_conversation()

    st.session_state.conversation_id = (
        prochain_chat_id
    )

    st.session_state.messages = obtenir_messages(
        prochain_chat_id
    )

    st.rerun()


# Page À propos
if menu == "ℹ️ À propos":
    st.subheader("ℹ️ À propos")

    st.write(
        """
        Assistant Isra est un chatbot de soutien psychologique
        utilisant la technique RAG.

        Son fonctionnement :

        1. Il reçoit la question de l'utilisateur.
        2. Il cherche les informations les plus proches dans sa
           base de connaissances.
        3. Il transmet ces informations au modèle LLM de Groq.
        4. Il produit une réponse prudente et adaptée.

        Il peut :

        - écouter l'utilisateur sans jugement ;
        - l'aider à parler de ses émotions ;
        - proposer des conseils généraux ;
        - proposer de petits exercices de relaxation ;
        - encourager la consultation d'un professionnel.

        ⚠️ Ce chatbot ne réalise aucun diagnostic et ne remplace
        pas un psychologue, un psychiatre ou un médecin.
        """
    )


# Page Discussion
else:
    # Afficher les anciens messages
    for ancien_message in st.session_state.messages:
        with st.chat_message(
            ancien_message["role"]
        ):
            st.write(
                ancien_message["content"]
            )

            # Réafficher la photo de maman
            if (
                ancien_message["role"] == "assistant"
                and ancien_message["content"] == REPONSE_MAMAN
                and os.path.exists(PHOTO_MAMAN)
            ):
                st.image(
                    PHOTO_MAMAN,
                    width=300,
                )

    # Zone de saisie de l'utilisateur
    message = st.chat_input(
        "Écrivez votre message ici..."
    )

    if message:
        # Ajouter la question à la session
        st.session_state.messages.append(
            {
                "role": "user",
                "content": message,
            }
        )

        # Enregistrer la question dans SQLite
        ajouter_message(
            st.session_state.conversation_id,
            "user",
            message,
        )

        # Afficher la question
        with st.chat_message("user"):
            st.write(message)

        # Réponse spéciale concernant maman
        if "plus belle femme du monde" in message.lower():
            with st.chat_message("assistant"):
                st.write(REPONSE_MAMAN)

                if os.path.exists(PHOTO_MAMAN):
                    st.image(
                        PHOTO_MAMAN,
                        width=300,
                    )

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": REPONSE_MAMAN,
                }
            )

            ajouter_message(
                st.session_state.conversation_id,
                "assistant",
                REPONSE_MAMAN,
            )

            st.rerun()

        # Chercher le contexte dans la base RAG
        try:
            contexte_rag = rechercher_contexte(
                message,
                nombre_resultats=2,
            )
        except Exception as erreur_rag:
            contexte_rag = ""

            st.warning(
                "La recherche RAG n'a pas fonctionné : "
                f"{erreur_rag}"
            )

        # Montrer le résultat de la recherche si demandé
        if afficher_contexte_rag:
            with st.expander(
                "📚 Contexte retrouvé par le RAG",
                expanded=True,
            ):
                if contexte_rag:
                    st.write(contexte_rag)
                else:
                    st.write(
                        "Aucun passage suffisamment proche "
                        "n'a été retrouvé."
                    )

        # Instructions pour chaque style
        instructions_style = {
            "Simple": (
                "Utilise des mots très simples. Donne une réponse "
                "courte et facile à comprendre."
            ),
            "Amical": (
                "Utilise un ton chaleureux, doux, amical "
                "et encourageant."
            ),
            "Professionnel": (
                "Utilise un ton professionnel, prudent, précis "
                "et bien structuré."
            ),
        }

        # Définir le prénom
        if nom_utilisateur.strip():
            prenom = nom_utilisateur.strip()
        else:
            prenom = "l'utilisateur"

        # Utiliser un texte clair si aucun passage n'est trouvé
        if contexte_rag:
            contexte_disponible = contexte_rag
        else:
            contexte_disponible = (
                "Aucune information suffisamment proche "
                "n'a été retrouvée dans la base de connaissances."
            )

        # Instructions principales du chatbot
        message_systeme = f"""
Tu es Assistant Isra, un assistant virtuel de soutien psychologique.

Le prénom de l'utilisateur est {prenom}.

Ton rôle :
- écouter l'utilisateur avec respect et sans jugement ;
- reconnaître ses émotions avec bienveillance ;
- poser au maximum une question simple à la fois ;
- proposer des conseils psychologiques généraux et prudents ;
- proposer de petits exercices de respiration, de relaxation
  ou de gestion du stress lorsque cela est pertinent ;
- encourager la consultation d'un professionnel si nécessaire.

Règles importantes :
- Tu n'es pas psychologue, psychiatre ou médecin.
- Tu ne dois jamais établir ou confirmer un diagnostic.
- Tu ne dois jamais prescrire, arrêter ou modifier un médicament.
- Tes réponses ne remplacent pas l'avis d'un professionnel.
- Réponds dans la même langue que l'utilisateur.
- Ne culpabilise jamais l'utilisateur.
- Ne présente jamais les exemples comme le dossier médical
  personnel de l'utilisateur.
- Ne mentionne pas les mots « RAG » ou « document récupéré ».
- N'invente pas d'information médicale.
- Si le contexte ne répond pas à la question, dis honnêtement
  que tu ne disposes pas d'assez d'informations.

Consignes en cas de danger :
Si l'utilisateur parle de suicide, d'automutilation, de violence
ou d'un danger immédiat :
- prends toujours son message au sérieux ;
- réponds calmement et sans jugement ;
- encourage-le à contacter immédiatement les services
  d'urgence de son pays ;
- encourage-le à rester avec une personne de confiance ;
- encourage-le à s'éloigner des objets ou moyens dangereux ;
- ne lui réponds pas seulement avec un exercice de relaxation.

Style demandé :
{instructions_style[style_reponse]}

Informations générales retrouvées dans la base de connaissances :

{contexte_disponible}

Utilise ces informations uniquement lorsqu'elles sont pertinentes.
"""

        try:
            with st.chat_message("assistant"):
                with st.spinner(
                    "Assistant Isra réfléchit..."
                ):
                    reponse = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[
                            {
                                "role": "system",
                                "content": message_systeme,
                            },
                            *st.session_state.messages,
                        ],
                        temperature=temperature,
                    )

                    texte_reponse = (
                        reponse
                        .choices[0]
                        .message
                        .content
                    )

                    st.write(texte_reponse)

            # Ajouter la réponse à la session
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": texte_reponse,
                }
            )

            # Enregistrer la réponse dans SQLite
            ajouter_message(
                st.session_state.conversation_id,
                "assistant",
                texte_reponse,
            )

            st.rerun()

        except Exception as erreur:
            st.error(
                "Une erreur s'est produite avec Groq : "
                f"{erreur}"
            )