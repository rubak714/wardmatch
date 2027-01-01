"""Find catalogue articles that look like a text: by keyword, by meaning, or both.

The search only proposes. Whether an article really fits is decided in match.py.
"""

import re
import sqlite3

import numpy as np

from . import models
from .attributes import fold

RRF_K = 60  # the usual constant for merging rankings


# Two ways of searching, because each one misses something. Keywords miss other words for the same
# thing, and meaning misses small numbers like 18 and 20.
class Search:
    def __init__(self, articles, vectors=None):
        self.articles = articles
        self.vectors = vectors  # one row per article, or None without a model
        # Trigrams find "Handschuhe" inside "Untersuchungshandschuhe".
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.db.execute("CREATE VIRTUAL TABLE words USING fts5(text, tokenize='trigram')")
        self.db.executemany(
            "INSERT INTO words (rowid, text) VALUES (?, ?)",
            [(i, fold(a.text)) for i, a in enumerate(articles)],
        )

    def by_keyword(self, text, limit=50):
        words = [w for w in re.findall(r"[\w.]+", fold(text)) if len(w) >= 3]
        if not words:
            return []
        rows = self.db.execute(
            "SELECT rowid FROM words WHERE words MATCH ? ORDER BY rank LIMIT ?",
            (" OR ".join(f'"{w}"' for w in words), limit),
        )
        return [r[0] for r in rows]

    def by_meaning(self, text, limit=50):
        if self.vectors is None:
            return []
        scores = self.vectors @ models.embed_query(text)
        return np.argsort(-scores)[:limit].tolist()

    def both(self, text, limit=10):
        """Merge the two rankings by position, because their scores cannot be compared."""
        # This is called reciprocal rank fusion. A first place gives many points, a late place
        # few. An article that both lists like goes up.
        points = {}
        for ranking in (self.by_keyword(text), self.by_meaning(text)):
            for position, i in enumerate(ranking):
                points[i] = points.get(i, 0) + 1 / (RRF_K + position)
        return [self.articles[i] for i in sorted(points, key=points.get, reverse=True)[:limit]]
