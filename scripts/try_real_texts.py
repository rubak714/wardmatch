"""How well do the rules read real product texts? Compared with the FDA's own product code.

python scripts/try_real_texts.py practice
"""

import json
import sys
from collections import Counter
from pathlib import Path

from wardmatch.attributes import CATEGORIES, read

DATA = Path(__file__).parent.parent / "data" / "real" / "gudid.json"


def verdict(record):
    found = read(record["text"]).category
    return (
        "not recognised" if found is None else "right" if found == record["category"] else "wrong"
    )


def main(sample):
    records = json.loads(DATA.read_text(encoding="utf-8"))[sample]
    print("| Product | Right | Wrong | Not recognised |\n|---|---|---|---|")
    for category in [*(c for c, _ in CATEGORIES), None]:
        own = [r for r in records if category in (None, r["category"])]
        if own:
            n = Counter(map(verdict, own))
            name = category.replace("_", " ") if category else f"**all {len(own)}**"
            print(f"| {name} | {n['right']} | {n['wrong']} | {n['not recognised']} |")
    # Is anything called sterile that is not? Only where the text says something about it.
    told = [(r, read(r["text"], "gauze").values.get("sterile")) for r in records]
    told = [(r, s) for r, s in told if s and r["sterile"]]
    same = sum((s == "yes") == (r["sterile"] == "true") for r, s in told)
    print(f"\nSterile or not, as in the database: {same} of {len(told)} texts that say it")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "practice")
