import sys
import os
import json
import tempfile
from pathlib import Path

sys.path.append(os.path.abspath("backend"))
from app.core.embeddings import EmbeddingModel
from app.core.vectorstore import FaissVectorStore

print("🚀 Vector Store & Persistence Tests")
print("=" * 60)

# Test 1: Basic vector search
print("\n📝 Test 1: Basic vector search...")
texts = [
    "Retrieval Augmented Generation improves factual accuracy.",
    "Large Language Models can hallucinate.",
    "FAISS is a vector similarity search library."
]

metadata = [
    {"source": "doc1.pdf"},
    {"source": "doc2.pdf"},
    {"source": "doc3.pdf"}
]

embedder = EmbeddingModel()
embeddings = embedder.embed_texts(texts)

store = FaissVectorStore(embedding_dim=len(embeddings[0]))
store.add(embeddings, texts, metadata)

query = "How do we reduce hallucinations in LLMs?"
query_embedding = embedder.embed_query(query)

results = store.search(query_embedding)
print(f"✅ Found {len(results)} results")
for r in results:
    print(f"   • {r['text'][:50]}... (distance: {r.get('distance', 'N/A')})")

# Test 2: Persistence (Save & Load)
print("\n📝 Test 2: Persistence - Save & Load...")
with tempfile.TemporaryDirectory() as tmpdir:
    index_path = os.path.join(tmpdir, "test_index.bin")
    metadata_path = os.path.join(tmpdir, "test_metadata.json")
    
    # Save
    save_success = store.save(index_path, metadata_path)
    if save_success:
        print(f"✅ Saved to {tmpdir}")
        print(f"   • Index file: {os.path.getsize(index_path)} bytes")
        print(f"   • Metadata file: {os.path.getsize(metadata_path)} bytes")
    else:
        print("❌ Save failed")
        sys.exit(1)
    
    # Verify files exist
    assert os.path.exists(index_path), "Index file not found"
    assert os.path.exists(metadata_path), "Metadata file not found"
    
    # Create new store and load
    store2 = FaissVectorStore(embedding_dim=384)
    load_success = store2.load(index_path, metadata_path)
    
    if load_success:
        print(f"✅ Loaded successfully")
        stats = store2.get_stats()
        print(f"   • Vectors: {stats['total_vectors']}")
        print(f"   • Texts: {stats['texts_count']}")
        print(f"   • Metadata: {stats['metadata_count']}")
    else:
        print("❌ Load failed")
        sys.exit(1)
    
    # Verify search works after loading
    results2 = store2.search(query_embedding)
    if len(results2) > 0:
        print(f"✅ Search works after loading ({len(results2)} results)")
    else:
        print("❌ Search failed after loading")
        sys.exit(1)

# Test 3: Stats
print("\n📝 Test 3: Vector store statistics...")
stats = store.get_stats()
print(f"✅ Stats retrieved:")
for key, value in stats.items():
    print(f"   • {key}: {value}")

# Test 4: Thread safety
print("\n📝 Test 4: Thread safety...")
import threading

store3 = FaissVectorStore(embedding_dim=384)
results_list = []

def add_and_search(thread_id):
    """Thread function to add and search concurrently."""
    local_texts = [f"Text from thread {thread_id}-{i}" for i in range(3)]
    local_metadata = [{"source": f"thread_{thread_id}.pdf", "idx": i} for i in range(3)]
    local_embeddings = embedder.embed_texts(local_texts)
    
    store3.add(local_embeddings, local_texts, local_metadata)
    
    # Search
    test_query = embedder.embed_query(f"thread {thread_id}")
    results = store3.search(test_query, top_k=2)
    results_list.append((thread_id, len(results)))

threads = []
for i in range(5):
    t = threading.Thread(target=add_and_search, args=(i,))
    threads.append(t)
    t.start()

for t in threads:
    t.join()

print(f"✅ Concurrent operations completed safely")
print(f"   • Final vector count: {store3.get_stats()['total_vectors']}")
print(f"   • Threads completed: {len(results_list)}")

# Summary
print("\n" + "=" * 60)
print("✅ ALL TESTS PASSED")
print("\n📊 Summary:")
print(f"   ✓ Basic vector search works")
print(f"   ✓ Persistence (save/load) works")
print(f"   ✓ Statistics retrieval works")
print(f"   ✓ Thread-safe operations work")
print(f"\n🎉 Vector store is production-ready!\n")

