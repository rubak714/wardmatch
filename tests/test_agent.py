"""The agent with a model that says exactly what the test wants, also nonsense."""

import json

import pytest

from wardmatch import models
from wardmatch.agent import MAX_STEPS, Agent
from wardmatch.clean import load
from wardmatch.match import match
from wardmatch.search import Search


@pytest.fixture(scope="module")
def agent():
    articles = load()[0]
    return Agent(articles, Search(articles))


@pytest.fixture
def says(monkeypatch):
    """Let the model answer with these steps, one after the other. Returns what it was sent."""

    def script(*steps):
        steps, sent = list(steps), []

        def chat(messages, schema):
            sent.append((list(messages), schema))
            step = steps.pop(0)
            return step if isinstance(step, str) else json.dumps(step)

        monkeypatch.setattr(models, "chat", chat)
        return sent

    return script


def report(category, word="", **details):
    return {
        "action": "report_reading",
        "product_word": word,
        "category": category,
        "details": {n: {"quote": q, "value": v} for n, (q, v) in details.items()},
    }


ASK = {"action": "ask_person"}


def test_a_typing_error_is_solved(agent, says):
    says(report("exam_glove", material=("nitirl", "nitrile")))
    result = match("Handschuh nitirl M", agent.articles, agent)
    assert result.outcome == "match"
    assert result.read_by == "agent"
    assert result.offers[0].article.details == {"material": "nitrile", "size": "M"}


def test_an_invented_detail_is_refused(agent, says):
    """Qwen3 4B really did this: it "proved" that the compresses are unsterile with their size."""
    says(report("gauze", sterile=("Kompressen 10x10", "no")), ASK)
    result = match("Kompressen 10x10", agent.articles, agent)
    assert result.outcome == "ask"
    assert "sterile" not in result.reading.details


def test_one_word_cannot_prove_two_details(agent, says):
    says(report("needle", gauge=("Gr. 1", "20"), length_mm=("Gr. 1", "40")), ASK)
    assert match("Kanüle Gr. 1", agent.articles, agent).outcome == "ask"


def test_a_quote_from_the_catalogue_is_no_proof(agent, says):
    says(
        {"action": "search_catalogue", "query": "Venflon"},
        report("iv_cannula", "Venflon", gauge=("20 G", "20")),
        ASK,
    )
    assert match("Venflon", agent.articles, agent).outcome == "ask"


def test_the_agent_does_not_convert_units(agent, says):
    """Another real answer of Qwen3 4B. 2x2 inch are 5x5 cm."""
    says(report("gauze", size_cm=("2x2 inch", "10x10")), ASK)
    assert match("Mullkompresse 2x2 inch sterile", agent.articles, agent).outcome == "ask"


def test_the_agent_does_not_estimate_numbers(agent, says):
    """From the exam: "the big syringes" became 10 ml."""
    says(report("syringe", volume_ml=("großen", "10")), ASK)
    assert match("Spritzen, die großen", agent.articles, agent).outcome == "ask"


@pytest.mark.parametrize("word", ["Katheter", "Katheter CH 14", "CH 14", "", "Absaugkatheter"])
def test_the_agent_does_not_guess_the_product(agent, says, word):
    """From the exam: "Katheter CH 14" became a suction catheter."""
    says(report("suction_catheter", word), ASK)
    result = match("Katheter CH 14", agent.articles, agent)
    assert (result.outcome, result.reading.category) == ("ask", None)


def test_a_misspelled_product_is_understood(agent, says):
    says(report("syringe", "Sprizen", tip=("LL", "luer lock")))
    reading = match("Sprizen 10 ml LL", agent.articles, agent).reading
    assert (reading.category, reading.values["volume_ml"]) == ("syringe", "10")


def test_the_rules_win_against_the_agent(agent, says):
    says(report("exam_glove", size=("M", "L"), material=("nitirl", "nitrile")))
    assert match("Handschuh nitirl M", agent.articles, agent).reading.values["size"] == "M"


def test_the_tools_fit_the_line(agent, says):
    sent = says({"action": "search_catalogue", "query": "nitirl"}, ASK)
    match("Handschuh nitirl M", agent.articles, agent)
    first, second = (json.dumps(schema) for _, schema in sent)
    assert '"material"' in first and '"size"' not in first  # the size is known already
    assert "neoprene" not in first  # not in the catalogue, so it cannot be written
    assert "search_catalogue" in first and "search_catalogue" not in second


def test_it_stops(agent, says):
    wrong = report("gauze", sterile=("nonsense", "yes"))
    sent = says(*[wrong] * 10)
    assert match("Kompressen 10x10", agent.articles, agent).outcome == "ask"
    assert len(sent) == MAX_STEPS


def test_an_answer_that_was_cut_off_goes_to_a_person(agent, says):
    says('{"action": "report_rea')
    assert match("Kompressen 10x10", agent.articles, agent).outcome == "ask"


def test_something_else_is_not_matched(agent, says):
    says({"action": "report_reading", "category": "other"})
    assert match("Druckerpapier A4", agent.articles, agent).outcome == "none"


def test_the_agent_is_not_asked_when_the_rules_are_done(agent, says):
    sent = says()
    assert match("Nitrilhandschuhe M", agent.articles, agent).read_by == "rules"
    assert sent == []
