from app.core.llm import get_llm
import json

SYSTEM_PROMPT = """
You are a helpful AI assistant.
Answer ONLY using the provided context.
If the answer is not in the context, say "I don't know".
"""

def calculate_confidence_from_distances(distances: list[float], max_distance: float = 10.0) -> float:
    """
    Calculate confidence score from embedding distances (L2 norm).
    Lower distances = higher confidence (0.0-1.0 scale).
    
    Args:
        distances: List of L2 distances from FAISS search
        max_distance: Distance threshold (distances > this = 0 confidence)
        
    Returns:
        Confidence score (0.0 = no confidence, 1.0 = maximum confidence)
    """
    if not distances:
        return 0.0
    
    # Use average distance of top results
    avg_distance = sum(distances) / len(distances)
    
    # Convert distance to confidence (inverted and normalized)
    # Distance 0 = confidence 1.0, Distance max_distance = confidence 0.0
    confidence = max(0.0, 1.0 - (avg_distance / max_distance))
    
    return round(confidence, 3)


def extract_evidence_snippets(retrieved_chunks: list[dict], max_evidence: int = 3) -> list[dict]:
    """
    Extract supporting evidence snippets from retrieved chunks.
    
    Args:
        retrieved_chunks: List of chunks with metadata and distance info
        max_evidence: Maximum number of evidence snippets to return
        
    Returns:
        List of evidence dicts with source, snippet, and confidence
    """
    evidence = []
    
    for i, chunk in enumerate(retrieved_chunks[:max_evidence]):
        # Get distance if available (used to calculate per-chunk confidence)
        distance = chunk.get('distance', 0.0)
        chunk_confidence = max(0.0, 1.0 - (distance / 10.0))
        
        evidence.append({
            "source": chunk['metadata'].get('source', 'Unknown'),
            "snippet": chunk['text'][:200] + ("..." if len(chunk['text']) > 200 else ""),
            "confidence": round(chunk_confidence, 3),
            "chunk_index": i + 1
        })
    
    return evidence


def run_rag(query: str, retrieved_chunks: list[dict]) -> dict:
    """
    Run RAG pipeline and return structured response with confidence and evidence.
    
    Returns:
        Dict with keys: answer, confidence, evidence, sources
    """
    context = "\n\n".join(
        f"Source: {c['metadata']['source']}\n{c['text']}"
        for c in retrieved_chunks
    )

    prompt = f"""
{SYSTEM_PROMPT}

Context:
{context}

Question:
{query}
"""

    llm = get_llm()
    answer = llm.invoke(prompt)
    
    # Calculate confidence from distances
    distances = [c.get('distance', 0.0) for c in retrieved_chunks]
    confidence = calculate_confidence_from_distances(distances)
    
    # Extract evidence snippets
    evidence = extract_evidence_snippets(retrieved_chunks)
    
    # Get unique sources
    sources = list(set(c['metadata'].get('source', 'Unknown') for c in retrieved_chunks))
    
    return {
        "answer": answer,
        "confidence": confidence,
        "evidence": evidence,
        "sources": sources,
        "num_chunks_used": len(retrieved_chunks)
    }
