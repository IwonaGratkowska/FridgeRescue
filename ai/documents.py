import ai.recipes as recipes


def recipe_to_text(recipe: recipes.Recipe) -> str:
    ingredient_names = [ingredient.name for ingredient in recipe.ingredients]
    text = ", ".join(ingredient_names)
    return f"{recipe.name}: {text}"