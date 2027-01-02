from datetime import date

from pydantic import BaseModel

from ai.recipes import Unit


class FridgeIngredient(BaseModel):
    name: str
    quantity: float | None
    unit: Unit | None
    expiry_date: date | None


class FridgeRequest(BaseModel):
    ingredients: list[FridgeIngredient]
    zero_waste: bool = False