"""Turn the raw supplier price lists into one clean list of articles.

Every supplier has its own columns, separators, encodings and habits. What is repaired, dropped or
only reported is counted, so nothing disappears silently.
"""

import csv
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from .attributes import read

RAW = Path(__file__).parent.parent / "data" / "raw"


# Every supplier calls the columns differently. This small form says which name means what.
@dataclass
class PriceList:
    supplier: str
    file: str
    columns: tuple[str, str, str, str]  # article number, text, GTIN, price
    pack: str  # column with the pack size; may be the text itself
    delimiter: str = ";"
    encoding: str = "utf-8"


PRICE_LISTS = [
    PriceList("Kranich", "kranich.csv", ("Artikelnummer", "Bezeichnung", "EAN", "Preis/VE"), "VE",
              encoding="cp1252"),
    PriceList("Dachs", "dachs.csv", ("ARTNR", "TEXT1", "EAN", "PREIS"), "TEXT1"),
    PriceList("Otter", "otter.csv", ("item_no", "description", "gtin", "unit_price_eur"), "uom",
              delimiter=","),
    PriceList("Igel", "igel.csv", ("Art.-Nr.", "Artikelbezeichnung", "GTIN", "Preis"), "Inhalt"),
    PriceList("Luchs", "luchs.csv", ("code", "name", "ean13", "price"), "name", delimiter="\t"),
]  # fmt: skip

PACK = r"^(\d+)(?: Stück)?$|\b(?:VE|BX/|box of )(\d+)$"


@dataclass
class Article:
    id: str  # "Dachs D10112"
    supplier: str
    sku: str
    text: str
    pack: int
    price: float
    gtin: str
    gtin_ok: bool
    category: str | None
    details: dict[str, str]
    missing: list[str]  # details that matter and that the price list does not state

    @property
    def piece_price(self):
        return self.price / self.pack


def repair_umlauts(text):
    """'GrÃ¶Ã\\x9fe' is UTF-8 that somebody opened as Latin-1. Turn it back into 'Größe'."""
    try:
        return text.encode("latin-1").decode("utf-8")
    except UnicodeError:
        return text


# The last digit of a barcode number is calculated from the others. So a typing error can be
# noticed.
def valid_gtin(code):
    if not re.fullmatch(r"\d{13}", code):
        return False
    total = sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(code))
    return total % 10 == 0


def euros(text):
    """'1.234,50 €' and '1234.50' are the same price."""
    text = text.replace("€", "").strip()
    if "," in text:
        text = text.replace(".", "").replace(",", ".")
    return float(text)


# Nothing is thrown away in silence. Every repair is counted, and the numbers are shown to the
# person.
def load(raw=RAW):
    """All articles, and a count of what had to be done to them."""
    articles, report = {}, Counter()
    for source in PRICE_LISTS:
        with open(raw / source.file, encoding=source.encoding, newline="") as f:
            for row in csv.DictReader(f, delimiter=source.delimiter):
                report["rows"] += 1
                sku, original, gtin, price = (row[c] for c in source.columns)
                text = repair_umlauts(original)
                report["broken umlauts repaired"] += text != original
                m = re.search(PACK, row[source.pack])
                pack = int(m[1] or m[2])
                text = re.sub(r",? \b(?:VE|box of )\d+$", "", text)
                reading = read(text)
                article = Article(
                    f"{source.supplier} {sku}", source.supplier, sku, text, pack, euros(price),
                    gtin, valid_gtin(gtin), reading.category, reading.values, reading.missing,
                )  # fmt: skip
                twin = articles.get(article.id)
                if twin:  # listed twice: keep the text that says more
                    report["duplicates merged"] += 1
                    if len(twin.details) >= len(article.details):
                        continue
                articles[article.id] = article
    articles = list(articles.values())
    report["articles"] = len(articles)
    report["wrong check digit in the GTIN"] = sum(not a.gtin_ok for a in articles)
    report["important detail missing in the text"] = sum(bool(a.missing) for a in articles)
    report["kind of product not recognised"] = sum(a.category is None for a in articles)
    return articles, dict(report)
