import faiss
import numpy as np

class FaissVectorStore:
    def __init__(self, embedding_dim: int):
        import faiss
        self.index = faiss.IndexFlatL2(embedding_dim)
        self.texts = []
        self.metadata = []

    def add(self, embeddings, texts, metadata):
        self.index.add(embeddings)
        self.texts.extend(texts)
        self.metadata.extend(metadata)

    def search(self, query_embedding, top_k=4):
        if self.index.ntotal == 0:
            return []

        distances, indices = self.index.search(
            query_embedding.reshape(1, -1),
            min(top_k, self.index.ntotal)
        )

        results = []
        for idx in indices[0]:
            if idx < 0:
                continue
            if idx >= len(self.texts):
                continue  # 🔒 SAFETY CHECK

            results.append({
                "text": self.texts[idx],
                "metadata": self.metadata[idx]
            })

        return results

