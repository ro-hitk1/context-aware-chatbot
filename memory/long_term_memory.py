from database.memory_repository import (
    insert_memory,
    fetch_memories,
    delete_memory,
)


def save_memory(user_id: str, memory: str):
    """Save a long-term memory for a user."""

    if not user_id or not memory or not memory.strip():
        return False

    insert_memory(
        user_id=user_id,
        memory=memory.strip()
    )

    return True


def get_user_memories(user_id: str):
    """Retrieve all long-term memories belonging to a user."""

    if not user_id:
        return []

    return fetch_memories(user_id=user_id)


def remove_memory(user_id: str, memory_id: int):
    """Delete a specific memory belonging to a user."""

    if not user_id or memory_id is None:
        return False

    delete_memory(
        user_id=user_id,
        memory_id=memory_id
    )

    return True