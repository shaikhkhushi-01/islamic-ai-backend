def calculate_confidence(context):
    """Return a conservative estimate; context length alone is not proof."""
    if not context or len(context.strip()) < 80:
        return "35%"
    if len(context.strip()) < 250:
        return "60%"
    if len(context.strip()) < 800:
        return "70%"
    return "75%"
