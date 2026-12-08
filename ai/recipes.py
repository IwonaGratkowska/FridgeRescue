from typing import Optional, Literal

from pydantic import BaseModel, Field

Unit = Literal["g", "kg", "ml", "l", "szt", "szklanka", "łyżeczka", "szczypta", "opakowanie", "łyżka"]
Tag = Literal["śniadanie", "obiad", "kolacja", "słodkie", "wegetariańskie", "szybkie"]
Source = Literal["własny", "strona", "książka"]


class RecipeIngredient(BaseModel):
    name: str
    quantity: Optional[float]
    unit: Optional[Unit]


class RecipeSource(BaseModel):
    type: Source
    url: Optional[str] = None


class Recipe(BaseModel):
    id: str
    name: str
    servings: int
    time_minutes: int
    ingredients: list[RecipeIngredient] = Field(min_length=1)
    steps: list[str] = Field(min_length=1)
    tags: list[Tag] = []
    source: RecipeSource
