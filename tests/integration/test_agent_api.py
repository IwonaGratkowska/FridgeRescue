import os
from pathlib import Path

import pytest
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

import ai.tools
from ai.agent import bind_recommend_tool, recommend_with_agent
from ai.documents import recipes_to_documents
from ai.loader import load_recipes
from ai.vector_store import build_vector_store

load_dotenv()


@pytest.mark.skipif(not os.getenv("OPENAI_API_KEY"), reason="brak klucza")
def test_agent_with_real_model():
    path = Path("data/recipes.json")
    recipes = load_recipes(path)
    documents = recipes_to_documents(recipes)
    vector_store = build_vector_store(documents)
    tool = ai.tools.make_recommend_tool(vector_store, recipes)
    model = ChatOpenAI(model="gpt-4o-mini", temperature=0, timeout=90)
    model_with_tools = bind_recommend_tool(model, tool)
    result = recommend_with_agent(model=model_with_tools, tool=tool, ingredients=["jajko", "mleko", "mąka pszenna"])
    assert result
    assert sum(recipe.name in result for recipe in recipes) >= 3