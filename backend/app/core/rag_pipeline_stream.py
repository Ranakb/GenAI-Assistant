"""
Streaming version of RAG pipeline with confidence and evidence.
Yields tokens as the LLM generates them, then metadata.
"""
from typing import Iterator, Tuple
from app.core.llm import get_llm
from app.core.llm_stream import stream_llm_response
from app.core.rag_pipeline import calculate_confidence_from_distances, extract_evidence_snippets

SYSTEM_PROMPT = """
You are a helpful AI assistant.
Answer ONLY using the provided context.
If the answer is not in the context, say "I don't know".
"""


def stream_rag_with_metadata(query: str, retrieved_chunks: list[dict]) -> Tuple[Iterator[str], dict]:
    """
    Stream RAG response token-by-token with metadata.
    Returns both token generator and metadata dict.
    
    Args:
        query: User question
        retrieved_chunks: List of retrieved document chunks with metadata
        
    Returns:
        Tuple of (token_generator, metadata_dict)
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

    # Calculate metadata upfront
    distances = [c.get('distance', 0.0) for c in retrieved_chunks]
    confidence = calculate_confidence_from_distances(distances)
    evidence = extract_evidence_snippets(retrieved_chunks)
    sources = list(set(c['metadata'].get('source', 'Unknown') for c in retrieved_chunks))
    
    metadata = {
        "confidence": confidence,
        "evidence": evidence,
        "sources": sources,
        "num_chunks_used": len(retrieved_chunks)
    }
    
    # Return token generator and metadata
    token_gen = stream_llm_response(prompt)
    return token_gen, metadata


def stream_rag(query: str, retrieved_chunks: list[dict]) -> Iterator[str]:
    """
    Stream RAG response token-by-token.
    Yields tokens as they are generated.
    
    Args:
        query: User question
        retrieved_chunks: List of retrieved document chunks with metadata
        
    Yields:
        String tokens from the LLM response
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

    # Stream tokens from LLM
    for token in stream_llm_response(prompt):
        yield token
