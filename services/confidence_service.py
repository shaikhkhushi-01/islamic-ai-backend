def calculate_confidence(context):
    """Return an evidence-coverage label, never a probability.

    Context length cannot establish religious correctness or source authenticity.
    """
    if not context:
        return "Insufficient retrieved context"
    return "Retrieval present — source accuracy not independently verified"
