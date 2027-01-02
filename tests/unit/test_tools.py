from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.vectorstores import InMemoryVectorStore

import ai.tools
from ai.documents import recipes_to_documents
from ai.ranking import RankedRecipe
from tests.unit.test_ranking import make_recipe


def test_format_recipe_empty_missing():
    recipe = make_recipe("test", ["jajko", "mleko"])
    ranked = RankedRecipe(recipe=recipe, matched=["jajko", "mleko"], missing=[], score=1.0)
    result = ai.tools.format_recipe(ranked)
    assert result == "test | składniki: jajko, mleko | brakuje: nic"


def test_format_recipe_missing():
    recipe = make_recipe("test", ["jajko", "mleko"])
    ranked = RankedRecipe(recipe=recipe, matched=["jajko"], missing=["mleko"], score=0.5)
    result = ai.tools.format_recipe(ranked)
    assert result == "test | składniki: jajko, mleko | brakuje: mleko"


def test_recommend_tool_returns_lines():
    recipe_full = make_recipe("full", ["jajko", "mleko"])
    recipe_none = make_recipe("none", ["ryż", "kurczak"])
    recipes = [recipe_full, recipe_none]
    embeddings = DeterministicFakeEmbedding(size=16)
    vector_store = InMemoryVectorStore(embeddings)
    documents = recipes_to_documents(recipes)
    vector_store.add_documents(documents)
    tool = ai.tools.make_recommend_tool(vector_store=vector_store, recipes=recipes)
    result = tool.invoke({"available": ["jajko", "mleko"]})
    lines = result.split("\n")
    assert len(lines) == 2
    assert "brakuje: nic" in lines[0]


def test_format_recipe_urgent():
    recipe = make_recipe("test", ["jajko", "mleko"])
    ranked = RankedRecipe(recipe=recipe, matched=["jajko"], missing=["mleko"], score=0.5, urgent_used=["jajko"])
    result = ai.tools.format_recipe(ranked)
    assert result == "test | składniki: jajko, mleko | brakuje: mleko | kończy się termin: jajko"