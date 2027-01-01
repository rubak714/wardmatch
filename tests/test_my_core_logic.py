"""The small function that notices a digit too much. Written by Claude, explained line by line."""

from wardmatch.match import is_unusual


def test_a_normal_and_a_huge_number_of_packs():
    assert not is_unusual(9)
    assert is_unusual(9999)


def test_a_line_without_a_quantity_is_not_unusual():
    assert not is_unusual(None)


def test_exactly_the_limit_is_still_normal():
    assert not is_unusual(20)
    assert is_unusual(21)


def test_a_product_can_get_its_own_limit():
    assert is_unusual(6, limit=5)
    assert not is_unusual(100, limit=200)
