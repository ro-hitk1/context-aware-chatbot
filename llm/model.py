
from langchain_groq import ChatGroq

from config.settings import settings


def get_chat_model(temperature=None):
    """Create and return a configured Groq chat model."""

    if not settings.GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY is missing. Set it in your .env file."
        )

    return ChatGroq(
        model=settings.GROQ_MODEL,
        api_key=settings.GROQ_API_KEY,
        temperature=(
            settings.TEMPERATURE
            if temperature is None
            else temperature
        )
    )
