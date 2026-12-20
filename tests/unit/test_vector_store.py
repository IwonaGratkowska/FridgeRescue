from langchain_core.vectorstores import InMemoryVectorStore
from langchain_core.documents import Document
from langchain_core.embeddings  import DeterministicFakeEmbedding

import ai.vector_store as vector_store


def test_search_recipes():
    soup_doc = Document(page_content="zupa", metadata={"id": "zupa"})
    omlet_doc = Document(page_content="omlet", metadata={"id": "omlet"})

    embeddings = DeterministicFakeEmbedding(size=16)
    vector = InMemoryVectorStore(embeddings)
    vector.add_documents([soup_doc, omlet_doc])

    ids = vector_store.search_recipes(vector, "omlet", k=1)
    assert ids == ["omlet"]