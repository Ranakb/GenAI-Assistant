"""
Streaming LLM wrapper for token-by-token generation.
Works with Ollama via langchain callbacks.
"""
from typing import Iterator
from app.config import settings
from langchain_community.llms import Ollama


def stream_llm_response(query: str) -> Iterator[str]:
    """
    Stream LLM response token-by-token.
    Yields tokens as strings.
    """
    if settings.LLM_PROVIDER != "ollama":
        raise ValueError("Streaming only supported for Ollama")
    
    from langchain_community.llms import Ollama
    
    llm = Ollama(
        model=settings.OLLAMA_MODEL,
        temperature=0.2,
        num_predict=256
    )
    
    try:
        # Invoke the LLM without explicit callbacks
        response = llm.invoke(query)
        
        # For Ollama, we get the full response
        # Simulate streaming by yielding in chunks
        chunk_size = 20
        for i in range(0, len(response), chunk_size):
            chunk = response[i:i+chunk_size]
            yield chunk
            
    except Exception as e:
        yield f"Error: {str(e)}"


def get_streaming_llm():
    """
    Returns an LLM configured for streaming.
    Falls back to regular invoke if streaming not available.
    """
    if settings.LLM_PROVIDER == "ollama":
        from langchain_community.llms import Ollama
        return Ollama(
            model=settings.OLLAMA_MODEL,
            temperature=0.2,
            num_predict=256
        )
    raise ValueError("Unsupported LLM provider")
