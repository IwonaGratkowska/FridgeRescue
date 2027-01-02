from datetime import date

import pytest
from pydantic import ValidationError

from ai.fridge import FridgeIngredient, FridgeRequest


def test_request_parses_contract():
    data = {
        "ingredients":
        [
            {"name": "mleko", "quantity": 1, "unit": "l", "expiry_date": "2026-12-02"},
            {"name": "jajko", "quantity": 6, "unit": "szt", "expiry_date": None}
        ],
        "zero_waste": False
    }
    request = FridgeRequest.model_validate(data)
    assert request.ingredients[0].expiry_date == date(2026, 12, 2)
    assert request.ingredients[1].expiry_date is None


def test_invalid_date_raises():
    with pytest.raises(ValidationError):
        FridgeIngredient(name="test", quantity=1, unit=None, expiry_date="jutro")
