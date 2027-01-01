"""Put every way of matching through the same exam, and count what would have gone wrong.

    wardmatch eval dev --agent

The simple ways always return their most similar article, however bad it is. To be fair to them,
each one gets a cut-off below which it stays silent: the one that works best on dev.csv.
"""

import csv
import json
import time
from pathlib import Path

import numpy as np
from rapidfuzz import fuzz

from . import models
from .attributes import fold
from .match import match, packs_needed

ROOT = Path(__file__).parent.parent
RESULTS = ROOT / "eval" / "results"


def facts(text):
    return dict(x.split("=") for x in text.split(";") if x)


def lines(name):
    with open(ROOT / "eval" / f"{name}.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="|"))


def truth():
    with open(ROOT / "data" / "truth.csv", encoding="utf-8", newline="") as f:
        return {
            f"{t['supplier']} {t['sku']}": {"category": t["category"], **facts(t["attributes"])}
            for t in csv.DictReader(f)
        }


# Three results, not two. "Left to a person" is not a mistake, but it is not done either.
def judge(line, article_id, truths):
    """'right', 'wrong', or 'person' if nothing was matched automatically."""
    if article_id is None:
        return "person"
    wanted = {"category": line["category"], **facts(line["attributes"])}
    fits = line["expect"] == "match" and wanted.items() <= truths[article_id].items()
    return "right" if fits else "wrong"


def most_similar(articles, vectors):
    """The simple ways: a function from a text to the best article and its score."""
    texts = [fold(a.text) for a in articles]

    def letters(text):
        scores = [fuzz.token_set_ratio(fold(text), t) for t in texts]
        return int(np.argmax(scores)), max(scores)

    def meaning(text):
        scores = vectors @ models.embed_query(text)
        return int(np.argmax(scores)), float(np.max(scores))

    return {"letters": letters, "meaning": meaning}


# The simple ways get a fair chance: their cut-off is chosen for them, but only on the practice
# lines.
def best_cut_off(way, articles, truths):
    dev = lines("dev")
    answers = [(line, *way(line["text"])) for line in dev]

    def handled_well(cut_off):
        verdicts = [
            judge(ln, articles[i].id if s >= cut_off else None, truths) for ln, i, s in answers
        ]
        return sum(
            v == "right" or (v == "person" and ln["expect"] != "match")
            for v, (ln, _, _) in zip(verdicts, answers, strict=True)
        )

    return max(sorted({s for _, _, s in answers}), key=handled_well)


def score(name, answer, exam, truths):
    """Run one way over the exam. `answer` returns an article id or None, packs, and a remark."""
    rows = []
    for line in exam:
        start = time.perf_counter()
        article_id, packs, remark = answer(line["text"])
        rows.append(
            {
                "text": line["text"],
                "expect": line["expect"],
                "verdict": judge(line, article_id, truths),
                "article": article_id,
                "packs": packs,
                "seconds": round(time.perf_counter() - start, 3),
                **remark,
            }
        )
    count = {v: sum(r["verdict"] == v for r in rows) for v in ("right", "wrong", "person")}
    print(f"{name:10} {count}")
    return {"way": name, "count": count, "lines": rows}


def run(exam_name, articles, vectors, agent=None):
    exam, truths = lines(exam_name), truth()
    by_id = {a.id: a for a in articles}
    reports = []
    for name, way in most_similar(articles, vectors).items() if vectors is not None else ():
        cut_off = best_cut_off(way, articles, truths)

        def answer(text, way=way, cut_off=cut_off):
            i, s = way(text)
            line = next(ln for ln in exam if ln["text"] == text)
            fits = judge(line, articles[i].id, truths) == "right"
            remark = {"score": round(s, 4), "fits": fits}
            return (articles[i].id if s >= cut_off else None), None, remark

        reports.append(score(name, answer, exam, truths) | {"cut_off": round(cut_off, 3)})

    def rules(text, agent=None):
        r = match(text, articles, agent)
        offer = r.offers[0] if r.offers else None
        remark = {"outcome": r.outcome, "read_by": r.read_by, "read": r.reading.values}
        return offer and offer.article.id, offer and offer.packs, remark

    reports.append(score("rules", rules, exam, truths))
    if agent:
        reports.append(score("agent", lambda text: rules(text, agent), exam, truths))

    for report in reports:  # is the number of packs right, where a right article was matched?
        wanted = {ln["text"]: ln["quantity"] for ln in exam if ln["quantity"]}
        checked = [r for r in report["lines"] if r["verdict"] == "right" and r["text"] in wanted]
        good = 0
        for r in checked:
            unit, number = wanted[r["text"]].split("=")
            good += r["packs"] == packs_needed((unit, int(number)), by_id[r["article"]].pack)
        report["packs_right"] = [good, len(checked)]
    RESULTS.mkdir(exist_ok=True)
    for report in reports:
        with open(RESULTS / f"{exam_name}-{report['way']}.json", "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=1)
    return reports
