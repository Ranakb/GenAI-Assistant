import sys
import os

sys.path.append(os.path.abspath("backend"))
from app.core.embeddings import EmbeddingModel
from app.core.vectorstore import FaissVectorStore

texts = [
    "Retrieval Augmented Generation improves factual accuracy.",
    "Large Language Models can hallucinate.",
    "FAISS is a vector similarity search library."
]

metadata = [
    {"source": "doc1"},
    {"source": "doc2"},
    {"source": "doc3"}
]

embedder = EmbeddingModel()
embeddings = embedder.embed_texts(texts)

store = FaissVectorStore(embedding_dim=len(embeddings[0]))
store.add(embeddings, texts, metadata)

query = "How do we reduce hallucinations in LLMs?"
query_embedding = embedder.embed_query(query)

results = store.search(query_embedding)

for r in results:
    print(r)
