from pathlib import Path
import json

from ai.recipes import Recipe


# recipes_path = Path("data/recipes.json")


def load_recipes(path: Path) -> list[Recipe]:
    recipes = []
    text = path.read_text(encoding="utf-8")
    data = json.loads(text)
    for item in data:
        recipe = Recipe.model_validate(item)
        recipes.append(recipe)
    return recipes

def get_recipes_by_ids(recipes: list[Recipe], ids: list[str]) -> list[Recipe]:
    by_id = {recipe.id: recipe for recipe in recipes}
    result = [by_id[recipe_id] for recipe_id in ids]
    return result
