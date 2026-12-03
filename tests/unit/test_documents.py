from pathlib import Path

import ai.documents as docs
import ai.loader as loader

def test_recipe_to_text():
    path = Path("data/recipes.json")
    recipes = loader.load_recipes(path)
    text = docs.recipe_to_text(recipes[0])
    assert "Owsianka z bananem" in text
    assert "płatki owsiane" in text