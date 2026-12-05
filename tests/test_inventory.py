import pytest

from app.inventory import add_stock, low_stock, remove_stock


@pytest.mark.core
def test_add_new_item():
    assert add_stock({}, "pen", 5) == {"pen": 5}


@pytest.mark.core
def test_remove_stock():
    assert remove_stock({"pen": 5}, "pen", 2) == {"pen": 3}


@pytest.mark.core
def test_remove_more_than_held_raises():
    stock = {"pen": 5}
    with pytest.raises(ValueError):
        remove_stock(stock, "pen", 6)
    assert stock == {"pen": 5}


def test_add_existing_item():
    assert add_stock({"pen": 5}, "pen", 5) == {"pen": 10}


def test_remove_unknown_item_raises():
    with pytest.raises(ValueError):
        remove_stock({}, "book", 1)


def test_low_stock():
    stock = {"pen": 2, "book": 10, "clip": 1, "bag": 5}
    assert low_stock(stock, 5) == ["clip", "pen"]


def test_negative_quantity_raises():
    with pytest.raises(ValueError):
        add_stock({}, "pen", -1)