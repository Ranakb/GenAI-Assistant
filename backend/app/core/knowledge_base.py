from app.core.embeddings import EmbeddingModel
from app.core.vectorstore import FaissVectorStore

# 🔒 Singleton objects (shared across app)
_embedder = EmbeddingModel()
_vector_store = FaissVectorStore(embedding_dim=384)


def add_documents(texts: list[str], metadata: list[dict]):
    embeddings = _embedder.embed_texts(texts)
    _vector_store.add(embeddings, texts, metadata)


def search_documents(query: str, top_k: int = 3):
    query_embedding = _embedder.embed_query(query)
    return _vector_store.search(query_embedding, top_k=top_k)
