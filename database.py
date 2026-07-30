import sqlite3
from pathlib import Path

# Emplacement de la base SQLite
CHEMIN_BASE = Path(__file__).with_name("assistant_isra.db")


def ouvrir_connexion():
    """Ouvre une connexion SQLite."""
    connexion = sqlite3.connect(CHEMIN_BASE)
    connexion.row_factory = sqlite3.Row
    return connexion


def creer_tables():
    """Créer toutes les tables du projet."""

    with ouvrir_connexion() as connexion:

        # ==========================
        # Table utilisateurs
        # ==========================
        connexion.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

        # ==========================
        # Table conversations
        # ==========================
        connexion.execute("""
        CREATE TABLE IF NOT EXISTS chats(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            titre TEXT DEFAULT 'Nouveau chat',
            date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """)

        # ==========================
        # Table messages
        # ==========================
        connexion.execute("""
        CREATE TABLE IF NOT EXISTS conversations(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('user','assistant')),
            content TEXT NOT NULL,
            date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(conversation_id) REFERENCES chats(id)
        )
        """)


# =====================================================
# UTILISATEURS
# =====================================================

def inscrire_utilisateur(nom, email, password):
    """Créer un nouvel utilisateur."""

    with ouvrir_connexion() as connexion:

        existe = connexion.execute("""
        SELECT id
        FROM users
        WHERE email=?
        """, (email,)).fetchone()

        if existe:
            return False

        connexion.execute("""
        INSERT INTO users(
            nom,
            email,
            password
        )
        VALUES(?,?,?)
        """, (
            nom,
            email,
            password
        ))

        return True


def connecter_utilisateur(email, password):
    """Retourne les informations de l'utilisateur."""

    with ouvrir_connexion() as connexion:

        utilisateur = connexion.execute("""
        SELECT *
        FROM users
        WHERE email=?
        AND password=?
        """, (
            email,
            password
        )).fetchone()

        return utilisateur


# =====================================================
# CONVERSATIONS
# =====================================================

def creer_conversation(user_id):
    """Créer une nouvelle conversation."""

    with ouvrir_connexion() as connexion:

        curseur = connexion.execute("""
        INSERT INTO chats(
            user_id,
            titre
        )
        VALUES(?,?)
        """, (
            user_id,
            "Nouveau chat"
        ))

        return curseur.lastrowid


def obtenir_conversations(user_id):
    """Retourne les conversations d'un utilisateur."""

    with ouvrir_connexion() as connexion:

        conversations = connexion.execute("""
        SELECT *
        FROM chats
        WHERE user_id=?
        ORDER BY id DESC
        """, (user_id,)).fetchall()

    return conversations


def supprimer_conversation(conversation_id):
    """Supprimer une conversation."""

    with ouvrir_connexion() as connexion:

        connexion.execute("""
        DELETE FROM conversations
        WHERE conversation_id=?
        """, (conversation_id,))

        connexion.execute("""
        DELETE FROM chats
        WHERE id=?
        """, (conversation_id,))


# =====================================================
# MESSAGES
# =====================================================

def ajouter_message(conversation_id, role, content):
    """Ajouter un message."""

    with ouvrir_connexion() as connexion:

        connexion.execute("""
        INSERT INTO conversations(
            conversation_id,
            role,
            content
        )
        VALUES(?,?,?)
        """, (
            conversation_id,
            role,
            content
        ))

        if role == "user":

            conversation = connexion.execute("""
            SELECT titre
            FROM chats
            WHERE id=?
            """, (conversation_id,)).fetchone()

            if conversation["titre"] == "Nouveau chat":

                titre = content.strip()

                if len(titre) > 35:
                    titre = titre[:35] + "..."

                connexion.execute("""
                UPDATE chats
                SET titre=?
                WHERE id=?
                """, (
                    titre,
                    conversation_id
                ))


def obtenir_messages(conversation_id):
    """Retourne les messages d'une conversation."""

    with ouvrir_connexion() as connexion:

        messages = connexion.execute("""
        SELECT role,content
        FROM conversations
        WHERE conversation_id=?
        ORDER BY id ASC
        """, (conversation_id,)).fetchall()

    return messages


# =====================================================
# PROFIL UTILISATEUR
# =====================================================

def obtenir_utilisateur(user_id):
    """Retourne un utilisateur."""

    with ouvrir_connexion() as connexion:

        utilisateur = connexion.execute("""
        SELECT *
        FROM users
        WHERE id=?
        """, (user_id,)).fetchone()

    return utilisateur


# =====================================================
# STATISTIQUES
# =====================================================

def nombre_utilisateurs():
    with ouvrir_connexion() as connexion:

        nombre = connexion.execute("""
        SELECT COUNT(*)
        FROM users
        """).fetchone()[0]

    return nombre


def nombre_conversations():
    with ouvrir_connexion() as connexion:

        nombre = connexion.execute("""
        SELECT COUNT(*)
        FROM chats
        """).fetchone()[0]

    return nombre


def nombre_messages():
    with ouvrir_connexion() as connexion:

        nombre = connexion.execute("""
        SELECT COUNT(*)
        FROM conversations
        """).fetchone()[0]

    return nombre


# Création automatique des tables
creer_tables()