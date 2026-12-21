import json
import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).with_name("chats.db")


def run(sql, params=()):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        with conn:  # commits the change, or rolls back on error
            cursor = conn.execute(sql, params)
            return cursor.fetchall(), cursor.lastrowid


def init():
    run("CREATE TABLE IF NOT EXISTS chats (id INTEGER PRIMARY KEY, title TEXT)")
    run(
        "CREATE TABLE IF NOT EXISTS messages ("
        "id INTEGER PRIMARY KEY, chat_id INTEGER, job TEXT, reply TEXT)"
    )


def create_chat(title):
    return run("INSERT INTO chats (title) VALUES (?)", (title,))[1]


def list_chats():
    return run("SELECT id, title FROM chats ORDER BY id DESC")[0]


def add_message(chat_id, job, reply):
    run(
        "INSERT INTO messages (chat_id, job, reply) VALUES (?, ?, ?)",
        (chat_id, job, json.dumps(reply)),
    )


def get_messages(chat_id):
    rows = run(
        "SELECT job, reply FROM messages WHERE chat_id = ? ORDER BY id", (chat_id,)
    )[0]
    return [(job, json.loads(reply)) for job, reply in rows]