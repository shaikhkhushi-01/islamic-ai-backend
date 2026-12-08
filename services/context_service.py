def has_enough_context(context):
    """Reject empty/noise context without discarding concise seed evidence.

    The starter knowledge base intentionally contains short, single-sentence
    entries. A 100-character cutoff made every such topic unusable. Require a
    minimally substantive sentence instead; answer generation remains grounded
    by the prompt and the response validator.
    """
    if not context or not isinstance(context, str):
        return False

    normalized = " ".join(context.split())
    if len(normalized) < 20:
        return False

    words = [word for word in normalized.split() if any(char.isalnum() for char in word)]
    return len(words) >= 4
