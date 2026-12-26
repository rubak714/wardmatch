"""Download real product texts from the FDA's public device database, and keep two small samples.

`practice` may be looked at while working on the rules. `unseen` is only for measuring.

    python scripts/get_real_texts.py

Source: openFDA, device/udi (GUDID), public domain (CC0). https://open.fda.gov/apis/device/udi/
"""

import json
import random
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).parent.parent / "data" / "real" / "gudid.json"
PER_CODE, PER_COMPANY = 60, 6

# FDA product code -> the kind of product it is here
CODES = {
    "LZA": "exam_glove", "LYY": "exam_glove", "KGO": "surgical_glove", "FOZ": "iv_cannula",
    "FMI": "needle", "FMF": "syringe", "NAB": "gauze", "EZL": "foley_catheter",
    "BSY": "suction_catheter", "FXX": "mask", "JKA": "blood_tube",
}  # fmt: skip


def fetch(code):
    query = urllib.parse.urlencode({"search": f"product_codes.code:{code}", "limit": 1000})
    with urllib.request.urlopen(f"https://api.fda.gov/device/udi.json?{query}") as response:
        return json.load(response)


def main():
    rng = random.Random(7)
    samples, updated = {"practice": [], "unseen": []}, None
    for code, category in CODES.items():
        data = fetch(code)
        updated = data["meta"]["last_updated"]
        records = [r for r in data["results"] if len(r["product_codes"]) == 1]
        rng.shuffle(records)
        texts = set()
        for sample in samples.values():
            companies, kept = {}, 0
            for r in records:
                text, company = r.get("device_description", "").strip(), r["company_name"]
                if not text or text.lower() in texts or companies.get(company, 0) == PER_COMPANY:
                    continue
                texts.add(text.lower())
                companies[company] = companies.get(company, 0) + 1
                sterile = r.get("sterilization", {}).get("is_sterile")
                sample.append({"category": category, "text": text, "sterile": sterile,
                               "code": code, "key": r["public_device_record_key"]})  # fmt: skip
                kept += 1
                if kept == PER_CODE:
                    break
        print(code, category, data["meta"]["results"]["total"], "records")
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"source": "openFDA device/udi, CC0", "updated": updated, **samples}, f,
                  ensure_ascii=False, indent=1)  # fmt: skip


if __name__ == "__main__":
    main()
