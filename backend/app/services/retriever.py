import sys
import os

sys.path.append(os.path.abspath("backend"))
from app.core.embeddings import EmbeddingModel
from app.core.vectorstore import FaissVectorStore

class Retriever:
    def __init__(self, vector_store: FaissVectorStore, embedder: EmbeddingModel):
        self.vector_store = vector_store
        self.embedder = embedder

    def retrieve(self, query: str, k: int = 3):
        query_embedding = self.embedder.embed_query(query)
        return self.vector_store.search(query_embedding, k)
