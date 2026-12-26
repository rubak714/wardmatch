import csv
from pathlib import Path

import pytest

from wardmatch.clean import euros, load, repair_umlauts, valid_gtin

TRUTH = Path(__file__).parent.parent / "data" / "truth.csv"


@pytest.fixture(scope="module")
def loaded():
    return load()


def test_nothing_the_reader_says_about_an_article_is_wrong(loaded):
    """A detail may be missing in a price list. It must never be read as something else."""
    truth = {f"{t['supplier']} {t['sku']}": t for t in csv.DictReader(open(TRUTH))}
    articles, _ = loaded
    assert len(articles) == len(truth)
    for a in articles:
        t = truth[a.id]
        facts = dict(x.split("=") for x in t["attributes"].split(";"))
        assert (a.category, a.pack) == (t["category"], int(t["pack"])), a.text
        assert a.details.items() <= facts.items(), a.text


def test_only_forgotten_details_are_missing(loaded):
    articles, report = loaded
    assert report["important detail missing in the text"] < 0.02 * len(articles)


def test_every_row_is_accounted_for(loaded):
    _, report = loaded
    assert report["rows"] == report["articles"] + report["duplicates merged"]


def test_prices_in_both_notations():
    assert euros("1.234,50 €") == euros("1234.50") == 1234.5


def test_umlauts():
    assert repair_umlauts("GrÃ¶\u00c3\u009fe") == "Größe"
    assert repair_umlauts("Größe") == "Größe"


def test_gtin_check_digit():
    assert valid_gtin("4006381333931")
    assert not valid_gtin("4006381333932")
    assert not valid_gtin("")
