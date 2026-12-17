
import sqlite3
from pathlib import Path
from contextlib import contextmanager

from config.settings import DATABASE_PATH


def get_database_path():
    """Return the configured SQLite database path."""

    return Path(DATABASE_PATH)


def initialize_database_directory():
    """Create the database directory if necessary."""

    database_path = get_database_path()

    database_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )


@contextmanager
def get_db_connection():
    """Provide a managed SQLite database connection."""

    initialize_database_directory()

    connection = sqlite3.connect(
        str(get_database_path()),
        timeout=30,
    )

    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
