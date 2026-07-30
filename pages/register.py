import re

import streamlit as st

from database import inscrire_utilisateur


# =====================================================
# CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Inscription",
    page_icon="📝",
    layout="centered",
)


# =====================================================
# UTILISATEUR DÉJÀ CONNECTÉ
# =====================================================

if "user_id" in st.session_state:
    st.switch_page("chatbot_llm.py")
    st.stop()


# =====================================================
# FONCTION DE VALIDATION EMAIL
# =====================================================

def email_valide(email):
    """Vérifie simplement le format de l'adresse email."""

    modele = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    return re.match(
        modele,
        email,
    ) is not None


# =====================================================
# INTERFACE
# =====================================================

st.title("📝 Créer un compte")

st.write(
    "Remplissez les informations ci-dessous."
)

st.divider()


# =====================================================
# FORMULAIRE D'INSCRIPTION
# =====================================================

with st.form("formulaire_inscription"):

    nom = st.text_input(
        "Nom complet",
        placeholder="Votre nom",
    )

    email = st.text_input(
        "Email",
        placeholder="Votre adresse email",
    )

    password = st.text_input(
        "Mot de passe",
        type="password",
        placeholder="Choisissez un mot de passe",
    )

    confirmation = st.text_input(
        "Confirmer le mot de passe",
        type="password",
        placeholder="Confirmez votre mot de passe",
    )

    bouton_inscription = st.form_submit_button(
        "Créer mon compte",
        use_container_width=True,
    )


# =====================================================
# TRAITEMENT DE L'INSCRIPTION
# =====================================================

if bouton_inscription:

    nom = nom.strip()
    email = email.strip().lower()
    password = password.strip()
    confirmation = confirmation.strip()

    if not nom:

        st.warning(
            "Veuillez saisir votre nom."
        )

    elif not email:

        st.warning(
            "Veuillez saisir votre email."
        )

    elif not email_valide(email):

        st.warning(
            "Veuillez saisir une adresse email valide."
        )

    elif not password:

        st.warning(
            "Veuillez saisir un mot de passe."
        )

    elif len(password) < 6:

        st.warning(
            "Le mot de passe doit contenir "
            "au moins 6 caractères."
        )

    elif password != confirmation:

        st.error(
            "Les mots de passe ne correspondent pas."
        )

    else:

        succes = inscrire_utilisateur(
            nom,
            email,
            password,
        )

        if succes:

            st.success(
                "Compte créé avec succès."
            )

            st.info(
                "Vous pouvez maintenant vous connecter."
            )

        else:

            st.error(
                "Cette adresse email est déjà utilisée."
            )


# =====================================================
# REDIRECTION VERS LA CONNEXION
# =====================================================

st.divider()

st.write(
    "Vous possédez déjà un compte ?"
)

if st.button(
    "Se connecter",
    use_container_width=True,
):

    st.switch_page("pages/login.py")
    st.stop()
