from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_core.documents import Document

load_dotenv()


def build_vector_store(documents: list[Document]) -> InMemoryVectorStore:
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    # wzorzec: TEG 03a, "Store chunks in a vector store".
    vector_store = InMemoryVectorStore(embeddings)
    vector_store.add_documents(documents)
    return vector_store


def search_recipes(vector_store: InMemoryVectorStore, query: str, k: int = 3) -> list[str]:
    results = vector_store.similarity_search(query, k=k)
    ids = [document.metadata["id"] for document in results]
    return ids
