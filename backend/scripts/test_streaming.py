"""
Test script for WebSocket streaming endpoint.
Run this to verify streaming works without running the full dev server.
"""
import asyncio
import json
import sys
import os

sys.path.insert(0, os.path.abspath("backend"))

# Test imports
try:
    from app.core.llm_stream import stream_llm_response, get_streaming_llm
    from app.core.rag_pipeline_stream import stream_rag
    from app.core.knowledge_base import search_documents, add_documents
    from app.core.embeddings import EmbeddingModel
    print("✅ All imports successful")
except Exception as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)


def test_streaming_simple():
    """Test basic streaming functionality."""
    print("\n📝 Test 1: Basic streaming...")
    try:
        query = "What is machine learning?"
        tokens = []
        for token in stream_llm_response(query):
            tokens.append(token)
            print(f"  Token: {repr(token[:20])}...")
        
        full = "".join(tokens)
        print(f"✅ Streaming works. Total tokens: {len(tokens)}, Response length: {len(full)}")
        return True
    except Exception as e:
        print(f"❌ Streaming test failed: {e}")
        return False


def test_rag_streaming():
    """Test RAG streaming with sample data."""
    print("\n📝 Test 2: RAG streaming...")
    try:
        # Add sample documents
        sample_texts = [
            "Machine learning is a subset of artificial intelligence.",
            "Deep learning uses neural networks with many layers.",
            "RAG combines retrieval and generation for better accuracy."
        ]
        sample_metadata = [
            {"source": "doc1.pdf"},
            {"source": "doc2.pdf"},
            {"source": "doc3.pdf"}
        ]
        add_documents(sample_texts, sample_metadata)
        print("  Added 3 sample documents to knowledge base")
        
        # Search and stream
        query = "What is machine learning?"
        retrieved = search_documents(query, top_k=2)
        print(f"  Retrieved {len(retrieved)} chunks")
        
        tokens = []
        for token in stream_rag(query, retrieved):
            tokens.append(token)
        
        full = "".join(tokens)
        print(f"✅ RAG streaming works. Response length: {len(full)}")
        return True
    except Exception as e:
        print(f"❌ RAG streaming test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_metadata_streaming():
    """Test metadata extraction."""
    print("\n📝 Test 3: Metadata extraction...")
    try:
        retrieved = search_documents("test query", top_k=2)
        sources = list({c["metadata"]["source"] for c in retrieved})
        print(f"  Extracted sources: {sources}")
        print(f"✅ Metadata extraction works")
        return True
    except Exception as e:
        print(f"❌ Metadata test failed: {e}")
        return False


if __name__ == "__main__":
    print("🚀 WebSocket Streaming Tests")
    print("=" * 50)
    
    results = []
    
    # Run tests
    results.append(("Streaming", test_streaming_simple()))
    results.append(("RAG Streaming", test_rag_streaming()))
    results.append(("Metadata", test_metadata_streaming()))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Summary:")
    passed = sum(1 for _, r in results if r)
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status}: {name}")
    
    print(f"\nTotal: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("\n🎉 All tests passed! Streaming implementation is ready.")
    else:
        print("\n⚠️  Some tests failed. Check logs above.")
        sys.exit(1)
