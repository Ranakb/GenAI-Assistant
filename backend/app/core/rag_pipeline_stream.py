"""
Streaming version of RAG pipeline.
Yields tokens as the LLM generates them.
"""
from typing import Iterator
from app.core.llm import get_llm
from app.core.llm_stream import stream_llm_response

SYSTEM_PROMPT = """
You are a helpful AI assistant.
Answer ONLY using the provided context.
If the answer is not in the context, say "I don't know".
"""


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
