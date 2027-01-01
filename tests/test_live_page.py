"""The live page must give the same answers as the app, and show the AI as it was."""

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent


@pytest.fixture
def play(monkeypatch):
    monkeypatch.syspath_prepend(ROOT / "website")
    import play

    return lambda line: json.loads(play.play(line))


def test_it_matches_asks_and_says_no(play):
    assert play("Viggo grün mit Port 150 St")["offers"][0]["packs"] == 3
    assert play("Kompressen 10x10")["outcome"] == "ask"
    no = play("VVK 19G")
    assert (no["outcome"], no["offers"]) == ("none", [])
    assert no["nearest"]


def test_a_digit_too_much_is_shown(play):
    assert play("9999 Pack Viggo rosa")["unusual"]


def test_the_recorded_answers_are_the_ones_from_the_exam():
    page = (ROOT / "website" / "play.js").read_text(encoding="utf-8")
    shown = dict(re.findall(r'line: "(.+?)", said: ".+?", right: (true|false)', page))
    exam = json.loads((ROOT / "eval/results/test-agent.json").read_text(encoding="utf-8"))
    verdicts = {x["text"]: x["verdict"] for x in exam["lines"] if x["read_by"] == "agent"}
    assert len(shown) == 4
    for line, right in shown.items():
        assert verdicts[line] == ("right" if right == "true" else "wrong")
