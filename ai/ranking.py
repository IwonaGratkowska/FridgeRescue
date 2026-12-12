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


class RankedRecipe(BaseModel):
    recipe: Recipe
    matched: list[str]
    missing: list[str]
    score: float


def score_recipe(recipe: Recipe, available: set[str]) -> RankedRecipe:
    matched = []
    missing = []
    for ingredient in recipe.ingredients:
        if ingredient.name in PANTRY:
            continue
        if ingredient.name in available:
            matched.append(ingredient.name)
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
        score=score)


def rank_recipes(
        recipes: list[Recipe],
        available: list[str],
        top_n: int = 3) -> list[RankedRecipe]:
    available_clean: set[str] = {ingredient.strip().lower() for ingredient in available}
    ranked_recipes = [
        score_recipe(recipe, available_clean)
        for recipe in recipes]
    sorted_recipes = sorted(
        ranked_recipes,
        key=lambda ranked: ranked.score,
        reverse=True)
    return sorted_recipes[:top_n]
