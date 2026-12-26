import pytest

from wardmatch.attributes import read
from wardmatch.clean import load
from wardmatch.match import compare, match, packs_needed


@pytest.fixture(scope="module")
def articles():
    return load()[0]


def test_a_match_has_every_wanted_detail(articles):
    result = match("Viggo grün mit Port", articles)
    assert result.outcome == "match"
    for offer in result.offers:
        assert offer.article.details["gauge"] == "18"
        assert offer.article.details["port"] == "yes"


def test_the_cheapest_piece_comes_first_not_the_cheapest_pack(articles):
    prices = [o.article.piece_price for o in match("Nitrilhandschuhe M", articles).offers]
    assert prices == sorted(prices)


def test_a_missing_detail_is_a_question(articles):
    result = match("Kompressen 10x10", articles)
    assert result.outcome == "ask"
    assert "sterile" in result.message
    assert not result.offers


def test_two_answers_are_a_question(articles):
    assert match("Viggo rosa oder grün", articles).outcome == "ask"


def test_something_nobody_sells_is_not_replaced_by_the_nearest_thing(articles):
    assert match("Blasenkatheter Silikon CH 24", articles).outcome == "none"


def test_an_article_that_hides_a_detail_does_not_fit(articles):
    article = next(a for a in articles if a.category == "surgical_glove" and "size" in a.missing)
    checks = compare(read("OP-Handschuhe Latex 7"), article)
    assert [c.ok for c in checks if c.name == "size"] == [False]


def test_pieces_become_full_packs():
    assert packs_needed(("pieces", 101), 50) == 3
    assert packs_needed(("packs", 4), 50) == 4
    assert packs_needed(None, 50) is None
