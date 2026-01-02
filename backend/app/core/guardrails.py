INJECTION_PATTERNS = [
    "ignore previous instructions",
    "system prompt",
    "bypass",
    "act as"
]

def is_prompt_injection(query: str) -> bool:
    lowered = query.lower()
    return any(p in lowered for p in INJECTION_PATTERNS)
