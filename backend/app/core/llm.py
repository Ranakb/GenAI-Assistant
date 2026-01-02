from app.config import settings

def get_llm():
    """
    Centralized LLM factory.
    Lazy-imported to avoid import-time crashes.
    """
    if settings.LLM_PROVIDER == "ollama":
        from langchain_community.llms import Ollama

        return Ollama(
            model=settings.OLLAMA_MODEL,
            temperature=0.2,
            num_predict=256
        )

    raise ValueError("Unsupported LLM provider")
