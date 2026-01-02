from app.core.llm import get_llm

CLASSIFIER_PROMPT = """
Classify the user query into one of these categories:
- knowledge: requires document retrieval
- general: can be answered without documents

Query:
{query}

Respond with ONLY one word: knowledge or general
"""

def classify_query(query: str) -> str:
    llm = get_llm()
    result = llm.invoke(CLASSIFIER_PROMPT.format(query=query))
    return result.strip().lower()
