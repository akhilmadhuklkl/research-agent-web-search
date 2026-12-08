# Finalized Technology Stack

## Stack decision

The first implementation will use a React and TypeScript frontend, a Vite development toolchain, and a Python FastAPI backend. The backend will use the OpenAI API, Tavily Search, BeautifulSoup, Requests, pytest, and Ruff. The application will use small provider interfaces so that the model provider or search provider can be replaced later without rewriting the complete workflow.

## Runtime technologies

| Technology | Decision | Purpose |
| --- | --- | --- |
| Python 3.11+ | Selected | Main programming language for the research pipeline |
| FastAPI | Selected | HTTP API layer for the Python research backend |
| Uvicorn | Selected | Local ASGI server for the FastAPI backend |
| OpenAI API | Selected | Query planning, evidence extraction, validation, and report writing |
| Tavily Search API | Selected | Search results designed for AI research workflows |
| Requests | Selected | HTTP requests for retrieving web pages |
| BeautifulSoup | Selected | Extracting readable text from HTML pages |
| React + TypeScript | Selected | Custom user interface and typed frontend logic |
| Vite | Selected | Frontend development server and build tool |
| Markdown | Selected | Simple, portable report format |

## Development technologies

| Technology | Decision | Purpose |
| --- | --- | --- |
| pytest | Selected | Unit and integration testing |
| Ruff | Selected | Formatting and linting |
| python-dotenv | Selected | Loading local environment variables during development |
| Git and GitHub | Selected | Version control and project history |

## Why these choices fit the project

Python has strong support for web requests, HTML parsing, language-model APIs, testing, and rapid prototyping. FastAPI provides a clear API boundary between the research backend and the custom interface. React and TypeScript give us control over the visual language, interaction design, animations, and evidence presentation. Vite keeps frontend development fast and lightweight. OpenAI provides the model layer required for structured query planning and evidence extraction. Tavily is the initial search provider because the project needs search results that can be used as inputs to a research pipeline. Requests and BeautifulSoup keep page retrieval understandable and lightweight.

The stack is intentionally small. A simpler stack will make it easier to understand failures, trace claims back to sources, and focus on research quality rather than infrastructure.

## Provider boundaries

The code should not spread provider-specific logic throughout the application. We will isolate:

- language-model calls behind a model client;
- web search behind a search client;
- page retrieval behind a fetcher;
- report writing behind a report service.

This means a future migration to another model or search provider can be made in one area and tested independently.

## Deliberately postponed technologies

The first version will not require:

- a vector database;
- a relational database;
- a task queue;
- a separate frontend framework;
- cloud hosting;
- a production observability platform;
- an agent framework such as LangChain or LangGraph.

These may become useful later, but adding them before the core workflow is validated would increase complexity without helping the first local MVP.

## Configuration variables

The initial environment configuration will support:

```text
OPENAI_API_KEY
TAVILY_API_KEY
OPENAI_MODEL
MAX_SEARCH_QUERIES
MAX_SOURCES
REPORTS_DIR
```

Secrets must remain in `.env` or the local environment and must never be committed.
