from config.settings import settings
from utils.token_counter import count_message_tokens
from memory.summarizer import summarize_conversation


def manage_context(state):
    """Summarize only newly eligible older conversation messages."""

    messages = state.get("messages", [])
    previous_summary = state.get("conversation_summary", "")
    summarized_count = state.get("summarized_message_count", 0)

    recent_count = settings.RECENT_MESSAGE_COUNT
    token_budget = settings.MAX_CONTEXT_TOKENS
    threshold = settings.SUMMARIZATION_THRESHOLD

    current_tokens = count_message_tokens(messages)
    print("Total messages:", len(messages))
    print("Estimated context tokens:", current_tokens)
    print("Summarization threshold:", settings.MAX_CONTEXT_TOKENS * settings.SUMMARIZATION_THRESHOLD)
    print("Previous summary:", state.get("conversation_summary", ""))

    # No summarization required
    if current_tokens <= token_budget * threshold:
        return {
            "context_tokens": current_tokens
        }

    # Preserve the configured number of recent messages
    if len(messages) <= recent_count:
        return {
            "context_tokens": current_tokens
        }

    eligible_end = len(messages) - recent_count

    # Identify only messages not previously summarized
    new_older_messages = messages[summarized_count:eligible_end]

    if not new_older_messages:
        return {
            "context_tokens": current_tokens
        }

    # Update summary incrementally
    updated_summary = summarize_conversation(
        previous_summary=previous_summary,
        older_messages=new_older_messages
    )

    final_tokens = (
        count_message_tokens(messages[eligible_end:])
        + count_message_tokens(updated_summary)
    )

    return {
        "conversation_summary": updated_summary,
        "summarized_message_count": eligible_end,
        "context_tokens": final_tokens
    }