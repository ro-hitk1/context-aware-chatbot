import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver

from database.connection import (
    initialize_database_directory,
    get_database_path
)


def create_checkpointer():
    """Create and initialize a LangGraph SQLite checkpointer."""

    initialize_database_directory()

    database_path = get_database_path()

    connection = sqlite3.connect(
        str(database_path),
        check_same_thread=False,
        timeout=30
    )

    # Enable SQLite foreign key support
    connection.execute("PRAGMA foreign_keys = ON")

    # Initialize LangGraph checkpointer
    checkpointer = SqliteSaver(connection)
    checkpointer.setup()

    return checkpointer