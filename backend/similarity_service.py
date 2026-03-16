from rapidfuzz import fuzz

SIMILARITY_THRESHOLD = 85

def find_similar_error(new_error, existing_errors):
    for err in existing_errors:
        score = fuzz.ratio(new_error, err.message)
        if score >= SIMILARITY_THRESHOLD:
            return err
    return None


def find_similar_errors(reference_message, existing_errors):
    """Return all errors similar to a reference log message."""
    similar = []
    for err in existing_errors:
        score = fuzz.ratio(reference_message, err.message)
        if score >= SIMILARITY_THRESHOLD:
            similar.append({
                "id": err.id,
                "message": err.message,
                "count": err.count,
                "context_before": err.context_before,
                "context_after": err.context_after,
                "score": score,
            })
    similar.sort(key=lambda x: x["score"], reverse=True)
    return similar
