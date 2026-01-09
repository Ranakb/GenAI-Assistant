import faiss
import numpy as np
import json
import os
import threading
from typing import List, Dict, Optional


class FaissVectorStore:
    def __init__(self, embedding_dim: int):
        import faiss
        self.index = faiss.IndexFlatL2(embedding_dim)
        self.texts = []
        self.metadata = []
        self.embedding_dim = embedding_dim
        self.lock = threading.RLock()  # 🔒 Thread-safe operations

    def add(self, embeddings, texts, metadata):
        """Add embeddings with thread safety."""
        with self.lock:
            self.index.add(embeddings)
            self.texts.extend(texts)
            self.metadata.extend(metadata)

    def search(self, query_embedding, top_k=4):
        """Search index with thread safety."""
        with self.lock:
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
                    "metadata": self.metadata[idx],
                    "distance": float(distances[0][indices[0].tolist().index(idx)])
                })

            return results

    def save(self, index_path: str, metadata_path: str) -> bool:
        """
        Save FAISS index and metadata to disk.
        
        Args:
            index_path: Path to save FAISS index file
            metadata_path: Path to save metadata JSON file
            
        Returns:
            True if save successful, False otherwise
        """
        with self.lock:
            try:
                # Create directory if needed
                os.makedirs(os.path.dirname(index_path), exist_ok=True)
                os.makedirs(os.path.dirname(metadata_path), exist_ok=True)
                
                # Save FAISS index
                faiss.write_index(self.index, index_path)
                
                # Save metadata and texts as JSON
                data = {
                    "texts": self.texts,
                    "metadata": self.metadata,
                    "embedding_dim": self.embedding_dim,
                    "ntotal": self.index.ntotal
                }
                
                with open(metadata_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                
                return True
            except Exception as e:
                print(f"Error saving vector store: {e}")
                return False

    def load(self, index_path: str, metadata_path: str) -> bool:
        """
        Load FAISS index and metadata from disk.
        
        Args:
            index_path: Path to FAISS index file
            metadata_path: Path to metadata JSON file
            
        Returns:
            True if load successful, False otherwise
        """
        with self.lock:
            try:
                # Check if files exist
                if not os.path.exists(index_path) or not os.path.exists(metadata_path):
                    return False
                
                # Load FAISS index
                self.index = faiss.read_index(index_path)
                
                # Load metadata and texts
                with open(metadata_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                self.texts = data.get("texts", [])
                self.metadata = data.get("metadata", [])
                self.embedding_dim = data.get("embedding_dim", self.embedding_dim)
                
                # Validate consistency
                if self.index.ntotal != len(self.texts):
                    print(f"Warning: Index size ({self.index.ntotal}) != texts size ({len(self.texts)})")
                    return False
                
                return True
            except Exception as e:
                print(f"Error loading vector store: {e}")
                return False

    def clear(self):
        """Clear all data from vector store."""
        with self.lock:
            self.index = faiss.IndexFlatL2(self.embedding_dim)
            self.texts = []
            self.metadata = []

    def get_stats(self) -> Dict:
        """Get statistics about the vector store."""
        with self.lock:
            return {
                "total_vectors": self.index.ntotal,
                "embedding_dim": self.embedding_dim,
                "texts_count": len(self.texts),
                "metadata_count": len(self.metadata)
            }

