import streamlit as st
from database import connecter_utilisateur

# Configuration de la page
st.set_page_config(
    page_title="Connexion",
    page_icon="🔐",
    layout="centered"
)

# Si l'utilisateur est déjà connecté
if "user_id" in st.session_state:
    st.switch_page("chatbot_llm.py")

st.title("🔐 Connexion")
st.write("Bienvenue sur Assistant Isra")

st.divider()

# Champs de connexion
email = st.text_input(
    "Email",
    placeholder="Votre adresse email"
)

password = st.text_input(
    "Mot de passe",
    type="password",
    placeholder="Votre mot de passe"
)

st.divider()

# Bouton connexion
if st.button(
    "Se connecter",
    use_container_width=True
):

    if email.strip() == "" or password.strip() == "":
        st.warning("Veuillez remplir tous les champs.")

    else:

        utilisateur = connecter_utilisateur(
            email.strip(),
            password.strip()
        )

        if utilisateur:

            st.session_state.user_id = utilisateur["id"]
            st.session_state.nom = utilisateur["nom"]
            st.session_state.email = utilisateur["email"]

            st.success("Connexion réussie.")

            st.switch_page("chatbot_llm.py")

        else:
            st.error("Email ou mot de passe incorrect.")

st.divider()

st.write("Vous n'avez pas encore de compte ?")

if st.button(
    "Créer un compte",
    use_container_width=True
):
    st.switch_page("pages/register.py")