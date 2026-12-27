"""Builds the shop database in memory from the two JSON files.

The data is small and never changes while the server runs, so there is no database file to manage.
"""

import json
import re
import sqlite3
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

SCHEMA = """
CREATE TABLE products (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL,
    price_pkr INTEGER NOT NULL CHECK (price_pkr > 0), stock INTEGER NOT NULL CHECK (stock >= 0),
    material TEXT NOT NULL, size TEXT NOT NULL, colour TEXT NOT NULL, serves INTEGER,
    summary TEXT NOT NULL, search_text TEXT NOT NULL
);
CREATE TABLE policies (
    id TEXT PRIMARY KEY, title TEXT NOT NULL, text TEXT NOT NULL, search_text TEXT NOT NULL
);
"""


def words_in(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def searchable(*parts: str) -> str:
    """Lower-case words with a space before each one, so a search can match the start of a word."""
    return " " + " ".join(words_in(" ".join(parts))) + " "


def build_database() -> sqlite3.Connection:
    connection = sqlite3.connect(":memory:", check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.executescript(SCHEMA)
    for p in json.loads((DATA / "products.json").read_text(encoding="utf-8")):
        serves = f"serves {p['serves']} people" if p["serves"] else ""
        text = searchable(
            p["name"], p["category"], p["material"], p["size"], p["colour"],
            serves, p["summary"], p["keywords"],
        )  # fmt: skip
        connection.execute(
            "INSERT INTO products VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (p["id"], p["name"], p["category"], p["price_pkr"], p["stock"], p["material"],
             p["size"], p["colour"], p["serves"], p["summary"], text),
        )  # fmt: skip
    for s in json.loads((DATA / "policies.json").read_text(encoding="utf-8")):
        connection.execute(
            "INSERT INTO policies VALUES (?, ?, ?, ?)",
            (s["id"], s["title"], s["text"], searchable(s["title"], s["text"], s["keywords"])),
        )
    connection.commit()
    connection.execute("PRAGMA query_only = ON")  # From here on, no query can change the data.
    return connection
