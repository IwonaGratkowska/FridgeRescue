from typing import Optional, Literal

from pydantic import BaseModel

Unit = Literal["g", "kg", "ml", "l", "szt", "szklanka", "łyżeczka", "szczypta", "opakowanie", "łyżka"]
Tag = Literal["śniadanie", "obiad", "kolacja", "słodkie", "wegetariańskie", "szybkie"]

class RecipeIngredient(BaseModel):
    name: str
    unit: Optional[Unit] = None
    quantity: Optional[float] = None