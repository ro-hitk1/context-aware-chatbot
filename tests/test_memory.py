
import pytest

from database.schema import initialize_schema
from database import connection as db_connection
from database.memory_repository import (
    insert_memory,
    fetch_memories,
    delete_memory,
    update_memory,
)


@pytest.fixture
def test_database(tmp_path, monkeypatch):
    """Use a temporary SQLite database for testing."""

    test_db_path = tmp_path / "test_memory.db"

    monkeypatch.setattr(
        db_connection,
        "DATABASE_PATH",
        str(test_db_path),
    )

    initialize_schema()

    return test_db_path


def test_insert_and_fetch_memory(test_database):
    """Verify that a memory can be inserted and retrieved."""

    insert_memory(
        user_id="user_1",
        memory="User prefers Python."
    )

    memories = fetch_memories(user_id="user_1")

    assert len(memories) == 1
    assert memories[0]["memory"] == "User prefers Python."


def test_memory_is_isolated_by_user(test_database):
    """Verify users cannot retrieve each other's memories."""

    insert_memory("user_1", "Likes Python.")
    insert_memory("user_2", "Likes Java.")

    memories = fetch_memories("user_1")

    assert len(memories) == 1
    assert memories[0]["memory"] == "Likes Python."


def test_update_memory(test_database):
    """Verify that an existing memory can be updated."""

    memory_id = insert_memory(
        "user_1",
        "User likes Python."
    )

    updated = update_memory(
        user_id="user_1",
        memory_id=memory_id,
        new_memory="User prefers Python."
    )

    memories = fetch_memories("user_1")

    assert updated is True
    assert memories[0]["memory"] == "User prefers Python."


def test_delete_memory(test_database):
    """Verify that a memory can be deleted."""

    memory_id = insert_memory(
        "user_1",
        "Temporary memory."
    )

    deleted = delete_memory(
        user_id="user_1",
        memory_id=memory_id
    )

    memories = fetch_memories("user_1")

    assert deleted is True
    assert len(memories) == 0


def test_delete_memory_from_wrong_user(test_database):
    """Verify that users cannot delete another user's memory."""

    memory_id = insert_memory(
        "user_1",
        "Private memory."
    )

    deleted = delete_memory(
        user_id="user_2",
        memory_id=memory_id
    )

    assert deleted is False
    assert len(fetch_memories("user_1")) == 1
