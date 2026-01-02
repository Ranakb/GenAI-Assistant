from app.core.llm import get_llm

SYSTEM_PROMPT = """
You are a helpful AI assistant.
Answer ONLY using the provided context.
If the answer is not in the context, say "I don't know".
"""

def run_rag(query: str, retrieved_chunks: list[dict]):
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
    return llm.invoke(prompt)
