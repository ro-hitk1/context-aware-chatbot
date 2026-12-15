from database.connection import get_db_connection


def insert_memory(user_id: str, memory: str):
    """Insert a long-term memory for a user."""

    if not user_id or not memory or not memory.strip():
        raise ValueError("User ID and memory are required.")

    with get_db_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO long_term_memories (user_id, memory)
            VALUES (?, ?)
            """,
            (user_id, memory.strip())
        )

        return cursor.lastrowid


def fetch_memories(user_id: str):
    """Retrieve all memories belonging to a user."""

    if not user_id:
        return []

    with get_db_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, user_id, memory, created_at, updated_at
            FROM long_term_memories
            WHERE user_id = ?
            ORDER BY created_at DESC, id DESC
            """,
            (user_id,)
        ).fetchall()

    return [dict(row) for row in rows]


def delete_memory(user_id: str, memory_id: int):
    """Delete a specific memory belonging to a user."""

    if not user_id or memory_id is None:
        return False

    with get_db_connection() as connection:
        cursor = connection.execute(
            """
            DELETE FROM long_term_memories
            WHERE user_id = ? AND id = ?
            """,
            (user_id, memory_id)
        )

        return cursor.rowcount > 0


def update_memory(user_id: str, memory_id: int, new_memory: str):
    """Update an existing user memory."""

    if not user_id or memory_id is None:
        return False

    if not new_memory or not new_memory.strip():
        raise ValueError("Memory content cannot be empty.")

    with get_db_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE long_term_memories
            SET memory = ?, updated_at = CURRENT_TIMESTAMP
            WHERE user_id = ? AND id = ?
            """,
            (new_memory.strip(), user_id, memory_id)
        )

        return cursor.rowcount > 0