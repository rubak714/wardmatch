"""Everything that is needed to match lines, loaded once: articles, search, and the agent."""

import hashlib
import os
from pathlib import Path

import numpy as np

from . import models
from .agent import Agent
from .attributes import OPTIONAL
from .clean import load
from .match import LABELS, compare, is_unusual, match
from .search import Search

CACHE = Path(os.environ.get("WARDMATCH_CACHE", "var/vectors"))


# Turning 665 texts into numbers takes time. So I keep the result and name it after its content:
# if a text changes, the name changes, and it is calculated again.
def article_vectors(articles):
    """Vectors for the catalogue. They are computed again only if a text or the model changes."""
    texts = [a.text for a in articles]
    key = hashlib.sha256("\n".join([models.EMBED_MODEL, *texts]).encode()).hexdigest()[:16]
    file = CACHE / f"{key}.npy"
    if not file.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        np.save(file, models.embed(texts))
    return np.load(file)


# One place where everything comes together, so that the page and the command line give the same
# answer.
class Desk:
    def __init__(self, with_models=True):
        self.articles, self.cleaning = load()
        self.missing = models.missing() if with_models else None
        ready = self.missing == []
        self.search = Search(self.articles, article_vectors(self.articles) if ready else None)
        # Without the models, the rules still work. What they cannot read goes to a person.
        self.agent = Agent(self.articles, self.search) if ready else None

    def solve(self, text):
        """The proposal for one line, as plain data for the page."""
        result = match(text, self.articles, self.agent)
        reading = result.reading
        offers = [self.describe(o.article, reading, o.packs) for o in result.offers]
        # Nothing fits? Then I show what is similar, but I never call it a match.
        closest = [] if offers else self.search.both(text, 5)
        return {
            "outcome": result.outcome,
            "message": result.message,
            "read_by": result.read_by,
            "category": reading.category,
            "quantity": reading.quantity,
            "details": [
                {"label": LABELS[n], "value": d.value, "quote": d.quote}
                for n, d in reading.details.items()
            ],
            "unused": reading.unused_words(text),
            "unsaid": self.unsaid(reading, result.offers),
            # The cheapest offer is the one that is chosen first, so its packs are the ones I check.
            "unusual": bool(offers) and is_unusual(offers[0]["packs"]),
            "offers": offers,
            "closest": [self.describe(a, reading) for a in closest],
        }

    def unsaid(self, reading, offers):
        """Details that the line does not mention, although the fitting articles differ in them."""
        return [
            LABELS[name]
            for name in OPTIONAL.get(reading.category, ())
            if name not in reading.details
            and len({o.article.details.get(name) for o in offers}) > 1
        ]

    def describe(self, article, reading, packs=None):
        return {
            "id": article.id,
            "supplier": article.supplier,
            "sku": article.sku,
            "text": article.text,
            "pack": article.pack,
            "price": article.price,
            "piece_price": round(article.piece_price, 4),
            "gtin": article.gtin if article.gtin_ok else None,
            "packs": packs,
            "same_product": article.category == reading.category,
            "checks": [
                {"label": LABELS[c.name], "wanted": c.wanted, "found": c.found, "ok": c.ok}
                for c in compare(reading, article)
            ],
        }
