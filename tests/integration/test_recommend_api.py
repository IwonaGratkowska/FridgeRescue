import os
import pytest
from pathlib import Path
from dotenv import load_dotenv

from ai.loader import load_recipes
from ai.documents import recipes_to_documents
from ai.vector_store import build_vector_store
from backend.recommend import recommend

load_dotenv()


@pytest.mark.skipif(not os.getenv("OPENAI_API_KEY"), reason="brak klucza")
def test_recommend_with_real_embeddings():
    path = Path("data/recipes.json")
    recipes = load_recipes(path)
    documents = recipes_to_documents(recipes)
    vector_store = build_vector_store(documents)
    recommendations = recommend(
        vector_store=vector_store,
        recipes=recipes,
        available=["jajko", "mleko", "mąka pszenna"],
        top_n=3,
        k=5)
    ids = [r.recipe.id for r in recommendations]
    assert "nalesniki-z-twarogiem" in ids
    assert "kurczak-curry-z-ryzem" not in ids