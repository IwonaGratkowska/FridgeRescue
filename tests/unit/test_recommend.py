from langchain_core.vectorstores import InMemoryVectorStore
from langchain_core.embeddings  import DeterministicFakeEmbedding

from ai.documents import recipes_to_documents
from backend.recommend import recommend
from tests.unit.test_ranking import make_recipe


def test_recommend_returns_best_recipes():
    recipe_full = make_recipe("full", ["jajko", "mleko"])
    recipe_none = make_recipe("none", ["ryż", "kurczak"])
    recipes = [recipe_full, recipe_none]
    embeddings = DeterministicFakeEmbedding(size=16)
    vector_store = InMemoryVectorStore(embeddings)
    documents = recipes_to_documents(recipes)
    vector_store.add_documents(documents)
    result = recommend(vector_store=vector_store, recipes=recipes, available=["jajko", "mleko"], top_n=3, k=10)
    assert [ranked.recipe.id for ranked in result] == ["full", "none"]