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

    connection.execute("""
    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        stop_id INTEGER NOT NULL,
        stop_name TEXT NOT NULL,
        route_number TEXT NOT NULL,
        transport_type TEXT NOT NULL,
        destination TEXT NOT NULL,
        arrival_time INTEGER NOT NULL,
        notify_time INTEGER NOT NULL,
        UNIQUE (
            user_id, stop_id, route_number,
            transport_type, destination, arrival_time
        )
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


def add_notification(user_id, stop, item):
    arrival_time = int(item["arrival"].timestamp())
    notify_time = arrival_time - 600

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.execute(
            """
            INSERT INTO notifications (
                user_id, stop_id, stop_name,
                route_number, transport_type,
                destination, arrival_time, notify_time
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT DO NOTHING
        """,
            (
                user_id,
                stop["stop_id"],
                stop["stop_name"],
                item["number"],
                item["type"],
                item["destination"],
                arrival_time,
                notify_time,
            ),
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def get_due_notifications(current_time):
    connection = sqlite3.connect(DB_PATH)

    try:
        connection.row_factory = sqlite3.Row

        cursor = connection.execute(
            """
            SELECT * FROM notifications
            WHERE notify_time <= ? AND arrival_time > ?
            ORDER BY notify_time
        """,
            (current_time, current_time),
        )

        return cursor.fetchall()

    finally:
        connection.close()


def delete_notification(notification_id):
    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute(
            """
            DELETE FROM notifications
            WHERE id = ?
        """,
            (notification_id,),
        )

        connection.commit()

    finally:
        connection.close()


def delete_expired_notifications(current_time):
    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute(
            """
            DELETE FROM notifications
            WHERE arrival_time <= ?
        """,
            (current_time,),
        )

        connection.commit()
    finally:
        connection.close()
