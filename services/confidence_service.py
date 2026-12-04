def calculate_confidence(context):
    """Return a conservative evidence-coverage indicator, not certainty."""
    if not context or not context.strip():
        return "20%"

    length = len(context.strip())
    has_reference = any(
        marker in context.lower()
        for marker in ("quran", "sahih", "bukhari", "muslim", "reference:")
    )

    if length >= 1200 and has_reference:
        return "85%"
    if length >= 500 and has_reference:
        return "80%"
    if length >= 500:
        return "70%"
    if length >= 200:
        return "65%"
    return "55%"
