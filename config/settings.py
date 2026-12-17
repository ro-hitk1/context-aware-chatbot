
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# ==============================
# GROQ CONFIGURATION
# ==============================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


# ==============================
# TAVILY WEB RESEARCH
# ==============================

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# Enable web research only when an API key is available
TAVILY_ENABLED = bool(TAVILY_API_KEY)


# ==============================
# DATABASE CONFIGURATION
# ==============================

DATABASE_PATH = os.getenv(
    "DATABASE_PATH",
    "data/conversations.db"
)


# ==============================
# EXISTING CONTEXT CONFIGURATION
# ==============================

RECENT_MESSAGE_COUNT = 15
MAX_CONTEXT_TOKENS = 8000
SUMMARIZATION_THRESHOLD = 0.70
MEMORY_RETRIEVAL_LIMIT = 5
TEMPERATURE = 0.2
