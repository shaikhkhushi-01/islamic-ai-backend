def has_enough_context(context):
    # Short, directly matched knowledge-base entries can still support a
    # concise answer. Reject empty or extremely small snippets, not every
    # entry shorter than an arbitrary 100-character threshold.
    return bool(context and len(context.strip()) >= 40)
