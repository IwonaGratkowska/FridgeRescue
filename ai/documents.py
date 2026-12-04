from langchain_core.documents import Document
import ai.recipes as recipes


def recipe_to_text(recipe: recipes.Recipe) -> str:
    ingredient_names = [ingredient.name for ingredient in recipe.ingredients]
    text = ", ".join(ingredient_names)
    return f"{recipe.name}: {text}"


def recipe_to_document(recipe: recipes.Recipe) -> Document:
    doc = Document(page_content=recipe_to_text(recipe), metadata={"id": recipe.id})
    return doc


def recipes_to_documents(recipes: list[recipes.Recipe]) -> list[Document]:
    return [recipe_to_document(recipe) for recipe in recipes]