from langchain_core.vectorstores import InMemoryVectorStore

from ai.ranking import RankedRecipe, rank_recipes
from ai.vector_store import search_recipes
from ai.recipes import Recipe
from ai.loader import get_recipes_by_ids


def recommend(
        vector_store: InMemoryVectorStore,
        recipes: list[Recipe],
        available: list[str],
        top_n: int = 3,
        k: int = 10) -> list[RankedRecipe]:
    available_str = ", ".join(available)
    ids = search_recipes(vector_store, available_str, k)
    candidates = get_recipes_by_ids(recipes, ids)
    ranking = rank_recipes(candidates, available, top_n)
    return ranking
