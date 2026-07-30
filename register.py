import streamlit as st
from database import inscrire_utilisateur

# ------------------------------------
# Configuration de la page
# ------------------------------------

st.set_page_config(
    page_title="Inscription",
    page_icon="📝",
    layout="centered"
)

st.title("📝 Créer un compte")

st.write("Remplissez les informations ci-dessous.")

st.divider()

# ------------------------------------
# Formulaire
# ------------------------------------

nom = st.text_input(
    "Nom complet",
    placeholder="Votre nom"
)

email = st.text_input(
    "Email",
    placeholder="Votre adresse email"
)

password = st.text_input(
    "Mot de passe",
    type="password"
)

confirmation = st.text_input(
    "Confirmer le mot de passe",
    type="password"
)

st.divider()

# ------------------------------------
# Bouton Inscription
# ------------------------------------

if st.button(
    "Créer mon compte",
    use_container_width=True
):

    if not nom.strip():
        st.warning("Veuillez saisir votre nom.")

    elif not email.strip():
        st.warning("Veuillez saisir votre email.")

    elif not password:
        st.warning("Veuillez saisir un mot de passe.")

    elif password != confirmation:
        st.error("Les mots de passe ne correspondent pas.")

    else:

        succes = inscrire_utilisateur(
            nom.strip(),
            email.strip(),
            password
        )

        if succes:

            st.success("Compte créé avec succès !")

            st.info(
                "Cliquez sur le bouton ci-dessous pour vous connecter."
            )

            if st.button(
                "Aller à la connexion",
                use_container_width=True
            ):
                st.switch_page("login.py")

        else:

            st.error(
                "Cette adresse email est déjà utilisée."
            )

st.divider()

st.write("Vous possédez déjà un compte ?")

if st.button(
    "Se connecter",
    use_container_width=True
):
    st.switch_page("login.py")