import sqlite3
from pathlib import Path


# Emplacement de la base de données
CHEMIN_BASE = Path(__file__).with_name("assistant_isra.db")


def ouvrir_connexion():
    """Ouvre une connexion à la base de données SQLite."""
    connexion = sqlite3.connect(CHEMIN_BASE)
    connexion.row_factory = sqlite3.Row
    return connexion


def creer_tables():
    """Crée les tables nécessaires au fonctionnement du chatbot."""
    with ouvrir_connexion() as connexion:

        # Table contenant les conversations
        connexion.execute(
            """
            CREATE TABLE IF NOT EXISTS chats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titre TEXT NOT NULL DEFAULT 'Nouveau chat',
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        # Table contenant les messages
        connexion.execute(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL
                    CHECK (role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        # Vérifier les colonnes présentes
        colonnes = connexion.execute(
            "PRAGMA table_info(conversations)"
        ).fetchall()

        noms_colonnes = [
            colonne["name"]
            for colonne in colonnes
        ]

        # Ajouter conversation_id si l'ancienne base
        # ne possède pas encore cette colonne
        if "conversation_id" not in noms_colonnes:
            connexion.execute(
                """
                ALTER TABLE conversations
                ADD COLUMN conversation_id INTEGER
                """
            )

        # Chercher les anciens messages
        anciens_messages = connexion.execute(
            """
            SELECT COUNT(*) AS nombre
            FROM conversations
            WHERE conversation_id IS NULL
            """
        ).fetchone()["nombre"]

        # Conserver les anciens messages dans un ancien chat
        if anciens_messages > 0:
            curseur = connexion.execute(
                """
                INSERT INTO chats (titre)
                VALUES (?)
                """,
                ("Ancienne conversation",),
            )

            ancien_chat_id = curseur.lastrowid

            connexion.execute(
                """
                UPDATE conversations
                SET conversation_id = ?
                WHERE conversation_id IS NULL
                """,
                (ancien_chat_id,),
            )


def creer_conversation():
    """Crée une nouvelle conversation et retourne son identifiant."""
    with ouvrir_connexion() as connexion:
        curseur = connexion.execute(
            """
            INSERT INTO chats (titre)
            VALUES (?)
            """,
            ("Nouveau chat",),
        )

        return curseur.lastrowid


def obtenir_conversations():
    """Retourne toutes les conversations, de la plus récente à l'ancienne."""
    with ouvrir_connexion() as connexion:
        lignes = connexion.execute(
            """
            SELECT id, titre, date_creation
            FROM chats
            ORDER BY id DESC
            """
        ).fetchall()

    return [
        {
            "id": ligne["id"],
            "titre": ligne["titre"],
            "date_creation": ligne["date_creation"],
        }
        for ligne in lignes
    ]


def ajouter_message(conversation_id, role, content):
    """Ajoute un message dans une conversation."""
    with ouvrir_connexion() as connexion:
        connexion.execute(
            """
            INSERT INTO conversations (
                conversation_id,
                role,
                content
            )
            VALUES (?, ?, ?)
            """,
            (
                conversation_id,
                role,
                content,
            ),
        )

        # Utiliser la première question comme titre
        if role == "user":
            chat = connexion.execute(
                """
                SELECT titre
                FROM chats
                WHERE id = ?
                """,
                (conversation_id,),
            ).fetchone()

            if chat and chat["titre"] == "Nouveau chat":
                titre = content.strip()

                # Limiter la longueur du titre
                if len(titre) > 35:
                    titre = titre[:35] + "..."

                connexion.execute(
                    """
                    UPDATE chats
                    SET titre = ?
                    WHERE id = ?
                    """,
                    (
                        titre,
                        conversation_id,
                    ),
                )


def obtenir_messages(conversation_id):
    """Retourne les messages d'une conversation."""
    with ouvrir_connexion() as connexion:
        lignes = connexion.execute(
            """
            SELECT role, content
            FROM conversations
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,),
        ).fetchall()

    return [
        {
            "role": ligne["role"],
            "content": ligne["content"],
        }
        for ligne in lignes
    ]


def supprimer_conversation(conversation_id):
    """Supprime une conversation et tous ses messages."""
    with ouvrir_connexion() as connexion:

        # Supprimer les messages de la conversation
        connexion.execute(
            """
            DELETE FROM conversations
            WHERE conversation_id = ?
            """,
            (conversation_id,),
        )

        # Supprimer la conversation
        # Son bouton disparaîtra aussi de l'historique
        connexion.execute(
            """
            DELETE FROM chats
            WHERE id = ?
            """,
            (conversation_id,),
        )


# Créer automatiquement les tables
creer_tables()