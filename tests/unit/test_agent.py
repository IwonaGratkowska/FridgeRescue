import pytest
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage
from langchain_core.vectorstores import InMemoryVectorStore

import ai.tools
from ai.agent import MAX_ITERATIONS, build_user_message, recommend_with_agent
from ai.documents import recipes_to_documents
from tests.unit.test_ranking import make_recipe


def test_agent_returns_final_answer():
    recipe_full = make_recipe("full", ["jajko", "mleko"])
    recipe_none = make_recipe("none", ["ryż", "kurczak"])
    recipes = [recipe_full, recipe_none]
    embeddings = DeterministicFakeEmbedding(size=16)
    vector_store = InMemoryVectorStore(embeddings)
    documents = recipes_to_documents(recipes)
    vector_store.add_documents(documents)
    tool = ai.tools.make_recommend_tool(vector_store=vector_store, recipes=recipes)
    model = GenericFakeChatModel(
        messages=iter(
            [
                AIMessage(content="", tool_calls=[{"name": tool.name, "args": {"available": ["jajko", "mleko"]}, "id": "id1"}]),
                AIMessage(content="Polecam: full"),
            ]))
    result = recommend_with_agent(model=model, tool=tool, ingredients=["jajko", "mleko"])
    assert result == "Polecam: full"

def test_limit():
    recipe_full = make_recipe("full", ["jajko", "mleko"])
    recipe_none = make_recipe("none", ["ryż", "kurczak"])
    recipes = [recipe_full, recipe_none]
    embeddings = DeterministicFakeEmbedding(size=16)
    vector_store = InMemoryVectorStore(embeddings)
    documents = recipes_to_documents(recipes)
    vector_store.add_documents(documents)
    tool = ai.tools.make_recommend_tool(vector_store=vector_store, recipes=recipes)
    ask_tool = AIMessage(content="", tool_calls=[{"name": tool.name, "args": {"available": ["jajko", "mleko"]}, "id": "id1"}])
    model = GenericFakeChatModel(messages=iter([ask_tool]*MAX_ITERATIONS))
    with pytest.raises(RuntimeError):
        recommend_with_agent(model=model, tool=tool, ingredients=["jajko", "mleko"])


def test_build_user_message():
    assert (build_user_message(["jajko", "mleko"]) ==
            "Mam w lodówce: jajko, mleko")
    result = build_user_message(["jajko", "mleko"],
                                urgent={"mleko", "jajko"},
                                expired={"szynka"})
    assert result == ("Mam w lodówce: jajko, mleko. "
                      "Kończy się termin: jajko, mleko. "
                      "Po terminie: szynka")