"""The bridge between the live page and the rules. The rules are the same files as in the app.

There is no AI model in the browser. What the rules cannot finish stays a question for a person.
"""

import json

from wardmatch.clean import load
from wardmatch.match import LABELS, compare, is_unusual, match

ARTICLES, _ = load()


def show(article, reading, packs=None):
    return {
        "text": article.text,
        "supplier": article.supplier,
        "pack": article.pack,
        "piece": round(article.piece_price * 100, 1),
        "packs": packs,
        "checks": [
            [LABELS[c.name], c.wanted, c.found or "not stated", c.ok]
            for c in compare(reading, article)
        ],
    }


def nearest(reading):
    """The same product with the most details right. This helps a person, it is not a match."""
    same = [a for a in ARTICLES if a.category == reading.category]
    same.sort(key=lambda a: -sum(c.ok for c in compare(reading, a)))
    return [show(a, reading) for a in same[:3]]


def play(text):
    result = match(text, ARTICLES)
    reading = result.reading
    offers = [show(o.article, reading, o.packs) for o in result.offers]
    return json.dumps(
        {
            "outcome": result.outcome,
            "message": result.message,
            "product": (reading.category or "").replace("_", " "),
            "details": [[LABELS[n], d.value, d.quote] for n, d in reading.details.items()],
            "unused": reading.unused_words(text),
            "unusual": bool(offers) and is_unusual(offers[0]["packs"]),
            "offers": offers[:3],
            "nearest": nearest(reading) if result.outcome == "none" else [],
        }
    )
