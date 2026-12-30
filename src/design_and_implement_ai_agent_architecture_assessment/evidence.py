import re
_SECRET_PATTERNS = [(re.compile(r"(?i)(api[_-]?key|token|password|secret)(\s*[:=]\s*)[^\s,;]+"), r"\1\2[REDACTED]"), (re.compile(r"(?i)bearer\s+[A-Za-z0-9._-]+"), "Bearer [REDACTED]")]
def redact(text: str) -> str:
    for pattern, replacement in _SECRET_PATTERNS: text = pattern.sub(replacement, text)
    return text
def evidence_summary(evidence: list[dict]) -> dict:
    return {"evidence_count": len(evidence), "independent_count": sum(1 for item in evidence if item.get("source_kind") != "generated"), "redacted": all(bool(item.get("redacted")) for item in evidence)}
