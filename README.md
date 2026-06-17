# Multi-Agent AI System

A full-stack multi-agent AI system that solves complex, multi-step problems by orchestrating specialized AI agents with custom tool-calling capabilities. Built with LangGraph, FastAPI, React, PostgreSQL, Celery, and Groq.

## Architecture Overview

```
User Query → FastAPI → LangGraph Orchestrator → Agents → Tools → Final Output
                    ↓                          ↓         ↓
              WebSocket (real-time)      PostgreSQL     Redis/Celery
                    ↓                     (logging)     (async queue)
              React Frontend
           (Agent Visualization)
```

### Agent Workflow (Sequential Pipeline)

```
Planner → Researcher → Analyst → Writer
   │           │           │         │
   │  Creates  │  Gathers  │ Analyzes│  Synthesizes
   │  plan     │  data     │  data   │  final output
   ▼           ▼           ▼         ▼
         Shared State (passed between agents)
```

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) with Docker Compose v2
- An LLM API key (tested with [Groq](https://console.groq.com/keys) — free tier available)

## Quick Start (Docker Compose — Recommended)

### 1. Clone and Configure

```bash
git clone <repo-url> multi-agent-system
cd multi-agent-system
cp .env.example .env
```

Edit `.env` with your Groq API key:

```env
LLM_PROVIDER=groq
GROQ_API_KEY=gsk-your-key-here
GROQ_MODEL=qwen/qwen3-32b
```

### 2. Build and Start

```bash
docker compose up --build
```

This starts all 5 services:
| Service | Port | Description |
|---------|------|-------------|
| `backend` | `8000` | FastAPI + LangGraph orchestration |
| `celery_worker` | — | Async task processing |
| `frontend` | `3000` | React dashboard |
| `postgres` | `5432` | Database |
| `redis` | `6379` | Message broker / cache |

### 3. Open the UI

Navigate to **http://localhost:3000** and submit a task.

### Stop

```bash
docker compose down
```

## Agent Orchestration Logic

### Agents

| Agent | Role | Tools Used |
|-------|------|------------|
| **Planner** | Analyzes task, creates step-by-step execution plan | None (LLM only) |
| **Researcher** | Gathers information from web and external sources | `web_search`, `weather` |
| **Analyst** | Processes data, performs calculations, validates findings | `calculator`, `file_read` |
| **Writer** | Synthesizes all findings into final polished output | None (LLM only) |

### State Flow

Each agent receives and enriches a shared `AgentState` object:

```python
{
    "task": str,           # Original user task
    "plan": str,           # Planner's execution plan
    "research_data": str,  # Researcher's findings
    "analysis_data": str,  # Analyst's computations
    "final_output": str,   # Writer's final output
    "messages": [...],     # Agent message history
    "tool_calls": [...],   # All tool invocations
    "current_agent": str,  # Currently active agent
    "errors": [...],       # Any errors encountered
    "status": str,         # pending/running/completed/failed
}
```

### Orchestration Pattern

The system uses a **sequential pipeline** pattern via LangGraph:

1. **Planner** analyzes the task and produces a structured plan
2. **Researcher** executes the plan's research phase using web tools
3. **Analyst** processes research data with computations
4. **Writer** synthesizes everything into final output

Each agent can call tools iteratively (up to 6 iterations for Researcher, 4 for Analyst) before proceeding.

## Custom Tools

### 1. Web Search Tool (`web_search`)

- **Input**: `query` (str), `max_results` (int, 1-10)
- **Output**: JSON array of search results with title, URL, snippet
- **Backends**: Tavily API (preferred), DuckDuckGo (fallback), DuckDuckGo Instant Answer (fallback2)
- **Error handling**: Falls through three backends before reporting failure

### 2. Calculator Tool (`calculator`)

- **Input**: `expression` (str, e.g. `"sqrt(144) * 2"`)
- **Output**: JSON with expression, result, formatted value
- **Safety**: Whitelist-based eval with only math functions exposed
- **Supported**: `+`, `-`, `*`, `/`, `**`, `%`, `//`, `sin`, `cos`, `tan`, `sqrt`, `log`, `factorial`, `pi`, `e`, etc.

### 3. Weather Tool (`weather`)

- **Input**: `location` (str), `units` (metric/imperial)
- **Output**: JSON with temperature, humidity, conditions, wind
- **Backends**: OpenWeatherMap API (with key), wttr.in (free fallback)
- **Error handling**: Location not found, API errors, network timeouts

### 4. File I/O Tools (`file_read`, `file_write`)

- **Input**: `file_path` (str), `content` (str for write)
- **Output**: JSON with file content or write confirmation
- **Safety**: Path normalization, existence checks

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/tasks` | Submit a new task |
| GET | `/api/tasks` | List recent tasks |
| GET | `/api/tasks/{run_id}` | Get task details and logs |
| POST | `/api/tasks/{run_id}/retry` | Retry a failed task |
| WS | `/ws/{run_id}` | Real-time agent updates |
| GET | `/health` | Health check |

### WebSocket Events

```json
// Agent starts working
{"type": "agent_start", "agent": "Planner", "state": {...}}

// Agent completes
{"type": "agent_complete", "agent": "Researcher", "state": {...}}

// Tool call made
{"type": "agent_complete", "state": {"tool_calls": [...]}}

// Workflow finished
{"type": "workflow_complete", "state": {...}}

// Error occurred
{"type": "agent_error", "agent": "Analyst", "error": "..."}
```

## Database Schema

### `agent_runs`
| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| task | TEXT | Original task description |
| status | ENUM | pending/running/completed/failed |
| final_result | TEXT | Final output |
| created_at | TIMESTAMPTZ | Creation time |
| updated_at | TIMESTAMPTZ | Last update |

### `agent_messages`
| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| run_id | UUID FK | Reference to agent_runs |
| agent_name | VARCHAR | Agent that sent message |
| role | ENUM | system/agent/tool/user |
| content | TEXT | Message content |
| metadata_json | JSONB | Additional metadata |

### `tool_calls`
| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| run_id | UUID FK | Reference to agent_runs |
| agent_name | VARCHAR | Agent that called tool |
| tool_name | VARCHAR | Tool invoked |
| input_params | JSONB | Input parameters |
| output_result | TEXT | Tool output |
| error_message | TEXT | Error if any |
| duration_ms | VARCHAR | Execution time |

### `final_results`
| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| run_id | UUID FK | Reference to agent_runs |
| section_title | VARCHAR | Section heading |
| content | TEXT | Section content |

## Configuration

All configuration via environment variables (see `.env.example`):

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | `openai` | LLM backend: openai, groq, together |
| `OPENAI_API_KEY` | - | OpenAI API key |
| `GROQ_API_KEY` | - | Groq API key |
| `DATABASE_URL` | postgresql+asyncpg://... | Async PostgreSQL connection |
| `REDIS_URL` | redis://localhost:6379/0 | Redis connection |
| `GROQ_MODEL` | `qwen/qwen3-32b` | Model name for Groq (must support `bind_tools`) |
| `TAVILY_API_KEY` | - | Web search API key (optional) |
| `WEATHER_API_KEY` | - | Weather API key (optional) |

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Environment configuration
│   │   ├── api/
│   │   │   ├── routes.py        # REST endpoints
│   │   │   └── websocket.py     # WebSocket handler
│   │   ├── agents/
│   │   │   ├── orchestrator.py  # LangGraph workflow
│   │   │   ├── planner.py       # Planner agent
│   │   │   ├── researcher.py    # Researcher agent
│   │   │   ├── analyst.py       # Analyst agent
│   │   │   ├── writer.py        # Writer agent
│   │   │   └── llm_setup.py     # LLM provider factory
│   │   ├── tools/
│   │   │   ├── web_search.py    # Web search tool
│   │   │   ├── calculator.py    # Calculator tool
│   │   │   ├── weather.py       # Weather tool
│   │   │   └── file_io.py       # File read/write tools
│   │   ├── models/
│   │   │   ├── database.py      # SQLAlchemy async engine
│   │   │   ├── schema.py        # ORM models
│   │   │   └── state.py         # Agent state TypedDict
│   │   └── tasks/
│   │       └── celery_app.py    # Celery async worker
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── public/index.html
│   ├── src/
│   │   ├── App.js               # Main layout
│   │   ├── index.js             # Entry point
│   │   ├── store/agentStore.js  # Zustand state
│   │   ├── components/
│   │   │   ├── QueryInput.js    # Task input form
│   │   │   ├── AgentVisualizer.js # Agent pipeline UI
│   │   │   ├── ToolCallLog.js   # Tool call history
│   │   │   └── FinalResult.js   # Result display
│   │   └── styles/App.css
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## Testing

### Health Check

```bash
curl http://localhost:8000/health
# Expected: {"status": "healthy", "database": "connected", ...}
```

### Submit a Task via API

```bash
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"task": "What is the population of Tokyo?"}'

# Returns a run_id, e.g.:
# {"run_id": "abc123-...", "status": "pending"}
```

### Check Task Status

```bash
# Replace <run_id> with the UUID from above
curl http://localhost:8000/api/tasks/<run_id>

# When complete, "status" will be "completed"
# and "final_result" will contain the final output
```

### List Recent Tasks

```bash
curl http://localhost:8000/api/tasks
```

### Retry a Failed Task

```bash
curl -X POST http://localhost:8000/api/tasks/<run_id>/retry
```

### Example Test Queries

| Query | What it tests |
|-------|---------------|
| `"What is the population of Tokyo?"` | Basic single-question pipeline |
| `"Compare the populations of Tokyo and New York and calculate the difference"` | Multi-step research + calculator |
| `"Research the latest climate change data for 2025 and write a summary report"` | Research-heavy task |
| `"What is 144 * 37 + 25?"` | Calculator-only test |
| `"Get the weather in London"` | Weather tool test |

### Watch Live via WebSocket

Using a tool like [websocat](https://github.com/vi/websocat) or wscat:

```bash
npx wscat -c ws://localhost:8000/ws/<run_id>
```

You'll see real-time events as each agent works:
```
{"type": "agent_start", "agent": "Planner", ...}
{"type": "agent_complete", "agent": "Planner", ...}
{"type": "agent_start", "agent": "Researcher", ...}
{"type": "agent_complete", "agent": "Writer", ...}
{"type": "workflow_complete", ...}
```

## Troubleshooting

### Known Issues & Fixes

| Symptom | Cause | Fix |
|---------|-------|-----|
| `ModuleNotFoundError: No module named 'together'` | Together SDK not installed | Already fixed — import is lazily wrapped in try/except in `llm_setup.py` |
| `TypeError: BaseModel.__init_subclass__() got unexpected keyword argument 'safe_globals'` | Pydantic v2 dropped `safe_globals`/`safe_locals` | Already fixed in `calculator.py` — converted to `ClassVar` annotations |
| `error: 'tool_use_failed'. Models that don't support function calling...` | Using a Groq model without `bind_tools` support | Switch to `qwen/qwen3-32b` (set `GROQ_MODEL` in `.env`) |
| `Expected ToolMessage, got AIMessage` | Tool results sent with wrong message role | Already fixed in `researcher.py` / `analyst.py` — uses `ToolMessage` now |
| `HTTP 413 Payload Too Large` | Plan text exceeds Groq's 4096-char context for tool schemas | Already fixed in `planner.py` — plan truncated to 2000 chars |
| `HTTP 202 from html.duckduckgo.com` | DuckDuckGo HTML endpoint returns 202 | Already fixed in `web_search.py` — switched to `lite.duckduckgo.com/lite` |
| `OSError: [Errno 98] Address already in use` | Port conflict from previous run | `docker compose down` then restart |
| `429 Too Many Requests` | Groq free tier rate limit (~30 req/min) | Auto-retried by LangChain; wait ~30s and retry |
| Task stuck in `running` | Celery worker not started or crashed | `docker compose restart celery_worker` |
| Frontend shows blank page | Backend not ready or API unreachable | Check `docker compose logs backend` for errors |

### After Code Changes

| Change type | Action |
|-------------|--------|
| `.py` file in `backend/app/` | No action needed — volume mount + `--reload` picks it up live |
| `requirements.txt` | `docker compose build backend celery_worker && docker compose up -d` |
| `.env` file | `docker compose up -d` (restarts services with new env vars) |
| Frontend code | No action needed — React dev server hot-reloads |
| Celery worker code | `docker compose restart celery_worker` (no auto-reload) |
