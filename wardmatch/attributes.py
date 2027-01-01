"""Read what an order line or a catalogue text says: the kind of product, its details, the quantity.

One set of rules reads both sides, so that a request and an article can be compared fact by fact.
Every detail keeps the piece of text that proves it.
"""

import re
from dataclasses import dataclass, field

# What must be known before anything may be matched. The other details are checked if they are given.
# This is my own reading of what matters, not clinical guidance.
REQUIRED = {
    "exam_glove": ("material", "size"),
    "surgical_glove": ("material", "size"),
    "iv_cannula": ("gauge",),
    "needle": ("gauge", "length_mm"),
    "syringe": ("volume_ml",),
    "gauze": ("size_cm", "sterile"),
    "foley_catheter": ("ch", "material"),
    "suction_catheter": ("ch",),
    "dressing": ("size_cm",),
    "infusion_set": (),
    "extension_line": ("length_cm",),
    "bandage": ("width_cm",),
    "mask": ("mask_type",),
    "hand_sanitizer": ("volume_ml",),
    "blood_tube": ("additive",),
}
OPTIONAL = {
    "iv_cannula": ("port", "safety"),
    "syringe": ("tip",),
    "gauze": ("ply",),
    "infusion_set": ("light_protected",),
    "blood_tube": ("volume_ml",),
}

# The first rule that fits wins, so the special ones come first: a "Viggopflaster" is a plaster.
CATEGORIES = [
    ("dressing", r"pflaster|wundverb|klebeverb|wound dressing|adhesive dressing"),
    ("extension_line", r"verlangerung|verl\.|extension line|heidelberger"),
    ("suction_catheter", r"absaug|suction"),
    ("foley_catheter", r"blasen\w*kath|ballonkath|dauerkath|\bdk\b ?(?:\d|ch|silik|latex|fur)|foley|urinary cath"),
    ("blood_tube", r"rohrchen|roehr|blood collection|monovette|\btube\b.*(?:edta|serum|heparin|citrate)"),
    ("hand_sanitizer", r"hae?ndedes|hand (?:rub|disinf|sanit)"),
    ("surgical_glove", r"\bop[- ]?handsch|\bsurg.*glove|glove.*\bsurg|handschuhe? \bsteril"
                       r"|(?<!non )(?<!non-)(?<!nicht )\bsteril\w* (?:\w+ )?(?:handsch|glove)"),
    ("exam_glove", r"handsch|glove|\bglv\b|(?:nitrile|latex|vinyl).*\bexam|\bexam.*(?:nitrile|latex|vinyl)"),
    # "Syringe with needle" is a syringe, "needle for syringes" is a needle.
    ("needle", r"^(?!.*needle ?less)(?:(?!spritze|syr).)*needle"),
    ("syringe", r"(?<!zu)spritze|syringe|\bsyr\b"),
    ("iv_cannula", r"viggo|braunule|flexule|venule|verweilkan|venenkath|\bvvk\b"
                   r"|\bi\.?v\.? ?(?:cannula|catheter)|peripheral.*catheter"),
    ("needle", r"kanule|kan\.|needle|nadel"),
    ("bandage", r"binde|bandage"),
    ("gauze", r"kompr|gauze|sponge|\bmull"),
    ("infusion_set", r"infusion|\binf\.|giving set"),
    ("mask", r"mask|mundschutz|mund-nasen|ffp\d"),
]  # fmt: skip

# The same colour means a different size on a cannula in a vein (ISO 10555-5) and on a needle
# (ISO 6009). The same diameter does too, because one is measured outside a plastic tube.
COLOURS = {
    "iv_cannula": {"orang": "14", "grau|grey|gray": "16", "weis|white": "17", "grun|green": "18",
                   "rosa|pink": "20", "blau|blue": "22", "gelb|yellow": "24", "violett|purple": "26"},
    "needle": {"rosa|pink": "18", "creme|cream": "19", "gelb|yellow": "20", "grun|green": "21",
               "schwarz|black": "22", "blau|blue": "23", "violett|lila|purple": "24",
               "orang": "25", "braun|brown": "26", "grau|grey|gray": "27"},
}  # fmt: skip
CH_COLOURS = {"schwarz|black": "10", "weis|white": "12", "grun|green": "14", "orang": "16",
              r"\brot|\bred\b": "18", "gelb|yellow": "20"}  # fmt: skip
DIAMETERS = {
    "iv_cannula": {"2.2": "14", "1.7": "16", "1.5": "17", "1.3": "18", "1.1": "20", "0.9": "22",
                   "0.7": "24"},
    "needle": {"1.2": "18", "1.1": "19", "0.9": "20", "0.8": "21", "0.7": "22", "0.6": "23",
               "0.55": "24", "0.5": "25", "0.45": "26", "0.4": "27", "0.3": "30"},
}  # fmt: skip

NUMBER = r"(?<!\d)(?<!\d\.)(\d+(?:\.\d+)?)"
AREA = NUMBER + r" ?(?:cm)? ?x ?(\d+(?:\.\d+)?)(?![\d.]| ?(?:inch|zoll|\"))"
LATEX_FREE = r"latex[- ]?(?:frei|free|fr\.|allerg)"
LATEX = r"latex(?![- ]?(?:frei|free|fr\.|allerg))"


# "10,0 x 10" and "10x10" become the same text, so that they can be compared.
def area(match):
    return f"{plain(match[1])}x{plain(match[2])}"


def plain(number):
    """'7.50' and '7.5' are the same number."""
    return f"{float(number):g}"


# Size can be written as a number, as a diameter or as a colour. The order is from clear to less
# clear.
def gauge_rules(category):
    diameters = DIAMETERS[category]
    return [
        (r"(?<![\d.x])(\d\d) ?(?:g\b|gauge)", lambda m: m[1]),
        (r"\bg ?(\d\d)\b", lambda m: m[1]),
        (r"(?<!\d)(?<!\d\.)(\d\.\d+)(?= ?(?:mm|x))", lambda m: diameters.get(plain(m[1]))),
        *COLOURS[category].items(),
    ]


CH_RULES = [
    (r"\b(?:ch|charr?\w*\.?|fr|dk)\.? ?(\d+)", lambda m: m[1]),
    (r"(?<!\d)(?<!\d\.)(\d+) ?(?:ch\b|charr|fr\b|er\b)", lambda m: m[1]),
    *CH_COLOURS.items(),
]
VOLUME_RULES = [
    (r"(?<![\d./])(\d+)/\d+ ?ml", lambda m: m[1]),  # "50/60 ml" is a 50 ml syringe
    (r"(?<![\d./])(\d+(?:\.\d+)?) ?(?:ml|cc)\b", lambda m: plain(m[1])),
    (NUMBER + r" ?(?:l|liter|litre)\b", lambda m: plain(float(m[1]) * 1000)),
]
NOT_STERILE = r"\bunst(?:eril\w*|\.)|\bnon-? ?sterile|\bnicht steril\w*"

# For every category, the details and the rules that find them.
RULES = {
    "exam_glove": {
        "material": [(r"nitril|nitr\.", "nitrile"), (r"vinyl", "vinyl"), (r"neopren", "neoprene"),
                     (LATEX, "latex")],
        "size": [(r"\bxxl\b", "XXL"), (r"\bxl\b", "XL"), (r"\bxs\b", "XS"),
                 (r"\b(?:l|large|gros)\b", "L"), (r"\b(?:m|medium|mittel)\b", "M"),
                 (r"\b(?:s|small|klein)\b", "S")],
    },
    "surgical_glove": {
        "material": [(rf"polyisopren|{LATEX_FREE}", "polyisoprene"), (LATEX, "latex")],
        "size": [(r"\b(\d) 1/2", lambda m: f"{m[1]}.5"),
                 (r"(?<!\d)(?<!\d\.)(\d(?:\.\d)?)(?![\d./]| 1/2)", lambda m: f"{float(m[1]):.1f}")],
    },
    "iv_cannula": {
        "gauge": gauge_rules("iv_cannula"),
        "port": [(r"(?:ohne|without|\bo\.) ?(?:port|zuspritz\w*)", "no"),
                 (r"port\b|zuspritz\w*", "yes")],
        "safety": [(r"safety|sicherheit\w*", "yes")],
    },
    "needle": {
        "gauge": gauge_rules("needle"),
        "length_mm": [(r"(?<!\d)(?<!\d\.)(\d\d) ?mm", lambda m: m[1]),
                      (r"\dx? ?x ?(\d\d)\b", lambda m: m[1])],
    },
    "syringe": {
        "volume_ml": [*VOLUME_RULES, (r"(?<!\d)(?<!\d\.)(\d+)er\b", lambda m: m[1])],
        "tip": [(r"luer[- ]?lock|\bll\b", "luer_lock"),
                (r"luer(?![- ]?lock)(?:[- ]?slip)?|\bslip\b", "luer_slip")],
    },
    "gauze": {
        "size_cm": [(AREA, area)],
        "sterile": [(NOT_STERILE, "no"),
                    (r"\bst(?:eril\w*|\.)", "yes")],
        "ply": [(r"(?<!\d)(?<!\d\.)(\d+)[- ]?(?:fach|ply|f\b)", lambda m: m[1])],
    },
    "foley_catheter": {
        "ch": CH_RULES,
        "material": [(rf"silik|silicon|{LATEX_FREE}", "silicone"), (LATEX, "latex")],
    },
    "suction_catheter": {"ch": CH_RULES},
    "dressing": {"size_cm": [(AREA, area)]},
    "infusion_set": {
        "light_protected": [(r"lichtgesch\w*|lichtsch\w*|uv-?schutz|light[- ]protected", "yes"),
                            (r"transp\w*|\bclear\b|\bnormal\b", "no")],
    },
    "extension_line": {
        "length_cm": [(NUMBER + r" ?cm", lambda m: plain(m[1])),
                      (NUMBER + r" ?m(?:eter)?\b", lambda m: plain(float(m[1]) * 100))],
    },
    "bandage": {"width_cm": [(NUMBER + r" ?cm", lambda m: plain(m[1]))]},
    "mask": {"mask_type": [(r"\biir\b", "IIR"), (r"\bffp ?2\b", "FFP2"), (r"\bffp ?3\b", "FFP3")]},
    "hand_sanitizer": {"volume_ml": VOLUME_RULES},
    "blood_tube": {
        "additive": [(r"edta", "edta"), (r"citrat|gerinnung", "citrate"), (r"serum", "serum"),
                     (r"heparin|li-hep", "heparin")],
        "volume_ml": VOLUME_RULES,
    },
}  # fmt: skip

COUNT = r"(?<![\d.x/])(?<!\dx )(?<!\d x )(\d+) ?"
QUANTITY = [
    ("packs", COUNT + r"(?:x )?(?:pack\w*|pck|pkg|box(?:es)?)\b\.?"),
    ("pieces", COUNT + r"(?:stuck|stk|st|pcs|pieces|rollen|fl)\b\.?"),
    ("packs", r"^(\d+) ?x (?=[a-z])"),
    ("pieces", r"\bx(\d{2,})$"),
]


FILLERS = {"mit", "with", "und", "and", "für", "for", "von", "the", "bitte", "please"}


# A value never travels alone. The words that prove it come with it.
@dataclass
class Detail:
    value: str
    quote: str


# What I understood from a line. "unclear" is its own place, because two answers are not the same
# as no answer.
@dataclass
class Reading:
    category: str | None = None
    details: dict[str, Detail] = field(default_factory=dict)
    unclear: dict[str, list[str]] = field(default_factory=dict)  # details with two different values
    quantity: tuple[str, int] | None = None  # ("packs", 3) or ("pieces", 200)
    rest: str = ""  # the line without everything that was understood

    @property
    def values(self):
        return {name: d.value for name, d in self.details.items()}

    @property
    def missing(self):
        return [n for n in REQUIRED.get(self.category, ()) if n not in self.details]

    def unused_words(self, text):
        """Words that had no influence on the result, so that a person can look at them."""
        words = re.finditer(r"[^\W\d_]{3,}", text)
        return [
            m[0]
            for m in words
            if self.rest[m.start() : m.end()] == m[0] and m[0].lower() not in FILLERS
        ]


FOLD = str.maketrans("äöüß×", "aousx")


def fold(text):
    """Lower case, no umlauts, points in numbers. Keeps the length, so positions stay valid."""
    text = "".join(c.lower() if len(c.lower()) == 1 else c for c in text)
    return re.sub(r"(?<=\d),(?=\d)", ".", text.translate(FOLD))


def blank(text, start, end):
    return text[:start] + " " * (end - start) + text[end:]


def read(text, category=None):
    """Read a line. The kind of product is found by the rules, unless somebody else knows it."""
    folded = fold(text)
    reading = Reading(category=category, rest=text)
    for unit, pattern in QUANTITY:
        if m := re.search(pattern, folded):
            reading.quantity = (unit, int(m[1]))
            # The number of packs must not be read as a size.
            folded = blank(folded, *m.span())
            reading.rest = blank(reading.rest, *m.span())
            break
    if category is None:
        for name, pattern in CATEGORIES:
            if m := re.search(pattern, folded):
                reading.category = name
                reading.rest = blank(reading.rest, *m.span())
                break
    for name, rules in RULES.get(reading.category, {}).items():
        found, left = {}, folded
        for pattern, value in rules:
            for m in re.finditer(pattern, left):
                v = value(m) if callable(value) else value
                if v:
                    found.setdefault(v, text[m.start() : m.end()].strip())
                    # Read once is enough: the "Port" in "ohne Port" is not a port.
                    left = blank(left, *m.span())
                    reading.rest = blank(reading.rest, *m.span())
        # One value is an answer. Two values are a question for the ward, and I never pick one of
        # them.
        if len(found) == 1:
            ((value, quote),) = found.items()
            reading.details[name] = Detail(value, quote)
        elif found:
            reading.unclear[name] = list(found)
    return reading
