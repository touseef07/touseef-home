"""Every question the server can ask the database. All values go in as parameters."""

import sqlite3
from difflib import get_close_matches
from typing import Any

from app.seed import build_database, words_in

Row = dict[str, Any]

CATEGORIES = {
    "dining": "Dinner sets, cups, glasses, cutlery and serving dishes",
    "kitchen": "Cookware, spice boxes, jars and kitchen tools",
    "bedding": "Bed sheets, quilts, pillows, throws and cushion covers",
    "lighting": "Lamps, lanterns, ceiling lights and string lights",
    "decor": "Mirrors, clocks, vases, planters, rugs and wall art",
    "storage": "Baskets, chests, shoe racks and organisers",
}

# Words that say nothing about what the visitor wants.
FILLER = frozenset(
    "a an and any are at be can cost costs do does for from get give have how i in is it me my "
    "need of on or people person please rs rupees pkr show some something the to under want "
    "what when which with you your".split()
)

PRODUCT_COLUMNS = "id, name, category, price_pkr, stock, material, size, colour, serves, summary"


class ShopDatabase:
    def __init__(self) -> None:
        self._db: sqlite3.Connection = build_database()
        self._vocabulary = {
            table: {
                word
                for row in self._db.execute(f"SELECT search_text FROM {table}")  # noqa: S608
                for word in row["search_text"].split()
            }
            for table in ("products", "policies")
        }

    def _terms(self, words: str, table: str) -> list[str]:
        """The useful words of a question, with small spelling mistakes corrected."""
        vocabulary = self._vocabulary[table]
        terms: list[str] = []
        for word in words_in(words):
            if word in FILLER:
                continue
            if len(word) > 3 and word.endswith("s"):
                word = word[:-1]
            if len(word) > 3 and not any(known.startswith(word) for known in vocabulary):
                word = next(iter(get_close_matches(word, vocabulary, n=1, cutoff=0.8)), word)
            if word not in terms:
                terms.append(word)
        return terms

    @staticmethod
    def _score(terms: list[str]) -> tuple[str, list[str]]:
        """SQL that counts how many terms a row holds. Short terms must match a whole word."""
        if not terms:
            return "0", []
        patterns = [f"% {term}%" if len(term) > 2 else f"% {term} %" for term in terms]
        return " + ".join("(search_text LIKE ?)" for _ in terms), patterns

    def search_products(
        self,
        words: str = "",
        category: str | None = None,
        max_price: int | None = None,
        in_stock: bool = False,
        limit: int = 12,
    ) -> list[Row]:
        terms = self._terms(words, "products")
        if words.strip() and not terms:
            return []
        score, patterns = self._score(terms)
        # A product must hold more than half of the words, so one shared word is not enough.
        needed = len(terms) // 2 + 1 if terms else 0
        rows = self._db.execute(
            f"""SELECT {PRODUCT_COLUMNS} FROM (SELECT *, {score} AS score FROM products)
                WHERE score >= ?
                  AND (? IS NULL OR category = ?)
                  AND (? IS NULL OR price_pkr <= ?)
                  AND (NOT ? OR stock > 0)
                ORDER BY score DESC, stock > 0 DESC, price_pkr, id LIMIT ?""",  # noqa: S608
            (*patterns, needed, category, category, max_price, max_price, in_stock, limit),
        )
        return [dict(row) for row in rows]

    def get_product(self, product_id: str) -> Row | None:
        row = self._db.execute(
            f"SELECT {PRODUCT_COLUMNS} FROM products WHERE id = ?",  # noqa: S608
            (product_id,),
        ).fetchone()
        return dict(row) if row else None

    def search_policies(self, words: str, limit: int = 3) -> list[Row]:
        terms = self._terms(words, "policies")
        if not terms:
            return []
        score, patterns = self._score(terms)
        rows = self._db.execute(
            f"""SELECT id, title, text FROM (SELECT *, {score} AS score FROM policies)
                WHERE score >= ? ORDER BY score DESC, id LIMIT ?""",  # noqa: S608
            (*patterns, len(terms) // 2 + 1, limit),
        )
        return [dict(row) for row in rows]

    def all_policies(self) -> list[Row]:
        return [dict(row) for row in self._db.execute("SELECT id, title, text FROM policies")]

    def categories(self) -> list[Row]:
        counts = dict(
            self._db.execute("SELECT category, COUNT(*) FROM products GROUP BY category").fetchall()
        )
        return [
            {"category": name, "contains": contains, "products": counts.get(name, 0)}
            for name, contains in CATEGORIES.items()
        ]
