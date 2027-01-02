from ai.ranking import rank_recipes, score_recipe
from ai.recipes import Recipe, RecipeIngredient, RecipeSource


def make_recipe(recipe_id: str, ingredient_names: list[str]) -> Recipe:
    ingredients = [
        RecipeIngredient(name=name, quantity=None, unit=None)
        for name in ingredient_names]
    return Recipe(
        id=recipe_id,
        name="test",
        ingredients=ingredients,
        servings=10,
        time_minutes=60,
        steps=["test"],
        source=RecipeSource(type="własny")
    )


def test_pantry_not_in_missing():
    recipe = make_recipe("omlet", ["jajko", "sól"])
    recipe_score = score_recipe(recipe, set())
    assert recipe_score.missing == ["jajko"]


def test_rank_recipes_order():
    recipe_full = make_recipe(
        "full", ["jajko", "mleko"]
    )
    recipe_half = make_recipe(
        "half", ["jajko", "boczek"]
    )
    recipe_none = make_recipe(
        "none", ["ryż", "kurczak"]
    )
    ranking = rank_recipes(
        [recipe_none, recipe_full, recipe_half],
        available=["jajko", "mleko"])
    assert [ranked.recipe.id for ranked in ranking] == ["full", "half", "none"]


def test_rank_recipes_cleans_input():
    recipe = make_recipe("test", ["jajko"])
    ranking = rank_recipes([recipe], available=[" Jajko "])
    assert ranking[0].matched == ["jajko"]


def test_urgent_bonus_changes_order():
    recipe_egg = make_recipe("z_jajkiem", ["jajko", "boczek"])
    recipe_milk = make_recipe("z_mlekiem", ["mleko", "boczek"])
    ranking = rank_recipes([recipe_egg, recipe_milk], available=["jajko", "mleko"], urgent={"mleko"})
    assert [ranked.recipe.id for ranked in ranking] == ["z_mlekiem", "z_jajkiem"]


def test_bonus_not_in_score():
    recipe = make_recipe("z_mlekiem", ["boczek", "mleko"])
    result = score_recipe(recipe, {"mleko"}, {"mleko"})
    assert result.urgent_used == ["mleko"]
    assert result.score == 0.5