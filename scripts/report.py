"""Write the measured numbers into the documents, so that nobody types them.

python scripts/report.py
"""

import json
import re
import statistics
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent.parent
NAMES = {
    "letters": "Similar letters",
    "meaning": "Similar meaning (embeddings)",
    "rules": "Rules, then compare facts",
    "agent": "Rules and agent, then compare facts",
}
COLOURS = {"right": "#15803D", "person": "#F59E0B", "wrong": "#B91C1C"}


def load(exam):
    return {
        way: json.loads((ROOT / f"eval/results/{exam}-{way}.json").read_text(encoding="utf-8"))
        for way in NAMES
    }


def table(exam):
    reports = load(exam)
    possible = sum(ln["expect"] == "match" for ln in reports["rules"]["lines"])
    # HTML, because a Markdown table cannot have fixed column widths.
    heads = [f"Right, of {possible}", "Wrong", "Left to a person", "Slowest line"]
    rows = [
        "<table>",
        '<tr><th width="280" align="left">Way</th>'
        + "".join(f'<th width="140" align="left">{h}</th>' for h in heads)
        + "</tr>",
    ]
    for way, name in NAMES.items():
        c = reports[way]["count"]
        slowest = max(ln["seconds"] for ln in reports[way]["lines"])
        time = "under 0.1 s" if slowest < 0.1 else f"{slowest:.1f} s"
        cells = [name, c["right"], c["wrong"], c["person"], time]
        rows.append("<tr>" + "".join(f"<td>{cell}</td>" for cell in cells) + "</tr>")
    rows.append("</table>")
    return "\n".join(rows)


def careful(report, wrong_allowed):
    """The best a similarity could do on this very exam, if so many mistakes were allowed."""
    best = 0
    for cut_off in {ln["score"] for ln in report["lines"]}:
        # Above the cut-off everything is matched, below it nothing is.
        taken = [ln for ln in report["lines"] if ln["score"] >= cut_off]
        if sum(not ln["fits"] for ln in taken) <= wrong_allowed:
            best = max(best, sum(ln["fits"] for ln in taken))
    return best


def facts():
    test = load("test")
    agent = test["agent"]
    asked = [ln for ln in agent["lines"] if ln["read_by"] == "agent"]
    right, wrong = (agent["count"][v] - test["rules"]["count"][v] for v in ("right", "wrong"))
    all_wrong = agent["count"]["wrong"]
    good, checked = agent["packs_right"]
    middle = statistics.median(ln["seconds"] for ln in asked)
    return "\n".join(
        [
            f"- **The agent is a mixed gain.** It read the {len(asked)} lines that the rules could not finish. {right} more were right, and {wrong} more were wrong. So the review desk never calls its matches ready: a person has to check them.",
            f"- **Similar meaning cannot see details.** With only {all_wrong} mistakes allowed, it would match {careful(test['meaning'], all_wrong)} lines, even with the best possible cut-off.",
            f"- **The number of packs** was right in {good} of {checked} matched lines that name a quantity.",
            f"- **Time:** the rules need no measurable time. The agent took {middle:.0f} s for a typical line.",
        ]
    )


def chart():
    reports = load("test")
    parts = []
    for i, (way, name) in enumerate(NAMES.items()):
        y, x = 96 + i * 76, 360
        parts.append(
            f'<text x="340" y="{y + 27}" text-anchor="end" font-size="16">{escape(name)}</text>'
        )
        for verdict, colour in COLOURS.items():
            n = reports[way]["count"][verdict]
            w = n * 7.8
            if n:
                parts.append(
                    f'<rect x="{x}" y="{y}" width="{w - 2}" height="42" rx="4" fill="{colour}"/>'
                )
                ink = "#111827" if verdict == "person" else "#fff"
                if n > 2:
                    parts.append(f'<text x="{x + w / 2 - 1}" y="{y + 27}" text-anchor="middle" font-size="16" font-weight="700" fill="{ink}">{n}</text>')  # fmt: skip
                else:
                    parts.append(f'<text x="{x + w + 4}" y="{y + 27}" font-size="16" font-weight="700" fill="{colour}">{n}</text>')  # fmt: skip
            x += w
    legend = [
        ("right", "right article"),
        ("person", "left to a person"),
        ("wrong", "wrong article"),
    ]
    for i, (verdict, words) in enumerate(legend):
        parts.append(
            f'<rect x="{360 + i * 190}" y="54" width="16" height="16" rx="4" fill="{COLOURS[verdict]}"/>'
        )
        parts.append(f'<text x="{383 + i * 190}" y="67" font-size="14">{words}</text>')
    counts = "; ".join(f"{NAMES[w]}: {r['count']}" for w, r in reports.items())
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 410" font-family="Segoe UI, Helvetica, Arial, sans-serif" '
        f'role="img" aria-labelledby="t d" fill="#111827"><title id="t">What happens to 100 unseen order lines</title><desc id="d">{escape(counts)}</desc>'
        '<rect x="1" y="1" width="1198" height="408" rx="20" fill="#F8FAFC" stroke="#CBD5E1"/>'
        '<text x="36" y="40" font-size="20" font-weight="700">What happens to 100 unseen order lines</text>'
        + "\n".join(parts)
        + "</svg>\n"
    )


def fill(file, name, content):
    path = ROOT / file
    old = path.read_text(encoding="utf-8")
    pattern = rf"(<!-- {name}:start -->\n)(?:.*?\n)?(<!-- {name}:end -->)"
    new, found = re.subn(pattern, lambda m: m[1] + content + "\n" + m[2], old, flags=re.S)
    assert found, f"{file} has no place for {name}"
    path.write_text(new, encoding="utf-8")


def main():
    (ROOT / "docs/diagrams/results.svg").write_text(chart(), encoding="utf-8")
    fill("README.md", "test", table("test"))
    fill("README.md", "facts", facts())
    fill("docs/05-evaluation.md", "test", table("test"))
    fill("docs/05-evaluation.md", "dev", table("dev"))
    fill("docs/05-evaluation.md", "facts", facts())


if __name__ == "__main__":
    main()
