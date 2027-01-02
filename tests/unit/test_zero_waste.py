from datetime import date, timedelta

import ai.zero_waste as zw
from ai.fridge import FridgeIngredient

TODAY = date(2027, 1, 2)
INGREDIENTS = [
    FridgeIngredient(name="mleko", quantity=None, unit=None, expiry_date=TODAY),
    FridgeIngredient(name="jogurt", quantity=None, unit=None, expiry_date=TODAY + timedelta(days=3)),
    FridgeIngredient(name="ser", quantity=None, unit=None, expiry_date=TODAY + timedelta(days=4)),
    FridgeIngredient(name="szynka", quantity=None, unit=None, expiry_date=TODAY - timedelta(days=1)),
    FridgeIngredient(name="ryż", quantity=None, unit=None, expiry_date=None)
]


def test_days_left():
    assert zw.days_left(date(2027, 1, 3), TODAY) == 1
    assert zw.days_left(date(2027, 1, 2), TODAY) == 0
    assert zw.days_left(date(2027, 1, 1), TODAY) == -1


def test_expiring_soon():
    assert zw.expiring_soon(INGREDIENTS, TODAY) == {"jogurt", "mleko"}


def test_expired():
    assert zw.expired(INGREDIENTS, TODAY) == {"szynka"}


def test_usable():
    assert zw.usable(INGREDIENTS, TODAY) == ["mleko", "jogurt", "ser", "ryż"]