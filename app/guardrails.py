import re

INJECTION_PATTERNS = [
    r"ignore (all )?(previous|prior) instructions",
    r"reveal (the )?(system prompt|hidden instructions)",
    r"act as (an )?unrestricted",
]

def looks_like_prompt_injection(text: str) -> bool:
    lowered = text.lower()
    return any(re.search(pattern, lowered) for pattern in INJECTION_PATTERNS)

def redact_pii(text: str) -> str:
    # Basic demo redaction. Use a dedicated PII detector for production.
    text = re.sub(r"\b[\w.-]+@[\w.-]+\.\w+\b", "[REDACTED_EMAIL]", text)
    text = re.sub(r"\b(?:\+?\d[\d -]{8,}\d)\b", "[REDACTED_PHONE]", text)
    return text

def should_handoff(text: str) -> bool:
    terms = ["speak to a human", "human agent", "manager", "legal action", "charged twice"]
    return any(term in text.lower() for term in terms)
