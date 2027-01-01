import time

import pytest
from fastapi.testclient import TestClient

from wardmatch.api import create_app, safe_cell
from wardmatch.desk import Desk
from wardmatch.store import Store


@pytest.fixture(scope="module")
def desk():
    return Desk(with_models=False)


@pytest.fixture
def client(desk):
    with TestClient(create_app(desk, Store(":memory:"))) as client:
        yield client


def finished(client):
    for _ in range(200):
        lines = client.get("/api/lines").json()
        if all(line["state"] != "waiting" for line in lines):
            return lines
        time.sleep(0.02)
    raise AssertionError("the worker did not finish")


def test_from_the_line_to_the_order(client):
    client.post("/api/lines", json={"text": "Viggo rosa 120 St\n\nKompressen 10x10\n"})
    first, second = finished(client)
    assert (first["state"], second["state"]) == ("matched", "open")

    offer = first["result"]["offers"][0]
    assert offer["packs"] == 3
    decision = {"article": offer["id"], "packs": offer["packs"]}
    assert client.post(f"/api/lines/{first['id']}/decision", json=decision).status_code == 204

    order = client.get("/api/order.csv").text.splitlines()
    assert len(order) == 2
    assert offer["sku"] in order[1]


def test_a_surprisingly_big_order_waits_for_a_person(client):
    client.post("/api/lines", json={"text": "9999 Pack Viggo rosa\n9 Pack Viggo rosa"})
    big, normal = finished(client)
    assert (big["state"], big["result"]["unusual"]) == ("open", True)
    assert (normal["state"], normal["result"]["unusual"]) == ("matched", False)


def test_nothing_is_ordered_without_a_person(client):
    client.post("/api/lines", json={"text": "Viggo rosa 100 St"})
    finished(client)
    assert len(client.get("/api/order.csv").text.splitlines()) == 1


def test_an_unknown_article_cannot_be_approved(client):
    client.post("/api/lines", json={"text": "Viggo rosa"})
    line = finished(client)[0]
    decision = {"article": "Dachs 1", "packs": 1}
    assert client.post(f"/api/lines/{line['id']}/decision", json=decision).status_code == 422


def test_one_broken_line_does_not_stop_the_next(client, desk, monkeypatch):
    solve = desk.solve

    def sometimes(text):
        if "boom" in text:
            raise RuntimeError
        return solve(text)

    monkeypatch.setattr(desk, "solve", sometimes)
    client.post("/api/lines", json={"text": "boom\nViggo rosa"})
    assert [line["state"] for line in finished(client)] == ["open", "matched"]


def test_empty_and_huge_input(client):
    assert client.post("/api/lines", json={"text": " \n "}).status_code == 422
    assert client.post("/api/lines", json={"text": "x\n" * 501}).status_code == 422


def test_a_line_cannot_become_a_formula():
    assert safe_cell("=HYPERLINK(1)") == "'=HYPERLINK(1)"
    assert safe_cell("Viggo") == "Viggo"


def test_a_suggestion_shows_what_does_not_fit(desk):
    result = desk.solve("Blasenkatheter Silikon CH 24")
    assert result["outcome"] == "none"
    assert any(not c["ok"] for c in result["closest"][0]["checks"])


def test_a_difference_that_the_line_does_not_mention_is_shown(desk):
    assert desk.solve("Viggo grün mit Port")["unsaid"] == ["safety version"]
    assert desk.solve("Absaugkatheter CH 14")["unsaid"] == []


def test_a_person_has_to_check_what_the_agent_has_read(client, desk, monkeypatch):
    solve = desk.solve
    monkeypatch.setattr(desk, "solve", lambda text: solve(text) | {"read_by": "agent"})
    client.post("/api/lines", json={"text": "Viggo rosa"})
    line = finished(client)[0]
    assert (line["state"], line["result"]["outcome"]) == ("open", "match")
