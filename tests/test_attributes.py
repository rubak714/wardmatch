import csv
from pathlib import Path

import pytest

from wardmatch.attributes import fold, read

DEV = Path(__file__).parent.parent / "eval" / "dev.csv"


@pytest.mark.parametrize(
    "line", csv.DictReader(open(DEV, encoding="utf-8"), delimiter="|"), ids=lambda r: r["text"]
)
def test_the_rules_read_every_line_they_were_built_with(line):
    reading = read(line["text"])
    assert (reading.category or "") == line["category"]
    assert reading.values == dict(a.split("=") for a in line["attributes"].split(";") if a)
    quantity = "{}={}".format(*reading.quantity) if reading.quantity else ""
    assert quantity == line["quantity"]


def test_green_is_18g_in_a_vein_and_21g_on_a_needle():
    assert read("Viggo grün").values["gauge"] == "18"
    assert read("Kanüle grün").values["gauge"] == "21"


def test_a_diameter_depends_on_the_product_too():
    assert read("VVK 0,9 mm").values["gauge"] == "22"
    assert read("Kanüle 0,9 x 40").values["gauge"] == "20"


def test_two_different_values_are_unclear_and_not_guessed():
    reading = read("Viggo rosa 18G")
    assert "gauge" not in reading.details
    assert sorted(reading.unclear["gauge"]) == ["18", "20"]


def test_agreeing_details_are_fine():
    assert read("Viggo rosa 20G").values["gauge"] == "20"


def test_unsterile_is_never_read_as_sterile():
    for text in ("Kompressen unsteril", "Kompressen nicht steril", "gauze non-sterile"):
        assert read(text).values["sterile"] == "no"


def test_latex_free_is_never_read_as_latex():
    assert read("OP-Handschuhe latexfrei 7").values["material"] == "polyisoprene"
    assert read("DK latexfrei CH 14").values["material"] == "silicone"


def test_the_number_of_packs_is_not_a_size():
    reading = read("OP-Handschuhe Latex 7 Pack")
    assert reading.quantity == ("packs", 7)
    assert reading.missing == ["size"]


def test_every_quote_is_part_of_the_line():
    text = "Größe M, Nitrilhandschuhe für Straße"
    assert len(fold(text)) == len(text)
    assert [d.quote for d in read(text).details.values()] == ["Nitril", "M"]


def test_inches_are_not_centimetres():
    for text in ("Mullkompresse 2x2 inch steril", "gauze 12x12 inch sterile"):
        assert "size_cm" not in read(text).details


def test_what_the_rules_understood_is_no_longer_available():
    assert read("Nitirl Handschuhe M 5 Pack").rest.split() == ["Nitirl", "uhe"]


def test_a_word_without_influence_is_reported():
    """The exam found "slip tip" silently ignored, and a Luer lock syringe was offered."""
    text = "10 ml syringe bitte hellblau"
    assert read(text).unused_words(text) == ["hellblau"]


def test_real_texts_from_the_fda():
    assert read("GLOVE,SURG,SIGNATURE LTX,ESS,LTX,PF,6").category == "surgical_glove"
    assert read("911 POWDER FREE NITRILE NON STERILE GLOVES - PURPLE").category == "exam_glove"
    assert read("Safety hypodermic needle without syringe").category == "needle"
    assert read("1 mL Syringe with Hypodermic Safety Needle").category == "syringe"


def test_slip_tip():
    assert read("10 cc syringe slip tip").values["tip"] == "luer_slip"
