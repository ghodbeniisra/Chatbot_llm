import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="Assistant Isra",
    page_icon="🤖",
    layout="centered")
st.title("🤖 Assistant Isra ")
with st.sidebar:
    st.title("🤖 Assistant Isra")

    st.write("Bienvenue dans mon premier chatbot !")

    menu = st.radio(
        "Menu",
        ["💬 Discussion", "ℹ️ À propos"]
    ) 
    st.divider()

    st.subheader("Paramètres")

    nom_utilisateur = st.text_input(
        "Votre prénom",
        placeholder="Écrivez votre prénom"
    )
    style_reponse = st.selectbox(
        "Style des réponses",
        ["Simple", "Amical", "Professionnel"]
    )

    st.divider()

    effacer = st.button(
        "🗑️ Supprimer la conversation",
        use_container_width=True
    )
message = st.chat_input("Écrivez votre message ici...")
if message:

    with st.chat_message("user"):
        st.write(message)

    with st.chat_message("assistant"):
        st.write("Bonjour ! J'ai reçu votre message 😊")
