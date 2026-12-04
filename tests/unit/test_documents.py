from pathlib import Path

import ai.documents as docs
import ai.loader as loader

def test_recipe_to_text():
    path = Path("data/recipes.json")
    recipes = loader.load_recipes(path)
    text = docs.recipe_to_text(recipes[0])
    assert "Owsianka z bananem" in text
    assert "płatki owsiane" in text


def test_recipes_to_document():
    path = Path("data/recipes.json")
    recipes = loader.load_recipes(path)
    doc = docs.recipes_to_documents(recipes)
    assert len(recipes) == len(doc)
    assert doc[0].metadata['id'] == "owsianka-z-bananem"