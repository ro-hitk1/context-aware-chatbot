from database.memory_repository import fetch_memories


def retrieve_relevant_memories(
    query: str,
    user_id: str,
    limit: int = 5
):
    """Retrieve and rank relevant long-term memories."""

    if not query or not user_id or limit <= 0:
        return []

    memories = fetch_memories(user_id=user_id)

    if not memories:
        return []

    # Normalize query words
    query_words = {
        word.lower().strip(".,!?;:")
        for word in query.split()
        if len(word) > 2
    }

    scored_memories = []

    for memory in memories:
        memory_text = memory.get("memory", "")

        memory_words = {
            word.lower().strip(".,!?;:")
            for word in memory_text.split()
            if len(word) > 2
        }

        if not memory_words:
            continue

        # Calculate keyword overlap
        overlap = len(query_words.intersection(memory_words))

        score = overlap / len(query_words) if query_words else 0

        if score > 0:
            scored_memories.append(
                (score, memory_text)
            )

    # Sort by relevance score
    scored_memories.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        memory
        for _, memory in scored_memories[:limit]
    ]