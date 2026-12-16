import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "transport.db"


def init_db():
    connection = sqlite3.connect(DB_PATH)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS favorites (
            user_id INTEGER NOT NULL,
            stop_id INTEGER NOT NULL,
            PRIMARY KEY (user_id, stop_id)
        )
    """)

    connection.commit()
    connection.close()


def add_favorite(user_id, stop_id):
    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.execute(
            """
            INSERT INTO favorites (user_id, stop_id)
            VALUES (?, ?)
            ON CONFLICT(user_id, stop_id) DO NOTHING
        """,
            (user_id, stop_id),
        )

        connection.commit()

        return cursor.rowcount > 0
    finally:
        connection.close()


def get_favorites(user_id):
    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.execute(
            """
            SELECT stop_id
            FROM favorites
            WHERE user_id = ?
            ORDER BY stop_id
        """,
            (user_id,),
        )

        rows = cursor.fetchall()

        return [row[0] for row in rows]
    finally:
        connection.close()


def remove_favorite(user_id, stop_id):
    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.execute(
            """
            DELETE FROM favorites
            WHERE user_id = ? AND stop_id = ?
        """,
            (user_id, stop_id),
        )

        connection.commit()

        return cursor.rowcount > 0
    finally:
        connection.close()


def is_favorite(user_id, stop_id):
    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.execute(
            """
            SELECT 1 FROM favorites
            WHERE user_id = ? AND stop_id = ?
        """,
            (user_id, stop_id),
        )

        return cursor.fetchone() is not None
    finally:
        connection.close()
