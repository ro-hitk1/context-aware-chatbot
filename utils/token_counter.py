
import tiktoken

from config.settings import settings


def get_token_encoder():
    """Return a tokenizer for the configured model."""

    try:
        return tiktoken.encoding_for_model(settings.GROQ_MODEL)
    except KeyError:
        return tiktoken.get_encoding("cl100k_base")


def count_text_tokens(text: str) -> int:
    if not text:
        return 0

    encoder = get_token_encoder()
    return len(encoder.encode(text))


def count_message_tokens(messages) -> int:
    if isinstance(messages, str):
        return count_text_tokens(messages)

    total_tokens = 0

    for message in messages:
        content = getattr(message, "content", message)

        if isinstance(content, str):
            total_tokens += count_text_tokens(content)
        else:
            total_tokens += count_text_tokens(str(content))

        total_tokens += 4

    return total_tokens
