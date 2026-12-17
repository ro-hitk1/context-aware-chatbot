
from langchain_groq import ChatGroq

from config.settings import (
    GROQ_API_KEY,
    GROQ_MODEL,
    TEMPERATURE,
)


def get_chat_model(temperature=None):
    """Create and return a configured Groq chat model."""

    if not GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY is missing. Set it in your .env file."
        )

    return ChatGroq(
        model=GROQ_MODEL,
        api_key=GROQ_API_KEY,
        temperature=(
            TEMPERATURE
            if temperature is None
            else temperature
        ),
    )
