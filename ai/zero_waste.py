from datetime import date

from ai.fridge import FridgeIngredient

EXPIRY_THRESHOLD_DAYS = 3


def days_left(expiry_date: date, today: date) -> int:
    return (expiry_date - today).days


def expiring_soon(ingredients: list[FridgeIngredient], today: date) -> set[str]:
    urgent: set[str] = set()
    for ingredient in ingredients:
        if ingredient.expiry_date is None:
            continue
        if 0 <= days_left(ingredient.expiry_date, today) <= EXPIRY_THRESHOLD_DAYS:
            urgent.add(ingredient.name)
    return urgent


def expired(ingredients: list[FridgeIngredient], today: date) -> set[str]:
    to_throw: set[str] = set()
    for ingredient in ingredients:
        if ingredient.expiry_date is None:
            continue
        if days_left(ingredient.expiry_date, today) < 0:
            to_throw.add(ingredient.name)
    return to_throw