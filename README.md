# AI Business Assistant Chatbot

An AI-powered chatbot backend built with **FastAPI, Python, Google Gemini, and PostgreSQL**. The project focuses on building a scalable AI assistant with persistent conversations, conversation summarization, and token usage tracking.

## Overview

AI Business Assistant is a backend application that allows users to interact with an AI assistant through conversations. It stores messages in a PostgreSQL database and uses conversation summaries to reduce the amount of chat history sent to the AI model.

The project is designed to explore practical AI engineering concepts, including LLM integration, conversation memory, token optimization, and AI provider abstraction.

## Tech Stack

- **Python 3.11** – Backend programming language
- **FastAPI** – API framework
- **Google Gemini** – Large Language Model
- **SQLAlchemy 2.0** – Asynchronous ORM
- **PostgreSQL 16** – Relational database
- **Alembic** – Database migrations
- **Pydantic v2** – Data validation and settings
- **asyncpg** – Asynchronous PostgreSQL driver
- **uv** – Python package and environment management
- **pytest** – Testing

## Features

### 1. AI Chat

- Send messages to the AI assistant.
- Receive AI-generated responses using Google Gemini.
- Maintain multiple conversations.
- Store user and assistant messages in PostgreSQL.

### 2. Conversation Management

- Create and retrieve conversations.
- List existing conversations.
- Store conversation messages.
- Generate conversation titles using AI.

### 3. Conversation Memory

Instead of sending the entire conversation history with every request, the application uses a summary-based memory approach.

- Maintains a summary of previous conversation messages.
- Generates summaries when enough unsummarized messages accumulate.
- Uses a message checkpoint to track which messages have already been summarized.
- Combines the existing summary with recent conversation messages to provide context to the AI.

This helps reduce prompt size and token consumption while preserving important conversation context.

### 4. Token Usage Tracking

Tracks AI model token consumption for assistant responses.

Each assistant message can store:

- `prompt_tokens`
- `completion_tokens`
- `total_tokens`
- `model`

This provides visibility into model usage and helps monitor AI API consumption.

## Project Structure

```text
ai-business-assistant/
│
├── alembic/
│   └── versions/
│
├── src/
│   ├── api/
│   │   └── v1/
│   │       └── routes/
│   │
│   ├── core/
│   │
│   ├── database/
│   │
│   ├── models/
│   │
│   ├── repositories/
│   │
│   ├── schemas/
│   │
│   ├── services/
│   │
│   ├── providers/
│   │
│   └── main.py
│
├── tests/
│
├── .env.example
├── .gitignore
├── alembic.ini
├── pyproject.toml
└── README.md
```

## Getting Started

### Prerequisites

Make sure you have the following installed:

- Python 3.11
- PostgreSQL 16
- uv
- Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/Danyal-Khursheed/ai-business-assistent.git

cd ai-business-assistent
```

### 2. Install Dependencies

```bash
uv sync
```

### 3. Configure Environment Variables

Create your environment file:

```bash
cp .env.example .env
```

Configure the required values in `.env`, including:

```env
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/AI_Business_Assistant

GEMINI_API_KEY=your_gemini_api_key
```

Use the actual environment variable names defined in your application settings.

### 4. Run Database Migrations

```bash
uv run alembic upgrade head
```

### 5. Start the Development Server

```bash
uv run uvicorn src.main:app --reload
```

The API should now be available at:

```text
http://127.0.0.1:8000
```

### 6. API Documentation

FastAPI provides interactive API documentation.

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## AI Conversation Flow

The application follows this general flow:

1. A user sends a message to a conversation.
2. The application retrieves the conversation and its message history.
3. The conversation summary and relevant recent messages are prepared as AI context.
4. The context is sent to Google Gemini.
5. Gemini generates a response.
6. The assistant response and token usage are stored in PostgreSQL.
7. Conversation summarization maintains longer-term context as the conversation grows.

## Token Optimization

Traditional chatbot implementations often send the complete conversation history with every request.

This project uses summary-based memory to reduce unnecessary prompt tokens.

**Traditional approach:**

```text
User Message
     |
     v
Retrieve Complete Conversation
     |
     v
Send All Messages to Gemini
     |
     v
Generate Response
```

**Current approach:**

```text
User Message
     |
     v
Retrieve Conversation Summary
     |
     v
Retrieve Recent Messages
     |
     v
Prepare Optimized Context
     |
     v
Send Context to Gemini
     |
     v
Generate Response
```

## Current Development Focus

The project is being developed incrementally, with a focus on practical AI engineering.

Planned areas of exploration include:

- Gemini Function Calling / Tool Calling
- Structured Outputs
- Retrieval-Augmented Generation (RAG)
- AI Agent workflows
- Multiple AI provider integrations
- Advanced conversation memory
- AI usage monitoring and optimization

## License

This project is currently under development.
