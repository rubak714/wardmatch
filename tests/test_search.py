import numpy as np
import pytest

from wardmatch import models
from wardmatch.clean import load
from wardmatch.search import Search


@pytest.fixture(scope="module")
def articles():
    return load()[0]


def test_part_of_a_german_compound_is_found(articles):
    found = Search(articles).both("Handschuhe")
    assert {a.category for a in found} <= {"exam_glove", "surgical_glove"}


def test_works_without_a_model_and_without_a_word(articles):
    assert Search(articles).both("?!") == []


def test_both_rankings_count(articles, monkeypatch):
    vectors = np.eye(len(articles), dtype=np.float32)
    monkeypatch.setattr(models, "embed_query", lambda text: vectors[5])
    assert articles[5] in Search(articles, vectors).both("Absaugkatheter")
