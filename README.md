# Context-Aware Conversational Chatbot

A context-aware AI chatbot built using **Python, LangGraph, Groq, SQLite, and Streamlit**. The application maintains conversation continuity, summarizes older conversation history, retrieves relevant long-term user memories, and resolves context-dependent follow-up questions.

## Features

- **Conversation persistence:** Stores conversation history and graph state using LangGraph SQLite checkpointers.
- **Context management:** Preserves recent messages and summarizes older conversation history when the configured token threshold is exceeded.
- **Long-term memory:** Extracts useful user information and stores it separately in SQLite.
- **Memory retrieval:** Retrieves relevant stored memories based on keyword overlap with the current query.
- **Follow-up resolution:** Converts context-dependent questions into standalone questions using conversation history.
- **LLM integration:** Uses Groq-hosted language models for response generation, summarization, follow-up resolution, and memory extraction.
- **Interactive interface:** Provides a Streamlit-based conversational interface.
- **Modular architecture:** Separates graph workflows, memory management, database operations, LLM integration, and UI components.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| LLM provider | Groq |
| LLM integration | LangChain |
| Workflow orchestration | LangGraph |
| Conversation persistence | SQLite |
| Long-term memory storage | SQLite |
| Frontend | Streamlit |
| Token counting | tiktoken |
| Testing | pytest |

## Project Architecture

The application follows a modular architecture, with LangGraph coordinating the conversation workflow.

### LangGraph Workflow

1. **Memory Retrieval:** Retrieves relevant long-term user memories.
2. **Context Management:** Checks the conversation token count and summarizes eligible older messages when necessary.
3. **Follow-up Resolution:** Rewrites context-dependent questions into standalone questions.
4. **Response Generation:** Generates an answer using the managed conversation context and Groq model.
5. **Memory Extraction:** Identifies useful user information from the latest conversation exchange and stores it for future retrieval.

### Workflow Overview

```text
          User Message
                |
                v
        Memory Retrieval
                |
                v
        Context Management
                |
                v
       Follow-up Resolution
                |
                v
       Response Generation
                |
                v
        Memory Extraction
                |
                v
          Final Response
```

## Project Structure

```text
context-aware-langgraph-chatbot/
│
├── app.py
│
├── config/
│   ├── __init__.py
│   └── settings.py
│
├── graph/
│   ├── __init__.py
│   ├── state.py
│   ├── workflow.py
│   │
│   ├── nodes/
│   │   ├── __init__.py
│   │   ├── memory_retrieval.py
│   │   ├── context_manager.py
│   │   ├── followup_resolver.py
│   │   ├── response_generator.py
│   │   └── memory_extractor.py
│   │
│   └── edges/
│       ├── __init__.py
│       └── routing.py
│
├── memory/
│   ├── __init__.py
│   ├── conversation_memory.py
│   ├── long_term_memory.py
│   ├── summarizer.py
│   └── memory_retriever.py
│
├── llm/
│   ├── __init__.py
│   ├── model.py
│   └── prompts.py
│
├── database/
│   ├── __init__.py
│   ├── connection.py
│   ├── checkpoint_manager.py
│   ├── memory_repository.py
│   └── schema.py
│
├── utils/
│   ├── __init__.py
│   ├── token_counter.py
│   ├── context_builder.py
│   └── logger.py
│
├── ui/
│   ├── __init__.py
│   ├── chat_interface.py
│   ├── sidebar.py
│   └── chat_history.py
│
├── tests/
│   ├── __init__.py
│   ├── test_graph.py
│   ├── test_memory.py
│   ├── test_summarization.py
│   └── test_context_manager.py
│
├── data/
│   └── .gitkeep
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/ro-hitk1/context-aware-chatbot
cd context-aware-chatbot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate the environment:

**Windows**

```bash
venv\Scripts\activate
```

**macOS / Linux**

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

```dotenv
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
DATABASE_PATH=data/conversations.db
```

Replace the placeholder with your actual Groq API key.

**Important:** Never commit your `.env` file or expose your API key on GitHub.

### 5. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal to access the chatbot.

## Database Design

The application uses SQLite for two separate storage purposes.

### 1. Conversation Checkpoints

LangGraph's SQLite checkpointer persists conversation state, including messages and graph state, using conversation thread identifiers.

### 2. Long-Term Memory

The `long_term_memories` table stores user-specific information.

| Column | Description |
|---|---|
| `id` | Unique memory identifier |
| `user_id` | Identifier associated with the user |
| `memory` | Stored user information |
| `created_at` | Memory creation timestamp |
| `updated_at` | Last update timestamp |

## Long-Term Memory Strategy

Long-term memory is maintained separately from the conversation transcript.

The memory workflow:

1. Extracts potentially useful information from the latest user-assistant exchange.
2. Stores extracted memories in SQLite.
3. Retrieves relevant memories for subsequent queries.
4. Supplies retrieved memories to the response-generation node.

The current retrieval implementation uses keyword overlap rather than embedding-based semantic search.

## Testing

The project includes automated tests using pytest.

Test coverage includes:

- Graph response generation.
- Long-term memory insertion, retrieval, updating, and deletion.
- Conversation summarization.
- Context management and summarization thresholds.

Run the test suite:

```bash
pytest -v
```

The automated tests use mocked LLM responses for graph-related tests, so they do not independently verify live Groq model behavior.

## Future Improvements

- Embedding-based semantic memory retrieval.
- Memory deduplication and improved memory updating.
- More robust incremental summarization.
- User authentication and multi-user support.
- Improved context-window and token-budget management.
- Expanded integration and end-to-end testing.
- Production deployment with durable database storage.

## License

This project is intended for educational and portfolio purposes. Add an appropriate open-source license before public distribution.