"""Draw docs/diagrams/how-it-works.svg.    python scripts/make_diagram.py"""

from html import escape
from pathlib import Path

OUT = Path(__file__).parent.parent / "docs" / "diagrams" / "how-it-works.svg"
parts = []


def text(x, y, words, size=13, fill="#fff", weight=400, anchor="middle"):
    parts.append(
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
        f'text-anchor="{anchor}">{escape(words)}</text>'
    )


def box(x, y, w, h, colour, title, *lines):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{colour}"/>')
    top = y + h / 2 - 9 * len(lines) + 5
    text(x + w / 2, top, title, 17, weight=700)
    for i, line in enumerate(lines):
        text(x + w / 2, top + 21 + 18 * i, line)


def band(y, h, fill, edge, ink, title, command):
    parts.append(
        f'<rect x="24" y="{y}" width="1152" height="{h}" rx="16" fill="{fill}" stroke="{edge}" stroke-width="2"/>'
    )
    text(46, y + 30, title, 17, ink, 700, "start")
    text(1154, y + 30, command, 14, ink, 600, "end")


def arrow(path, label="", x=0, y=0):
    parts.append(
        f'<path d="{path}" fill="none" stroke="#334155" stroke-width="2.5" marker-end="url(#m)"/>'
    )
    if label:
        text(x, y, label, 13, "#334155", 600)


band(24, 178, "#FFFBEB", "#F59E0B", "#92400E", "ONCE: clean the catalogue", "wardmatch clean")
box(
    46, 72, 200, 106, "#B45309", "5 price lists", "own columns, own codes,", "broken umlauts, twins"
)
box(306, 72, 200, 106, "#C2410C", "Repair", "umlauts, prices, packs,", "duplicates, GTIN check")
box(
    566,
    72,
    220,
    106,
    "#BE185D",
    "Read the details",
    "product, size, sterile, ...",
    "same rules as for requests",
)
box(846, 72, 308, 106, "#1D4ED8", "665 checked articles", "searchable by keyword and by meaning")
for x in (248, 508, 788):
    arrow(f"M{x} 125H{x + 50}")

band(226, 420, "#F0FDFA", "#0F766E", "#115E59", "FOR EVERY ORDER LINE", "wardmatch serve")
box(46, 280, 200, 110, "#0F766E", "Order line", "“Viggo grün mit Port”")
box(306, 280, 200, 110, "#0E7490", "Rules read it", "every detail keeps", "the words that prove it")
box(
    846,
    280,
    308,
    110,
    "#1D4ED8",
    "Compare the facts",
    "every detail must be the same,",
    "almost the same does not exist",
)
arrow("M248 335H298")
arrow("M508 320H838", "nothing missing", 676, 310)
box(
    306,
    470,
    480,
    150,
    "#6D28D9",
    "Agent, only for what is left",
    "may report, search the catalogue, or give up",
    "every detail needs a quote from the line",
    "one quote proves one detail, a person checks the result",
)
arrow("M406 392V462", "something missing", 476, 432)
arrow("M740 468V350H838", "proven details", 800, 432)
box(846, 470, 142, 150, "#15803D", "Match", "all offers,", "price per piece")
box(1012, 470, 142, 150, "#B91C1C", "Ask", "what is missing,", "or nobody sells it")
arrow("M917 392V462")
arrow("M1083 392V462")

parts.append('<rect x="24" y="670" width="1152" height="56" rx="16" fill="#0F172A"/>')
text(
    600,
    704,
    "A person approves every order. The model never picks an article, and nothing leaves this computer.",
    16,
    weight=600,
)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 750" font-family="Segoe UI, Helvetica, Arial, sans-serif" '
    'role="img" aria-labelledby="t d"><title id="t">How WardMatch works</title><desc id="d">Above: five price lists are '
    "repaired, their details are read, and 665 articles are stored. Below: rules read an order line, an agent reads what "
    "is left and has to prove it, the facts are compared, and the line becomes a match or a question. A person approves "
    'every order.</desc><defs><marker id="m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
    'orient="auto"><path d="M0 0L10 5L0 10z" fill="#334155"/></marker></defs>'
    '<rect width="1200" height="750" rx="20" fill="#F8FAFC"/>' + "\n".join(parts) + "</svg>\n",
    encoding="utf-8",
)
