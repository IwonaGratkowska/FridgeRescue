from langchain_core.tools import BaseTool, tool
from langchain_core.vectorstores import InMemoryVectorStore

from ai.ranking import RankedRecipe
from ai.recipes import Recipe
from backend.recommend import recommend


def format_recipe(ranked_recipe: RankedRecipe) -> str:
    ingredients = ', '.join(ingredient.name for ingredient in ranked_recipe.recipe.ingredients)
    label = ', '.join(ranked_recipe.missing) if ranked_recipe.missing else "nic"
    return f"{ranked_recipe.recipe.name} | składniki: {ingredients} | brakuje: {label}"


def make_recommend_tool(
        vector_store: InMemoryVectorStore,
        recipes: list[Recipe]) -> BaseTool:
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
        lines = [format_recipe(r) for r in ranking]
        return '\n'.join(lines)
    return recommend_recipes