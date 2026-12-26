"""Write the fictional catalogue: five supplier price lists, and the truth about every article.

The suppliers, brands, prices and articles are invented. The formats and mistakes imitate real price
lists: abbreviations, two languages, broken umlauts, duplicates, mistyped GTINs, missing sizes.
`data/truth.csv` holds what each article really is. Only the evaluation reads it.

    python scripts/make_catalogue.py
"""

import csv
import random
from itertools import product
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"

YES_NO = ("yes", "no")
# Every variant that exists, per category. Attribute names are the ones in wardmatch/attributes.py.
VARIANTS = {
    "exam_glove": {"material": ("nitrile", "latex", "vinyl"), "size": ("XS", "S", "M", "L", "XL")},
    "surgical_glove": {
        "material": ("latex", "polyisoprene"),
        "size": ("6.0", "6.5", "7.0", "7.5", "8.0", "8.5"),
    },
    "iv_cannula": {
        "gauge": ("14", "16", "17", "18", "20", "22", "24"),
        "port": YES_NO,
        "safety": YES_NO,
    },
    "needle": {
        "gauge+length_mm": (
            ("18", "40"), ("19", "40"), ("20", "40"), ("20", "70"), ("21", "40"), ("21", "50"),
            ("22", "30"), ("22", "40"), ("23", "25"), ("23", "30"), ("25", "16"), ("25", "25"),
            ("26", "12"), ("27", "20"),
        )
    },
    "syringe": {"volume_ml": ("2", "5", "10", "20", "50"), "tip": ("luer_slip", "luer_lock")},
    "gauze": {
        "size_cm": ("5x5", "7.5x7.5", "10x10", "10x20"),
        "ply": ("8", "12"),
        "sterile": YES_NO,
    },
    "foley_catheter": {
        "ch": ("10", "12", "14", "16", "18", "20", "22"),
        "material": ("latex", "silicone"),
    },
    "suction_catheter": {"ch": ("6", "8", "10", "12", "14", "16", "18")},
    "dressing": {"size_cm": ("5x7.2", "6x8", "8x10", "8x15", "10x20", "10x25")},
    "infusion_set": {"light_protected": YES_NO},
    "extension_line": {"length_cm": ("10", "50", "100", "150", "200")},
    "bandage": {"width_cm": ("4", "6", "8", "10", "12")},
    "mask": {"mask_type": ("IIR", "FFP2", "FFP3")},
    "hand_sanitizer": {"volume_ml": ("100", "500", "1000")},
    "blood_tube": {
        "additive+volume_ml": (
            ("edta", "2.7"), ("edta", "4"), ("edta", "9"), ("citrate", "2.7"), ("citrate", "3"),
            ("serum", "5"), ("serum", "7.5"), ("serum", "9"), ("heparin", "4"), ("heparin", "7.5"),
        )
    },
}  # fmt: skip

PACKS = {  # pieces per pack, and a rough price per piece in euros
    "exam_glove": ((100, 200), 0.05), "surgical_glove": ((50,), 0.55),
    "iv_cannula": ((50,), 0.8), "needle": ((100,), 0.03), "syringe": ((100, 50), 0.09),
    "gauze": ((50, 100), 0.06), "foley_catheter": ((10,), 2.1), "suction_catheter": ((50, 100), 0.25),
    "dressing": ((50, 25), 0.3), "infusion_set": ((100,), 0.7), "extension_line": ((50, 25), 0.6),
    "bandage": ((20,), 0.4), "mask": ((50, 20), 0.25), "hand_sanitizer": ((1, 10), 4.0),
    "blood_tube": ((50, 100), 0.12),
}  # fmt: skip

# Names per category: full German, abbreviated German, English.
NAMES = {
    "exam_glove": ("Untersuchungshandschuhe", "U-HANDSCH.", "Examination gloves"),
    "surgical_glove": ("OP-Handschuhe steril", "OP-HANDSCH. ST.", "Surgical gloves sterile"),
    "iv_cannula": ("Venenverweilkanüle", "VVK", "Peripheral IV catheter"),
    "needle": ("Injektionskanüle", "EINMALKAN.", "Hypodermic needle"),
    "syringe": ("Einmalspritze 3-teilig", "SPRITZE 3TLG", "Disposable syringe"),
    "gauze": ("Mullkompressen", "KOMPR. MULL", "Gauze swabs"),
    "foley_catheter": ("Ballonkatheter 2-Wege", "BLASENKATH. 2W", "Foley catheter 2-way"),
    "suction_catheter": ("Absaugkatheter", "ABSAUGKATH.", "Suction catheter"),
    "dressing": ("Wundverband selbsthaftend steril", "WUNDVERB. ST.", "Adhesive wound dressing sterile"),
    "infusion_set": ("Infusionsgerät 180 cm", "INF.GERAET 180CM", "Infusion set 180 cm"),
    "extension_line": ("Verlängerungsleitung", "VERL.LTG", "Extension line"),
    "bandage": ("Elastische Fixierbinde", "FIXIERBINDE EL.", "Elastic conforming bandage"),
    "mask": ("Mund-Nasen-Schutz", "MASKE", "Face mask"),
    "hand_sanitizer": ("Händedesinfektionsmittel", "HAENDEDESINF.", "Hand disinfectant"),
    "blood_tube": ("Blutentnahmeröhrchen", "BLUTENTN.ROEHR.", "Blood collection tube"),
}  # fmt: skip

WORDS = {
    "material": {
        "nitrile": ("Nitril", "NITR.", "nitrile"),
        "latex": ("Latex", "LATEX", "latex"),
        "vinyl": ("Vinyl", "VINYL", "vinyl"),
        "polyisoprene": ("latexfrei (Polyisopren)", "PI LATEXFR.", "polyisoprene, latex-free"),
        "silicone": ("Vollsilikon", "SILIK.", "all-silicone"),
    },
    "port": {"yes": ("mit Zuspritzport", "M.PORT", "with injection port"),
             "no": ("ohne Zuspritzport", "O.PORT", "without port")},
    "safety": {"yes": ("mit Sicherheitsmechanismus", "SAFETY", "safety"), "no": ("", "", "")},
    "sterile": {"yes": ("steril", "ST.", "sterile"), "no": ("unsteril", "UNST.", "non-sterile")},
    "tip": {"luer_slip": ("Luer-Ansatz", "LUER", "Luer slip"),
            "luer_lock": ("Luer-Lock", "LL", "Luer lock")},
    "light_protected": {"yes": ("lichtgeschützt", "LICHTSCH.", "light-protected"),
                        "no": ("transparent", "TRANSP.", "clear")},
    "mask_type": {"IIR": ("Typ IIR", "IIR", "Type IIR"), "FFP2": ("FFP2",) * 3, "FFP3": ("FFP3",) * 3},
    "additive": {"edta": ("EDTA", "EDTA K3", "K3 EDTA"), "citrate": ("Citrat", "CITRAT", "citrate"),
                 "serum": ("Serum", "SERUM", "serum clot activator"),
                 "heparin": ("Lithium-Heparin", "LI-HEP.", "lithium heparin")},
}  # fmt: skip

UNITS = {  # numbers with their unit: full German, abbreviated German, English
    "gauge": ("{} G", "{}G", "{} G"),
    "length_mm": ("{} mm", "{}MM", "{} mm"),
    "length_cm": ("{} cm", "{}CM", "{} cm"),
    "width_cm": ("{} cm x 4 m", "{}CMX4M", "{} cm x 4 m"),
    "volume_ml": ("{} ml", "{}ML", "{} ml"),
    "ply": ("{}-fach", "{}F.", "{} ply"),
    "ch": ("CH {}", "CH{}", "Fr {}"),
    "size_cm": ("{} cm", "{}", "{} cm"),
    "size": ("Größe {}", "GR.{}", "size {}"),
}

SUPPLIERS = {  # name: (brand, style 0/1/2 as in the tuples above, code prefix)
    "Kranich": ("KraniCare", 0, "KR"),
    "Dachs": ("DachsMed", 1, "D"),
    "Otter": ("OtterLine", 2, "OT-"),
    "Igel": ("IgelPro", 0, "IG"),
    "Luchs": ("LuchsTec", 2, "LX"),
}


def variants(category):
    keys = VARIANTS[category]
    for values in product(*keys.values()):
        attrs = {}
        for key, value in zip(keys, values, strict=True):
            names = key.split("+")
            attrs |= dict(zip(names, value if len(names) > 1 else (value,), strict=True))
        yield attrs


def gtin(rng):
    digits = "2" + "".join(
        rng.choices("0123456789", k=11)
    )  # GTINs starting with 2 are never public
    total = sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(digits))
    return digits + str(-total % 10)


def describe(category, attrs, style, omit=None):
    parts = [NAMES[category][style]]
    for name, value in attrs.items():
        if name == omit:
            continue
        if name in WORDS:
            text = WORDS[name][value][style]
        else:
            if style != 2:
                value = value.replace(".", ",")
            text = UNITS[name][style].format(value)
        if text:
            parts.append(text)
    if category == "exam_glove":
        parts.append(("puderfrei unsteril", "PF UNST.", "powder-free non-sterile")[style])
    return " ".join(parts)


def main():
    rng = random.Random(7)
    truth, lists = [], {}
    for supplier, (brand, style, prefix) in SUPPLIERS.items():
        rows = lists[supplier] = []
        for category in VARIANTS:
            packs, base = PACKS[category]
            for attrs in variants(category):
                for pack in packs:
                    if rng.random() > 0.6:
                        continue
                    sku = f"{prefix}{10000 + len(rows) * 7}"
                    # A few price lists forget the detail that matters.
                    omit = rng.choice(list(attrs)) if rng.random() < 0.02 else None
                    row = {
                        "sku": sku,
                        "gtin": gtin(rng),
                        "text": f"{brand} {describe(category, attrs, style, omit)}",
                        "pack": pack,
                        "price": round(pack * base * rng.uniform(0.8, 1.3), 2),
                    }
                    truth.append({"supplier": supplier, "sku": sku, "category": category,
                                  "attributes": ";".join(f"{k}={v}" for k, v in attrs.items()),
                                  "pack": pack})  # fmt: skip
                    rows.append(row)
                    if rng.random() < 0.03:  # the same article listed twice, worded differently
                        other = {0: 1, 1: 0, 2: 0}[style]
                        rows.append(row | {"text": describe(category, attrs, other)})
        for row in rows:
            if rng.random() < 0.02:  # one mistyped digit
                i = rng.randrange(1, 12)
                g = row["gtin"]
                row["gtin"] = g[:i] + str((int(g[i]) + rng.randint(1, 9)) % 10) + g[i + 1 :]
        rng.shuffle(rows)

    german = lambda n: f"{n:,.2f}".translate(str.maketrans(",.", ".,")) + " €"  # noqa: E731
    raw = DATA / "raw"
    raw.mkdir(parents=True, exist_ok=True)

    def write(name, columns, rows, delimiter=";", encoding="utf-8"):
        with open(raw / name, "w", newline="", encoding=encoding) as f:
            w = csv.writer(f, delimiter=delimiter)
            w.writerow(columns)
            w.writerows(rows)

    write("kranich.csv", ["Artikelnummer", "Bezeichnung", "VE", "EAN", "Preis/VE"],
          [(r["sku"], r["text"], f"{r['pack']} Stück", r["gtin"], german(r["price"])) for r in lists["Kranich"]],
          encoding="cp1252")  # fmt: skip
    write(
        "dachs.csv",
        ["ARTNR", "TEXT1", "EAN", "PREIS"],  # the pack size is inside the text
        [
            (r["sku"], f"{r['text']} VE{r['pack']}", r["gtin"], german(r["price"]))
            for r in lists["Dachs"]
        ],
    )
    write("otter.csv", ["item_no", "description", "uom", "gtin", "unit_price_eur"],
          [(r["sku"], r["text"], f"BX/{r['pack']}", r["gtin"], r["price"]) for r in lists["Otter"]],
          delimiter=",")  # fmt: skip
    write("igel.csv", ["Art.-Nr.", "Artikelbezeichnung", "Inhalt", "GTIN", "Preis"],  # broken umlauts
          [(r["sku"], r["text"].encode().decode("latin-1"), r["pack"], r["gtin"], german(r["price"]))
           for r in lists["Igel"]])  # fmt: skip
    write("luchs.csv", ["code", "name", "pack", "ean13", "price"],
          [(r["sku"], f"{r['text']}, box of {r['pack']}", "", r["gtin"], r["price"]) for r in lists["Luchs"]],
          delimiter="\t")  # fmt: skip

    with open(DATA / "truth.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, truth[0].keys())
        w.writeheader()
        w.writerows(truth)
    print(f"{sum(map(len, lists.values()))} rows, {len(truth)} articles")


if __name__ == "__main__":
    main()
