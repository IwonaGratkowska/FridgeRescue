from langchain_core.vectorstores import InMemoryVectorStore
from langchain_core.tools import tool

from ai.recipes import Recipe
from backend.recommend import recommend


def make_recommend_tool(
        vector_store: InMemoryVectorStore,
        recipes: list[Recipe]):
    @tool(parse_docstring=True)
    def recommend_recipes(available: list[str]) -> str:
        """Gets ingredients that are available from user,
         and return matched recipes.

        Args:
            available: list of available ingredients
        """
        ranking = recommend(
            vector_store=vector_store,
            recipes=recipes,
            available=available)
        lines = [
            (f"id: {r.recipe.id}, "
             f"nazwa: {r.recipe.name}, "
             f"brakuje: {', '.join(r.missing)}")
            for r in ranking]
        return '\n'.join(lines)
    return recommend_recipes