"""Decide what happens to an order line: match it, ask the ward, or say that nobody sells it.

An article only fits if every detail in the request is stated in the article and is the same.
"Almost the same" does not exist here: an 18G cannula is not a 20G cannula.
"""

import math
from dataclasses import dataclass, field

from .attributes import OPTIONAL, REQUIRED, Reading, read
from .clean import Article

LABELS = {
    "material": "material", "size": "size", "gauge": "gauge", "length_mm": "length in mm",
    "volume_ml": "volume in ml", "size_cm": "size in cm", "sterile": "sterile or not",
    "ch": "size in CH", "length_cm": "length in cm", "width_cm": "width in cm",
    "mask_type": "mask type", "additive": "additive", "port": "injection port",
    "safety": "safety version", "tip": "tip", "ply": "number of layers",
    "light_protected": "light protection",
}  # fmt: skip


# One comparison, like one line on a checklist: what the ward wants, and what the price list says.
@dataclass
class Check:
    name: str
    wanted: str
    found: str | None  # None: the price list does not say

    @property
    def ok(self):
        return self.wanted == self.found


@dataclass
class Offer:
    article: Article
    packs: int | None  # how many packs to order, if the line says how much is needed


@dataclass
class Result:
    outcome: str  # "match", "ask" or "none"
    reading: Reading
    message: str
    offers: list[Offer] = field(default_factory=list)  # equal articles, cheapest per piece first
    read_by: str = "rules"


# I compare detail by detail and not text by text. "VVK 18G" and "Viggo grün" share no letters in
# a row, but both mean size 18.
def compare(reading, article):
    return [Check(n, d.value, article.details.get(n)) for n, d in reading.details.items()]


# Wards count pieces, suppliers sell packs. I always round up, because half a pack cannot be
# ordered, and too few pieces are worse than a few left over.
def packs_needed(quantity, pack):
    if quantity is None:
        return None
    unit, number = quantity
    return number if unit == "packs" else math.ceil(number / pack)


def is_unusual(packs, limit=20):
    """Is this so many packs that somebody may have typed a digit too much?

    I only raise a hand here. I never change the number, because a big order can also be right.
    """
    # A line without a quantity gives None. Python cannot compare None with a number, so this
    # question comes first. "No number" is not the same as "a huge number".
    if packs is None:
        return False
    # Exactly 20 is still normal. "More than the limit" means that it starts at 21.
    return packs > limit


def decide(reading, articles):
    """The decision for a finished reading. No model is involved from here on."""
    # The order of these questions matters. Everything that is unsure leaves here, so that only
    # complete lines are compared below.
    if reading.category is None:
        return Result("ask", reading, "I do not recognise a product in this line.")
    if reading.unclear:
        names = ", ".join(f"{LABELS[n]} ({' or '.join(v)})" for n, v in reading.unclear.items())
        return Result("ask", reading, f"The line says two different things: {names}.")
    if reading.missing:
        names = " and ".join(LABELS[n] for n in reading.missing)
        return Result("ask", reading, f"Missing: {names}.")
    # all() is strict on purpose: one wrong detail is enough to throw an article out.
    fitting = [
        a
        for a in articles
        if a.category == reading.category and all(c.ok for c in compare(reading, a))
    ]
    if not fitting:
        return Result("none", reading, "No article in the catalogue has all of these details.")
    # Price per piece, not per pack. Otherwise a small pack would look cheap.
    fitting.sort(key=lambda a: a.piece_price)
    offers = [Offer(a, packs_needed(reading.quantity, a.pack)) for a in fitting]
    suppliers = len({a.supplier for a in fitting})
    message = f"{len(offers)} fitting articles from {suppliers} suppliers."
    return Result("match", reading, message, offers)


def allowed_details(category):
    return REQUIRED[category] + OPTIONAL.get(category, ())


def match(text, articles, agent=None):
    """Rules first. The agent only gets the lines that the rules cannot finish."""
    reading = read(text)
    # The agent is slow and sometimes wrong, so it only gets what the rules had to leave open.
    if agent and (reading.category is None or reading.missing):
        return agent.solve(text, reading)
    return decide(reading, articles)
