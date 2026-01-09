import os
from pathlib import Path
from app.core.embeddings import EmbeddingModel
from app.core.vectorstore import FaissVectorStore

# 🔒 Data directory for persistence
DATA_DIR = Path(__file__).parent.parent.parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

INDEX_PATH = DATA_DIR / "faiss_index.bin"
METADATA_PATH = DATA_DIR / "metadata.json"

# 🔒 Singleton objects (shared across app)
_embedder = EmbeddingModel()
_vector_store = FaissVectorStore(embedding_dim=384)

# 📂 Auto-load persisted index on startup
def _load_persisted_index():
    """Load persisted FAISS index if it exists."""
    global _vector_store
    if INDEX_PATH.exists() and METADATA_PATH.exists():
        success = _vector_store.load(str(INDEX_PATH), str(METADATA_PATH))
        if success:
            stats = _vector_store.get_stats()
            print(f"✅ Loaded persisted knowledge base: {stats['total_vectors']} vectors")
        else:
            print("⚠️ Failed to load persisted knowledge base, starting fresh")
    else:
        print("📝 No persisted knowledge base found, starting fresh")

# Load on module import
_load_persisted_index()


def add_documents(texts: list[str], metadata: list[dict]):
    """
    Add documents to knowledge base and persist.
    
    Args:
        texts: List of document texts
        metadata: List of metadata dicts (with 'source' key)
    """
    global _vector_store, _embedder
    
    embeddings = _embedder.embed_texts(texts)
    _vector_store.add(embeddings, texts, metadata)
    
    # 💾 Persist after adding
    _save_index()
    
    stats = _vector_store.get_stats()
    print(f"✅ Added documents. Total vectors: {stats['total_vectors']}")


def search_documents(query: str, top_k: int = 3):
    """
    Search knowledge base.
    
    Args:
        query: Search query string
        top_k: Number of results to return
        
    Returns:
        List of retrieved documents with metadata and distance
    """
    query_embedding = _embedder.embed_query(query)
    return _vector_store.search(query_embedding, top_k=top_k)


def _save_index():
    """Persist knowledge base to disk."""
    global _vector_store
    success = _vector_store.save(str(INDEX_PATH), str(METADATA_PATH))
    if success:
        print(f"💾 Knowledge base persisted to {DATA_DIR}")
    else:
        print(f"⚠️ Failed to persist knowledge base")


def get_stats():
    """Get knowledge base statistics."""
    return _vector_store.get_stats()


def clear_knowledge_base():
    """Clear all knowledge and remove persisted files."""
    global _vector_store
    _vector_store.clear()
    
    # Remove persisted files
    if INDEX_PATH.exists():
        INDEX_PATH.unlink()
    if METADATA_PATH.exists():
        METADATA_PATH.unlink()
    
    print("🗑️ Knowledge base cleared and files removed")
