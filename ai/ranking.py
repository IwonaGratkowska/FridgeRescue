from pydantic import BaseModel

from ai.recipes import Recipe

PANTRY: set[str] = {
    "sól",
    "pieprz",
    "cynamon",
    "olej",
    "oliwa",
    "woda",
    "miód",
    "płatki owsiane",
    "mąka pszenna",
    "cukier",
}
URGENT_BONUS = 0.1

class RankedRecipe(BaseModel):
    recipe: Recipe
    matched: list[str]
    missing: list[str]
    urgent_used: list[str] = []
    score: float


def score_recipe(recipe: Recipe,
                 available: set[str],
                 urgent: set[str] | None = None) -> RankedRecipe:
    if urgent is None:
        urgent = set()
    matched = []
    missing = []
    urgent_used = []
    for ingredient in recipe.ingredients:
        if ingredient.name in PANTRY:
            continue
        if ingredient.name in available:
            matched.append(ingredient.name)
            if ingredient.name in urgent:
                urgent_used.append(ingredient.name)
        else:
            missing.append(ingredient.name)
    needed = len(matched) + len(missing)
    if needed == 0:
        score = 1.0
    else:
        score = len(matched) / needed
    return RankedRecipe(
        recipe=recipe,
        matched=matched,
        missing=missing,
        urgent_used=urgent_used,
        score=score)


def rank_recipes(
        recipes: list[Recipe],
        available: list[str],
        top_n: int = 3,
        urgent: set[str] | None = None) -> list[RankedRecipe]:
    available_clean: set[str] = {ingredient.strip().lower() for ingredient in available}
    ranked_recipes = [
        score_recipe(recipe, available_clean, urgent)
        for recipe in recipes]
    sorted_recipes = sorted(
        ranked_recipes,
        key=lambda ranked: ranked.score + URGENT_BONUS * len(ranked.urgent_used),
        reverse=True)
    return sorted_recipes[:top_n]
