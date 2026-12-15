
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Centralized application configuration."""

    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")

    GROQ_MODEL: str = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-120b"
    )

    DATABASE_PATH: str = os.getenv(
        "DATABASE_PATH",
        "data/conversations.db"
    )

    RECENT_MESSAGE_COUNT: int = 15

    MAX_CONTEXT_TOKENS: int = 8000

    SUMMARIZATION_THRESHOLD: float = 0.70

    MEMORY_RETRIEVAL_LIMIT: int = 5

    TEMPERATURE: float = 0.2


settings = Settings()

