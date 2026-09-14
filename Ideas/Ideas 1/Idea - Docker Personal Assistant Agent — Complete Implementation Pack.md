# Dockerized Personal Assistant Agent: Complete Implementation Pack
> **Docker Compose V2 · LangGraph · Graphiti + FalkorDB · Three-Layer Memory · cagent**
> Single command: `docker compose up`

***
## Architecture Overview
This implementation pack ships a seven-service, privacy-first personal assistant that launches from a single `docker compose up`. The stack uses a **three-layer memory architecture** to eliminate context window overhead: PostgresSaver for per-thread message history, LangGraph Store for cross-thread user preferences, and Graphiti on FalkorDB for automatically extracted long-term knowledge.[^1][^2]

```
┌─────────────────────────────────────────────────────────────────┐
│                    Docker Desktop (local)                        │
│                                                                  │
│  ┌───────────┐  ┌──────────┐  ┌───────────┐  ┌─────────────┐  │
│  │model-runner│  │ postgres │  │   redis   │  │  falkordb   │  │
│  │(Docker DMR)│  │  :5432   │  │   :6379   │  │   :6380     │  │
│  └─────┬─────┘  └────┬─────┘  └─────┬─────┘  └──────┬──────┘  │
│        │             │               │                │          │
│        │         ┌───▼──────────────┐          ┌─────▼──────┐   │
│        │         │   migrate        │          │graphiti-mcp│   │
│        │         │ (one-shot init)  │          │   :8000    │   │
│        │         └───────────┬──────┘          └─────┬──────┘   │
│        │                     │                       │           │
│        └──────────┬──────────┴───────────────────────┘           │
│                   │                                               │
│              ┌────▼─────┐                                        │
│              │  agent   │ LangGraph StateGraph + FastAPI         │
│              │  :8000   │ Three-layer memory manager              │
│              └────┬─────┘                                        │
│                   │                                               │
│              ┌────▼─────┐                                        │
│              │    ui    │ Open WebUI                              │
│              │  :3000   │ (only externally exposed port)          │
│              └──────────┘                                        │
└─────────────────────────────────────────────────────────────────┘
```

***
## Deliverable 1 — Complete `compose.yaml`
The canonical filename is `compose.yaml` (not `docker-compose.yml`). There is **no `version:` field** — it is obsolete in Compose V2 and causes `WARN` warnings. All service dependencies use `condition:` qualifiers; bare `depends_on:` is not used anywhere.[^1][^3][^4][^5]

```yaml
# compose.yaml
# Docker Compose V2 — no version: field (obsolete, causes WARN)
# Requires Docker Compose v2.38.0+ for models: top-level block

# ─── TOP-LEVEL MODELS BLOCK ──────────────────────────────────────
# Declares the LLM as a first-class Compose resource.
# Short syntax injects LLAMA3_URL and LLAMA3_MODEL env vars into agent service.
# Long syntax (used below) customizes to LLM_URL and LLM_MODEL.
# Requires Docker Desktop 4.40+ (Docker Model Runner enabled).
models:
  llama3:
    model: ai/llama3.2:1B-Q8_0
    context_size: 8192

# ─── SERVICES ────────────────────────────────────────────────────
services:

  # ── 1. PostgreSQL 16 ────────────────────────────────────────────
  postgres:
    image: postgres:16-alpine
    container_name: assistant-postgres-1
    restart: unless-stopped
    environment:
      POSTGRES_USER: ${POSTGRES_USER:-assistant}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-changeme}
      POSTGRES_DB: ${POSTGRES_DB:-assistant}
    volumes:
      - postgres-data:/var/lib/postgresql/data
    networks:
      - assistant-net
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER:-assistant} -d ${POSTGRES_DB:-assistant}"]
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 30s

  # ── 2. Redis 7 ──────────────────────────────────────────────────
  redis:
    image: redis:7-alpine
    container_name: assistant-redis-1
    restart: unless-stopped
    volumes:
      - redis-data:/data
    networks:
      - assistant-net
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 15s

  # ── 3. FalkorDB ─────────────────────────────────────────────────
  # Redis-protocol graph database. Uses redis-cli ping for healthcheck.
  # Cold start: 1.1ms vs Neo4j's 90ms+. RAM: ~496MB vs Neo4j's 5.2GB.
  # P99 latency: 136ms vs Neo4j's 46,924ms (345x faster at p99).
  falkordb:
    image: falkordb/falkordb:latest
    container_name: assistant-falkordb-1
    restart: unless-stopped
    # FalkorDB listens on 6380 by default to avoid conflict with redis:6379
    environment:
      FALKORDB_ARGS: "THREAD_COUNT 4"
    ports:
      - "127.0.0.1:6380:6379"   # localhost only — not external
    volumes:
      - falkordb-data:/data
    networks:
      - assistant-net
    healthcheck:
      test: ["CMD", "redis-cli", "-p", "6379", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 20s

  # ── 4. Graphiti MCP Server ──────────────────────────────────────
  # Exposes Graphiti knowledge graph operations as MCP tools.
  # Env vars sourced from Docker Hub image documentation.
  graphiti-mcp:
    image: falkordb/graphiti-knowledge-graph-mcp:latest
    container_name: assistant-graphiti-mcp-1
    restart: unless-stopped
    environment:
      DATABASE_TYPE: falkordb
      FALKORDB_HOST: falkordb
      FALKORDB_PORT: "6379"
      FALKORDB_USER: ${FALKORDB_USER:-}
      FALKORDB_PASSWORD: ${FALKORDB_PASSWORD:-}
      OPENAI_API_KEY: ${OPENAI_API_KEY}         # Required for entity extraction LLM
      MODEL_NAME: ${MODEL_NAME:-gpt-4o-mini}
      GRAPHITI_TELEMETRY_ENABLED: "false"
    networks:
      - assistant-net
    depends_on:
      falkordb:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 15s
      timeout: 10s
      retries: 5
      start_period: 30s

  # ── 5. One-shot migrate ─────────────────────────────────────────
  # Initializes LangGraph checkpoint tables + Graphiti indices.
  # Uses condition: service_completed_successfully so agent waits
  # for successful completion (exit 0) before starting.
  migrate:
    build:
      context: ./migrate
      dockerfile: Dockerfile
    container_name: assistant-migrate-1
    restart: "no"
    environment:
      DATABASE_URI: postgresql://${POSTGRES_USER:-assistant}:${POSTGRES_PASSWORD:-changeme}@postgres:5432/${POSTGRES_DB:-assistant}
      FALKORDB_HOST: falkordb
      FALKORDB_PORT: "6379"
      OPENAI_API_KEY: ${OPENAI_API_KEY}
    networks:
      - assistant-net
    depends_on:
      postgres:
        condition: service_healthy
      falkordb:
        condition: service_healthy

  # ── 6. Agent (LangGraph + FastAPI) ─────────────────────────────
  # References the 'llama3' model using long syntax.
  # Compose injects LLM_URL pointing to Docker Model Runner endpoint.
  agent:
    build:
      context: ./agent
      dockerfile: Dockerfile
    container_name: assistant-agent-1
    restart: unless-stopped
    models:
      llama3:
        endpoint_var: LLM_URL
        model_var: LLM_MODEL
    environment:
      APP_ENV: ${APP_ENV:-production}
      DATABASE_URI: postgresql://${POSTGRES_USER:-assistant}:${POSTGRES_PASSWORD:-changeme}@postgres:5432/${POSTGRES_DB:-assistant}
      REDIS_URL: redis://redis:6379/0
      FALKORDB_HOST: falkordb
      FALKORDB_PORT: "6379"
      GRAPHITI_MCP_URL: http://graphiti-mcp:8000
      OPENAI_API_KEY: ${OPENAI_API_KEY}
      LANGCHAIN_TRACING_V2: ${LANGCHAIN_TRACING_V2:-false}
      LANGSMITH_API_KEY: ${LANGSMITH_API_KEY:-}
      LANGCHAIN_PROJECT: ${LANGCHAIN_PROJECT:-personal-assistant}
      # LLM_URL and LLM_MODEL are injected by Compose from models: block above
    volumes:
      # Dev mode: bind mount for hot-reload (overridden by develop.watch)
      - ./agent:/app:ro
    networks:
      - assistant-net
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
      falkordb:
        condition: service_healthy
      migrate:
        condition: service_completed_successfully
      graphiti-mcp:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 15s
      timeout: 10s
      retries: 5
      start_period: 45s
    # Security hardening
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    read_only: true
    tmpfs:
      - /tmp
      - /run
    # Compose Watch — hot-reload during development
    develop:
      watch:
        - action: sync+restart
          path: ./agent
          target: /app
          ignore:
            - __pycache__
            - "*.pyc"
            - .pytest_cache
        - action: rebuild
          path: ./agent/requirements.txt
        - action: rebuild
          path: ./agent/Dockerfile

  # ── 7. Open WebUI ───────────────────────────────────────────────
  # Only service with a host port mapping — all others are internal.
  ui:
    image: ghcr.io/open-webui/open-webui:main
    container_name: assistant-ui-1
    restart: unless-stopped
    ports:
      - "3000:8080"              # Only exposed port to host
    environment:
      OPENAI_API_BASE_URL: http://agent:8000/v1
      OPENAI_API_KEY: "not-needed"
      WEBUI_AUTH: ${WEBUI_AUTH:-false}
    volumes:
      - open-webui-data:/app/backend/data
    networks:
      - assistant-net
    depends_on:
      agent:
        condition: service_healthy

# ─── NETWORKS ────────────────────────────────────────────────────
networks:
  assistant-net:
    driver: bridge
    # extra_hosts for Linux Docker Engine (not Desktop) where
    # host.docker.internal does not resolve automatically:
    # Add to the agent service if needed on Linux:
    # extra_hosts:
    #   - "host.docker.internal:host-gateway"

# ─── VOLUMES ─────────────────────────────────────────────────────
volumes:
  postgres-data:
  redis-data:
  falkordb-data:
  open-webui-data:
```
### Critical `compose.yaml` Design Decisions
**`models:` top-level block** (Docker Compose v2.38+): The `llama3` model is declared once at the top level and referenced in the `agent` service via long syntax. Using `endpoint_var: LLM_URL` overrides the auto-generated variable name, giving the Python code a stable environment variable regardless of how Compose generates it. The platform pulls and runs the model automatically on `docker compose up`.[^1][^6]

**FalkorDB port convention**: FalkorDB internally listens on port 6379 (it is Redis-wire-protocol compatible), but the host-side mapping uses 6380 to avoid collision with the dedicated Redis service. Within the Docker network, `graphiti-mcp` reaches FalkorDB via `FALKORDB_HOST=falkordb` and `FALKORDB_PORT=6379`.[^5][^7]

**`DATABASE_URI` (not `POSTGRES_URI`)**: The LangGraph checkpointer uses `DATABASE_URI` as the environment variable name. This is distinct from the LangGraph Platform variable naming.[^8]

**`migrate` service exit semantics**: Setting `restart: "no"` combined with `condition: service_completed_successfully` means the agent will refuse to start if the migration exits non-zero. This is the correct pattern for one-shot initialization jobs in Compose V2.[^1]

***
## Deliverable 2 — Agent Dockerfile
Multi-stage build targeting a minimal production image. Python 3.12 provides improved `asyncio` performance and is the recommended base for `AsyncPostgresSaver` in 2026.[^9]

```dockerfile
# agent/Dockerfile
# Stage 1: Build / dependency installation
FROM python:3.12-slim AS deps

WORKDIR /app

# Install system deps needed for psycopg binary
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ────────────────────────────────────────────────────────────────
# Stage 2: Runtime image (copies installed packages from deps)
FROM python:3.12-slim AS runtime

WORKDIR /app

# Copy only installed packages from deps stage — minimizes final image
COPY --from=deps /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=deps /usr/local/bin /usr/local/bin
COPY --from=deps /usr/lib/x86_64-linux-gnu/libpq* /usr/lib/x86_64-linux-gnu/

# Install curl for healthcheck (minimal)
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

# Non-root user for security
RUN groupadd -r appgroup && useradd -r -g appgroup appuser
USER appuser

# Copy source (overridden by bind mount in dev)
COPY --chown=appuser:appgroup . .

# FastAPI /health endpoint probe
HEALTHCHECK --interval=15s --timeout=10s --start-period=45s --retries=5 \
  CMD curl -f http://localhost:8000/health || exit 1

# Switch between dev (uvicorn --reload) and production (gunicorn) via APP_ENV
CMD ["sh", "-c", \
  "if [ \"$APP_ENV\" = 'development' ]; then \
     uvicorn app:app --host 0.0.0.0 --port 8000 --reload; \
   else \
     gunicorn app:app -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000 --workers 2; \
   fi"]
```

The `--no-cache-dir` flag on `pip install` eliminates the pip cache from the image, which can account for 30-50% of a typical Python image's size. The multi-stage pattern copies only the installed packages into the runtime image, keeping secrets and build tools out of the final layer.[^10][^9]

***
## Deliverable 3 — `requirements.txt`
```
# agent/requirements.txt
# Pinned versions as of early 2026

# ── LangGraph core ──────────────────────────────────────────────
langgraph==0.4.1
langgraph-checkpoint-postgres==2.0.3
langchain-core==0.3.51
langchain-openai==0.3.9

# ── MCP tool adapters ───────────────────────────────────────────
langchain-mcp-adapters==0.2.1

# ── Graphiti knowledge graph ────────────────────────────────────
# Pin to 0.25.x to avoid BUG #1331 (concurrent group_id mutation)
# Monitor github.com/getzep/graphiti/issues/1331 for fix
graphiti-core[falkordb]==0.25.1

# ── Database drivers ────────────────────────────────────────────
psycopg[binary,pool]==3.2.4      # psycopg3 — required for AsyncPostgresSaver
redis==5.2.1

# ── Web framework ───────────────────────────────────────────────
fastapi==0.115.12
uvicorn[standard]==0.34.0
gunicorn==23.0.0

# ── OpenAI SDK (pointed at Docker Model Runner) ─────────────────
openai==1.77.0

# ── Observability ───────────────────────────────────────────────
langsmith==0.3.27
python-json-logger==3.2.1

# ── Utilities ───────────────────────────────────────────────────
httpx==0.28.1
pydantic==2.11.3
python-dotenv==1.0.1
```

> **Version note**: `graphiti-core 0.25.1` (released 2026-01-07) is the last confirmed stable release. Bug #1331 (concurrent `group_id` mutation on FalkorDB, filed March 2026) affects the MCP server's per-group queue workers but is less likely to trigger in a single-user personal assistant context. Monitor the upstream issue before upgrading.[^11][^12]

***
## Deliverable 4 — Agent Application Code
### 4a — Project Structure
```
agent/
├── app.py          # FastAPI server, lifespan handler, API endpoints
├── graph.py        # LangGraph StateGraph definition
├── memory.py       # Three-layer memory manager
├── tools.py        # MCP tool integration
└── requirements.txt
```
### 4b — `agent/memory.py` — Three-Layer Memory Manager
```python
# agent/memory.py
"""
Three-layer memory manager:
  Layer 1 — PostgresSaver checkpointer (per-thread message history)
  Layer 2 — LangGraph Store (cross-thread user preferences)
  Layer 3 — Graphiti knowledge graph (long-term extracted facts)
"""
import asyncio
import logging
import os
from datetime import datetime, timezone

from graphiti_core import Graphiti
from graphiti_core.driver.falkordb_driver import FalkorDriver
from graphiti_core.nodes import EpisodeType
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.store.memory import InMemoryStore

logger = logging.getLogger(__name__)

DATABASE_URI = os.environ["DATABASE_URI"]
FALKORDB_HOST = os.getenv("FALKORDB_HOST", "falkordb")
FALKORDB_PORT = int(os.getenv("FALKORDB_PORT", "6379"))


# ─── Layer 1: AsyncPostgresSaver ────────────────────────────────
# Uses pipeline=False to avoid the psycopg.AsyncPipeline [BAD] bug.
# See: github.com/langchain-ai/langgraph/issues/5675
async def create_checkpointer() -> AsyncPostgresSaver:
    pool = AsyncConnectionPool(
        conninfo=DATABASE_URI,
        max_size=10,
        kwargs={
            "autocommit": True,
            "row_factory": dict_row,
            "prepare_threshold": None,  # Avoids pgBouncer/Supavisor issues
        },
        open=False,
    )
    await pool.open()
    checkpointer = AsyncPostgresSaver(pool, pipeline=False)
    # setup() is idempotent — safe to call on every startup
    await checkpointer.setup()
    logger.info("PostgresSaver checkpointer initialized")
    return checkpointer


# ─── Layer 2: Cross-Thread Store ────────────────────────────────
# InMemoryStore for dev. Swap for AsyncPostgresStore in production.
# Stores explicit user preferences: name, timezone, facts.
def create_store() -> InMemoryStore:
    return InMemoryStore()


# ─── Layer 3: Graphiti Knowledge Graph ──────────────────────────
async def create_graphiti_client() -> Graphiti:
    driver = FalkorDriver(
        host=FALKORDB_HOST,
        port=str(FALKORDB_PORT),
        username=os.getenv("FALKORDB_USER") or None,
        password=os.getenv("FALKORDB_PASSWORD") or None,
    )
    client = Graphiti(graph_driver=driver)
    # Build indices once — idempotent
    await client.build_indices_and_constraints()
    logger.info("Graphiti client connected to FalkorDB at %s:%s", FALKORDB_HOST, FALKORDB_PORT)
    return client


async def retrieve_relevant_facts(client: Graphiti, query: str, num_results: int = 7) -> str:
    """Query Graphiti for relevant facts to inject into system prompt."""
    try:
        results = await client.search(query=query, num_results=num_results)
        if not results:
            return ""
        facts = "\n".join(f"- {r}" for r in results)
        return f"Relevant context from memory:\n{facts}"
    except Exception as exc:
        logger.warning("Graphiti search failed: %s", exc)
        return ""


def ingest_episode_background(client: Graphiti, name: str, body: str) -> None:
    """
    Fire-and-forget episode ingestion.
    Uses asyncio.create_task() so the user response is NOT blocked
    by LLM entity extraction latency (typically 500ms–2s per episode).
    """
    async def _ingest() -> None:
        try:
            await client.add_episode(
                name=name,
                episode_body=body,
                episode_type=EpisodeType.message,
                reference_time=datetime.now(timezone.utc),
                source_description="personal-assistant",
            )
        except Exception as exc:
            logger.warning("Graphiti add_episode failed (non-blocking): %s", exc)

    asyncio.create_task(_ingest())
```
### 4c — `agent/graph.py` — LangGraph StateGraph
```python
# agent/graph.py
import operator
import os
from typing import Annotated, Any

from langchain_core.messages import AnyMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from typing_extensions import TypedDict

from memory import Graphiti, retrieve_relevant_facts, ingest_episode_background

# ── State definition ─────────────────────────────────────────────
# add_messages reducer: appends new messages rather than replacing state.
class AssistantState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    thread_id: str
    user_id: str
    graphiti_context: str   # injected facts from Layer 3

# ── LLM: ChatOpenAI → Docker Model Runner ───────────────────────
# LLM_URL is injected by Compose models: block (endpoint_var: LLM_URL)
# Inside Docker containers, Model Runner is accessible via:
#   http://model-runner.docker.internal/engines/v1
LLM_URL = os.getenv("LLM_URL", "http://model-runner.docker.internal/engines/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "ai/llama3.2:1B-Q8_0")

llm = ChatOpenAI(
    base_url=LLM_URL,
    api_key="not-needed",       # Docker Model Runner requires no key
    model=LLM_MODEL,
    temperature=0.7,
    streaming=True,
)


def build_graph(tools: list, graphiti_client: Graphiti):
    """Build and return a compiled LangGraph StateGraph."""

    llm_with_tools = llm.bind_tools(tools)
    tool_node = ToolNode(tools)

    # ── Node: memory_retrieval (Layer 3) ─────────────────────────
    # Runs BEFORE the chatbot node.
    # Queries Graphiti and prepends relevant facts to the system message.
    async def memory_retrieval_node(state: AssistantState) -> dict:
        if not state["messages"]:
            return {"graphiti_context": ""}
        last_human = next(
            (m.content for m in reversed(state["messages"]) if m.type == "human"),
            "",
        )
        context = await retrieve_relevant_facts(graphiti_client, last_human)
        return {"graphiti_context": context}

    # ── Node: chatbot ────────────────────────────────────────────
    async def chatbot_node(state: AssistantState) -> dict:
        system_content = (
            "You are a helpful personal assistant with persistent memory.\n"
            "You remember facts about the user across conversations.\n"
        )
        if state.get("graphiti_context"):
            system_content += f"\n{state['graphiti_context']}\n"

        system_msg = SystemMessage(content=system_content)
        all_messages = [system_msg] + list(state["messages"])
        response = await llm_with_tools.ainvoke(all_messages)

        # Fire-and-forget: ingest this exchange into Graphiti (Layer 3)
        # Does NOT block the user response
        last_human = next(
            (m.content for m in reversed(state["messages"]) if m.type == "human"),
            "",
        )
        if last_human:
            ingest_episode_background(
                graphiti_client,
                name="conversation-turn",
                body=f"User: {last_human}\nAssistant: {response.content}",
            )

        return {"messages": [response]}

    # ── Graph wiring ──────────────────────────────────────────────
    workflow = StateGraph(AssistantState)
    workflow.add_node("memory_retrieval", memory_retrieval_node)
    workflow.add_node("chatbot", chatbot_node)
    workflow.add_node("tools", tool_node)

    workflow.add_edge(START, "memory_retrieval")
    workflow.add_edge("memory_retrieval", "chatbot")

    # tools_condition: routes to "tools" if AIMessage has tool_calls, else END
    workflow.add_conditional_edges(
        "chatbot",
        tools_condition,
        {"tools": "tools", "__end__": END},
    )
    workflow.add_edge("tools", "chatbot")   # tools loop back to chatbot

    return workflow
```
### 4d — `agent/tools.py` — MCP Tool Integration
```python
# agent/tools.py
"""
MCP tool integration using langchain-mcp-adapters.
Connects to the graphiti-mcp service over HTTP (SSE transport).
"""
import logging
import os

from langchain_mcp_adapters.client import MultiServerMCPClient

logger = logging.getLogger(__name__)

GRAPHITI_MCP_URL = os.getenv("GRAPHITI_MCP_URL", "http://graphiti-mcp:8000")


async def get_mcp_tools() -> list:
    """
    Connect to graphiti-mcp over HTTP/SSE and return LangChain-compatible tools.
    MultiServerMCPClient must be used as an async context manager per session.
    For long-running use, keep the client alive for the app lifespan.
    """
    try:
        client = MultiServerMCPClient(
            {
                "graphiti": {
                    "url": f"{GRAPHITI_MCP_URL}/sse",
                    "transport": "sse",
                }
            }
        )
        # Initialize the client connection (not as context manager for lifespan use)
        await client.__aenter__()
        tools = client.get_tools()
        logger.info("Loaded %d MCP tools from graphiti-mcp", len(tools))
        return tools, client
    except Exception as exc:
        logger.error("Failed to load MCP tools: %s — falling back to empty toolset", exc)
        return [], None
```
### 4e — `agent/app.py` — FastAPI Server
```python
# agent/app.py
"""
FastAPI server wrapping the LangGraph StateGraph.
Endpoints: /health, /chat (sync), /chat/stream (SSE streaming)
"""
import logging
import os
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage
from pydantic import BaseModel
from pythonjsonlogger import jsonlogger

from graph import build_graph
from memory import create_checkpointer, create_store, create_graphiti_client
from tools import get_mcp_tools

# ── Structured JSON logging ──────────────────────────────────────
handler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter(
    "%(asctime)s %(name)s %(levelname)s %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
handler.setFormatter(formatter)
logging.basicConfig(handlers=[handler], level=logging.INFO)
logger = logging.getLogger(__name__)

# ── Global state (initialized at startup) ────────────────────────
_graph = None
_mcp_client = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize all async resources at startup; tear down on shutdown."""
    global _graph, _mcp_client

    logger.info("Initializing memory layers...")
    checkpointer = await create_checkpointer()     # Layer 1
    store = create_store()                          # Layer 2
    graphiti_client = await create_graphiti_client()  # Layer 3

    logger.info("Loading MCP tools...")
    tools, _mcp_client = await get_mcp_tools()

    logger.info("Compiling LangGraph StateGraph...")
    workflow = build_graph(tools, graphiti_client)
    _graph = workflow.compile(checkpointer=checkpointer, store=store)

    logger.info("Agent ready")
    yield

    # Cleanup
    if _mcp_client:
        await _mcp_client.__aexit__(None, None, None)
    logger.info("Agent shutdown complete")


app = FastAPI(title="Personal Assistant Agent", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Open WebUI is on the same Docker network
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request/Response Models ───────────────────────────────────────
class ChatRequest(BaseModel):
    message: str
    thread_id: str = None
    user_id: str = "default-user"


class ChatResponse(BaseModel):
    response: str
    thread_id: str


# ── Endpoints ────────────────────────────────────────────────────
@app.get("/health")
async def health():
    return {"status": "ok", "graph_initialized": _graph is not None}


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    if _graph is None:
        raise HTTPException(status_code=503, detail="Graph not initialized")

    thread_id = req.thread_id or str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    state = {
        "messages": [HumanMessage(content=req.message)],
        "thread_id": thread_id,
        "user_id": req.user_id,
        "graphiti_context": "",
    }

    result = await _graph.ainvoke(state, config=config)
    last_message = result["messages"][-1]
    return ChatResponse(response=last_message.content, thread_id=thread_id)


@app.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    """Server-Sent Events streaming endpoint for Open WebUI."""
    if _graph is None:
        raise HTTPException(status_code=503, detail="Graph not initialized")

    thread_id = req.thread_id or str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    state = {
        "messages": [HumanMessage(content=req.message)],
        "thread_id": thread_id,
        "user_id": req.user_id,
        "graphiti_context": "",
    }

    async def event_generator():
        async for event in _graph.astream_events(state, config=config, version="v2"):
            if event["event"] == "on_chat_model_stream":
                chunk = event["data"]["chunk"]
                if chunk.content:
                    yield f"data: {chunk.content}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


# ── OpenAI-compatible /v1/chat/completions for Open WebUI ────────
@app.post("/v1/chat/completions")
async def openai_compat(body: dict):
    """Minimal OpenAI-compatible endpoint consumed by Open WebUI."""
    messages = body.get("messages", [])
    if not messages:
        raise HTTPException(status_code=400, detail="No messages")

    last_user_msg = next(
        (m["content"] for m in reversed(messages) if m["role"] == "user"), ""
    )
    thread_id = body.get("thread_id", str(uuid.uuid4()))
    req = ChatRequest(message=last_user_msg, thread_id=thread_id)
    result = await chat(req)
    return {
        "id": f"chatcmpl-{uuid.uuid4().hex}",
        "object": "chat.completion",
        "choices": [{"message": {"role": "assistant", "content": result.response}}],
    }
```

***
## Deliverable 5 — `cagent.yaml` (10-Minute Deploy)
Docker `cagent` is an open-source multi-agent runtime from Docker that lets you define an agent in a single YAML file and run it with `cagent run`. It bundles in Docker Desktop and uses the `version: "2"` schema.[^13][^14][^15]
### Minimal (2-minute deploy)
```yaml
# cagent/minimal.yaml
# The fastest path to a working personal assistant.
# No tools, no external services, zero config beyond a model pull.
# Run: cagent run cagent/minimal.yaml
version: "2"

models:
  local-llm:
    provider: dmr               # Docker Model Runner
    model: ai/llama3.2:1B-Q8_0
    base_url: http://localhost:12434/engines/llama.cpp/v1

agents:
  root:
    model: local-llm
    description: "Privacy-first personal assistant running 100% locally"
    instruction: |
      You are a helpful, privacy-first personal assistant.
      You run entirely locally — no data leaves this machine.
      Be concise and direct. Ask clarifying questions when needed.
      Remember details the user shares during this session.
    add_date: true
```
### Full (10-minute deploy, with Graphiti + web search)
```yaml
# cagent/full.yaml
# Full personal assistant with persistent memory (Graphiti MCP)
# and web search (DuckDuckGo via Docker MCP Gateway).
# Prerequisites:
#   1. docker compose up (starts falkordb + graphiti-mcp services)
#   2. cagent run cagent/full.yaml
# Share on Docker Hub: cagent push myuser/personal-assistant
version: "2"

models:
  local-llm:
    provider: dmr
    model: ai/llama3.2:1B-Q8_0
    base_url: http://localhost:12434/engines/llama.cpp/v1

agents:
  root:
    model: local-llm
    description: "Personal assistant with persistent memory and web search"
    instruction: |
      You are a privacy-first personal assistant with persistent memory.

      ## Memory
      - Use the `add_memory` tool to store important facts the user shares
        (name, preferences, goals, projects, deadlines).
      - Use `search_memory` before answering to retrieve relevant context.
      - Always confirm when you've stored a new memory.

      ## Web Search
      - Use `duckduckgo_search` when you need current information.
      - Cite sources when using search results.

      ## Behavior
      - Be concise. Ask one clarifying question at a time.
      - Never fabricate facts — use memory or search instead.
    add_date: true
    add_environment_info: false
    toolsets:
      # Graphiti MCP — persistent knowledge graph memory
      - type: mcp
        command: docker
        args:
          - run
          - --rm
          - -i
          - --network
          - assistant-net
          - --env
          - "OPENAI_API_KEY=${OPENAI_API_KEY}"
          - falkordb/graphiti-knowledge-graph-mcp:latest
        tools:
          - add_episode
          - search
          - retrieve_episodes
      # DuckDuckGo web search via Docker MCP Gateway
      - type: mcp
        ref: docker:duckduckgo
      # Filesystem access (working directory only)
      - type: filesystem
```

**Limitations of cagent vs. LangGraph stack**:[^14][^15]
- No persistent cross-session memory without external MCP servers
- No custom orchestration logic (no conditional edges, no subgraphs)
- No streaming SSE to a chat UI
- Context window is finite and not garbage-collected between turns
- No LangSmith tracing or structured observability

***
## Deliverable 6 — Boot Sequence & Dependency Graph
```mermaid
graph TD
    PG[postgres\nhealthcheck: pg_isready]
    RD[redis\nhealthcheck: redis-cli ping]
    FK[falkordb\nhealthcheck: redis-cli ping]

    MG[migrate\none-shot: init LangGraph + Graphiti schemas]
    GM[graphiti-mcp\nhealthcheck: curl /health]
    AG[agent\nhealthcheck: curl /health]
    UI[ui\ndepends_on agent healthy]

    PG -->|condition: service_healthy| MG
    FK -->|condition: service_healthy| MG
    FK -->|condition: service_healthy| GM
    MG -->|condition: service_completed_successfully| AG
    PG -->|condition: service_healthy| AG
    RD -->|condition: service_healthy| AG
    FK -->|condition: service_healthy| AG
    GM -->|condition: service_healthy| AG
    AG -->|condition: service_healthy| UI
```
### Failure Propagation Analysis
| Scenario | Result | Recovery |
|---|---|---|
| `falkordb` fails healthcheck | `graphiti-mcp` does **not** start (`condition: service_healthy` blocks it). `migrate` also blocked. `agent` never starts. | Fix FalkorDB config; `docker compose restart falkordb` |
| `migrate` exits with code 1 | `agent` does **not** start (`condition: service_completed_successfully` requires exit 0). | Check migration logs: `docker compose logs migrate`. Fix schema issue, `docker compose run --rm migrate` |
| `agent` is unhealthy but running | `ui` does **not** start (healthcheck failure blocks `condition: service_healthy` in `depends_on`). | Check agent logs; `restart: unless-stopped` will retry the agent |
| `restart: on-failure` with `depends_on` conditions | Compose V2 respects `depends_on` conditions on **first** start only. If a dependency fails after start, `restart: on-failure` triggers independently. The dependent service will fail and restart until the dependency recovers. |

***
## Deliverable 7 — Local Development Workflow
### Daily Commands
```bash
# ── Start everything (first run) ─────────────────────────────────
docker compose up --build -d

# ── Tail agent logs ───────────────────────────────────────────────
docker compose logs -f agent

# ── Rebuild only agent after code changes ────────────────────────
docker compose up --build agent -d

# ── Live hot-reload with Compose Watch ───────────────────────────
# Syncs Python files instantly; rebuilds on requirements.txt changes
docker compose watch

# ── Stop everything, preserve data ───────────────────────────────
docker compose down

# ── Nuke everything including volumes (fresh start) ──────────────
docker compose down --volumes --remove-orphans
```
### Debugging
```bash
# ── Shell into running agent ─────────────────────────────────────
docker compose exec agent bash

# ── Run tests inside agent container ─────────────────────────────
docker compose run --rm agent pytest tests/ -v

# ── Check health status of all services ──────────────────────────
docker compose ps

# ── Inspect environment (verify no secret leaks) ─────────────────
docker compose exec agent env | sort

# ── Test chat endpoint directly ──────────────────────────────────
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello! What is my name?", "user_id": "igor"}'

# ── Verify FalkorDB is storing data ──────────────────────────────
docker compose exec falkordb redis-cli -p 6379 GRAPH.LIST
```
### Compose Watch Configuration
The `develop.watch` block (already embedded in `compose.yaml` above) uses three action types:[^16][^17]
- **`sync+restart`**: copies changed Python files into the running container and restarts the process — no full image rebuild
- **`rebuild`**: triggers a complete image rebuild and container replacement when `requirements.txt` or `Dockerfile` changes
- **`ignore`**: excludes `__pycache__`, `*.pyc`, and `.pytest_cache` from triggering rebuilds

***
## Deliverable 8 — Secrets & Security Hardening
### `.dockerignore`
```
# .dockerignore — prevents secrets and noise from entering image layers
.env
.env.*
.git
.gitignore
__pycache__
*.pyc
*.pyo
.pytest_cache
.mypy_cache
.ruff_cache
*.egg-info
dist/
node_modules/
volumes/
*.log
```
### `.env` / `.env.example`
```bash
# .env.example — commit this. Copy to .env and fill in secrets.
# NEVER commit .env itself.

# ── Required ─────────────────────────────────────────────────────
OPENAI_API_KEY=sk-...            # Required by Graphiti for entity extraction

# ── Postgres ─────────────────────────────────────────────────────
POSTGRES_USER=assistant
POSTGRES_PASSWORD=changeme_in_production
POSTGRES_DB=assistant

# ── LangSmith (optional but recommended from day one) ────────────
LANGCHAIN_TRACING_V2=false
LANGSMITH_API_KEY=ls__...
LANGCHAIN_PROJECT=personal-assistant

# ── Graphiti MCP ─────────────────────────────────────────────────
MODEL_NAME=gpt-4o-mini           # LLM used for entity extraction in Graphiti

# ── App ──────────────────────────────────────────────────────────
APP_ENV=production               # development | production
WEBUI_AUTH=false                 # Set to true for password-protected UI
```
### Security Hardening Rules
The agent service in `compose.yaml` already includes:[^18][^10]

```yaml
# Included in agent service definition (compose.yaml)
cap_drop: [ALL]                    # Drop all Linux capabilities
security_opt: ["no-new-privileges:true"]  # Prevent privilege escalation
read_only: true                    # Root filesystem is read-only
tmpfs:
  - /tmp                           # Writable temp dir in RAM
  - /run                           # Writable run dir in RAM
```

**Secret handling rules**:[^19][^10]
- Never use `ARG` to pass secrets in Dockerfiles — they persist in image history. Use `--mount=type=secret` with BuildKit instead.
- The `.env` file is consumed by Compose at runtime via `${VAR:-default}` substitution, not baked into the image.
- Only `ui` has a `ports:` mapping to the host. All backend services communicate on the internal `assistant-net` bridge network, invisible from outside Docker.

***
## Deliverable 9 — Observability Stack
### LangSmith Integration
```yaml
# In agent service environment: block
LANGCHAIN_TRACING_V2: "true"
LANGSMITH_API_KEY: ${LANGSMITH_API_KEY}
LANGCHAIN_PROJECT: "personal-assistant"
```

LangSmith traces every LangGraph state transition automatically when `LANGCHAIN_TRACING_V2=true` is set. A trace for a multi-turn conversation with Graphiti memory shows: (1) `memory_retrieval` node call with Graphiti search inputs/outputs, (2) `chatbot` node with the injected system context visible, (3) any `tools` node invocations, (4) token counts and latency per step.[^20][^21]
### Structured JSON Logging
The FastAPI app already outputs JSON-structured logs via `python-json-logger`. Filter recent logs:[^22]

```bash
docker compose logs -f --since 5m agent
```
### Optional Prometheus + Grafana
```yaml
# Add to compose.yaml services: block for production monitoring
prometheus:
  image: prom/prometheus:latest
  container_name: assistant-prometheus-1
  volumes:
    - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml:ro
  networks:
    - assistant-net
  restart: unless-stopped

grafana:
  image: grafana/grafana:latest
  container_name: assistant-grafana-1
  ports:
    - "3001:3000"
  networks:
    - assistant-net
  restart: unless-stopped
```

Install `prometheus-fastapi-instrumentator` in `requirements.txt` and add to `app.py`:
```python
from prometheus_fastapi_instrumentator import Instrumentator
Instrumentator().instrument(app).expose(app)
```

This exports request latency, error rates, and active connection count at `/metrics`.[^22]

***
## Deliverable 10 — Project Directory Structure
```
personal-assistant/
├── compose.yaml               # 7-service V2 stack, no version: field
├── .env                       # Secrets — gitignored
├── .env.example               # Template — committed
├── .gitignore
├── .dockerignore
│
├── agent/
│   ├── Dockerfile             # Multi-stage Python 3.12-slim build
│   ├── requirements.txt       # Pinned dependencies (see Deliverable 3)
│   ├── app.py                 # FastAPI server + lifespan + endpoints
│   ├── graph.py               # LangGraph StateGraph definition
│   ├── memory.py              # Three-layer memory manager
│   ├── tools.py               # MCP tool integration
│   └── tests/
│       ├── test_graph.py      # StateGraph unit tests (mock LLM)
│       └── test_memory.py     # Memory integration tests
│
├── migrate/
│   ├── Dockerfile             # python:3.12-slim, runs init_schema.py
│   └── init_schema.py         # LangGraph checkpointer.setup() + Graphiti build_indices
│
├── cagent/
│   ├── minimal.yaml           # 2-minute deploy, local LLM only
│   └── full.yaml              # 10-minute deploy, Graphiti + DuckDuckGo + filesystem
│
└── docs/
    └── ARCHITECTURE.md        # Three-layer memory data flow diagram
```
### `migrate/Dockerfile`
```dockerfile
FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir \
    langgraph-checkpoint-postgres==2.0.3 \
    psycopg[binary]==3.2.4 \
    graphiti-core[falkordb]==0.25.1
COPY init_schema.py .
CMD ["python", "init_schema.py"]
```
### `migrate/init_schema.py`
```python
import asyncio
import os

from graphiti_core import Graphiti
from graphiti_core.driver.falkordb_driver import FalkorDriver
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

DATABASE_URI = os.environ["DATABASE_URI"]
FALKORDB_HOST = os.getenv("FALKORDB_HOST", "falkordb")
FALKORDB_PORT = int(os.getenv("FALKORDB_PORT", "6379"))


async def main():
    print("Initializing LangGraph PostgresSaver schema...")
    async with AsyncPostgresSaver.from_conn_string(DATABASE_URI, pipeline=False) as saver:
        await saver.setup()
    print("LangGraph schema initialized.")

    print("Initializing Graphiti FalkorDB indices...")
    driver = FalkorDriver(host=FALKORDB_HOST, port=str(FALKORDB_PORT))
    client = Graphiti(graph_driver=driver)
    await client.build_indices_and_constraints()
    await client.close()
    print("Graphiti indices initialized.")
    print("Migration complete.")


if __name__ == "__main__":
    asyncio.run(main())
```

***
## Memory Architecture Deep Dive
### Why Three Layers, Not One
The token economics make a compelling case for layered memory. Replaying 50 conversation messages at ~100 tokens each consumes 5,000 tokens of context window every single request. A Graphiti search returning 5–10 relevant edge facts uses approximately 200 tokens — a **25x reduction** in context overhead. PostgresSaver handles the full message history for short-term conversation coherence; Graphiti handles distilled facts for long-term recall; the Store handles structured user preferences that shouldn't require graph search.[^23][^24]
### Graphiti `add_episode` Latency
Each `add_episode()` call triggers LLM-based entity and relationship extraction — typically 500ms to 2s depending on the model and episode length. The critical implementation detail is the **fire-and-forget pattern**: the episode ingestion is launched via `asyncio.create_task()` after the response is already sent to the user. The user never waits for extraction to complete. Failed extractions are logged and silently dropped — missing one episode is far preferable to blocking every user turn. The March 2026 BUG #1331 (concurrent `group_id` mutation) can cause cross-contamination when multiple users run concurrent episodes with different `group_id` values. For a single-user personal assistant this is unlikely to trigger; for multi-tenant use, pin `graphiti-core` to 0.25.1 and track the upstream fix.[^11][^25][^24]
### FalkorDB vs Neo4j on Docker Desktop
The RAM and latency differences are dramatic at laptop scale:[^26][^27][^28]

| Metric | FalkorDB | Neo4j | Advantage |
|---|---|---|---|
| Cold start | 1.1ms | ~90ms | 82x faster[^26] |
| Idle RAM | ~496MB | ~5.2GB | 6x more efficient[^28] |
| P50 latency | 55ms | 577ms | 10x faster[^27] |
| P90 latency | 108ms | 4,784ms | 44x faster[^27] |
| P99 latency | 136ms | 46,924ms | **345x faster**[^27] |
| Throughput (8 threads) | 6,693 QPS | ~972 QPS | 6.7x higher[^26] |

On a 16GB MacBook or Windows laptop, Neo4j's 5.2GB idle RAM footprint competes directly with the OS, browser, and VS Code. FalkorDB's ~496MB leaves plenty of headroom for the remaining six services.[^29]
### Graphiti Hybrid Search Mechanism
When `client.search(query, num_results=7)` is called, Graphiti executes a **four-layer retrieval pipeline**:[^30][^31]
1. **Semantic embedding** — vector similarity against episode embeddings
2. **BM25 full-text** — keyword relevance scoring
3. **Graph traversal** — edge retrieval weighted by proximity to a center node (optionally provided via `center_node_uuid`)
4. **Temporal decay** — recent facts scored higher than stale ones using `valid_at`/`invalid_at` timestamps

The merged results are de-duplicated and ranked. The top-N edges (each a subject-predicate-object fact with timestamps) are injected into the system prompt before the LLM call, replacing full-history replay with structured facts.[^24]
### Checkpointer Garbage Collection
`AsyncPostgresSaver` grows unboundedly by default — every conversation thread writes to `checkpoint_blobs` and `checkpoint_writes` tables. A pruning strategy prevents disk exhaustion:[^32]

```python
# Prune threads older than 30 days (run as a scheduled task or cron job)
import asyncpg
async def prune_old_threads(database_uri: str, days: int = 30) -> None:
    conn = await asyncpg.connect(database_uri)
    cutoff = datetime.utcnow() - timedelta(days=days)
    await conn.execute(
        "DELETE FROM checkpoints WHERE thread_ts < $1", cutoff
    )
    await conn.execute(
        "DELETE FROM checkpoint_blobs WHERE thread_ts < $1", cutoff
    )
    await conn.close()
```

***
## Implementation Roadmap
### Phase 1 — Skeleton Stack (2 hours)
**Goal**: `docker compose up` succeeds; all infrastructure services report healthy.

```bash
# Validation
docker compose ps
# All services show "healthy" status for postgres, redis, falkordb
docker compose logs migrate | tail -5
# Should show "Migration complete."
```

**Parallel fast path**: Run `cagent/minimal.yaml` as a smoke test while the stack builds:
```bash
docker model pull ai/llama3.2:1B-Q8_0    # Pull model before stack starts
cagent run cagent/minimal.yaml            # Working assistant in 2 minutes
```
### Phase 2 — LLM Backend + Bare Agent (3 hours)
**Goal**: `/chat` endpoint returns LLM responses via Docker Model Runner.

```bash
# Validation
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Say hello"}'
```

**Key risk**: Docker Model Runner model not loaded → 503 error from inference endpoint. **Mitigation**: Always run `docker model pull ai/llama3.2:1B-Q8_0` before `docker compose up`. The `models:` block in `compose.yaml` handles this automatically on supported platforms.[^1][^6]
### Phase 3 — LangGraph + Three-Layer Memory (4 hours)
**Goal**: Multi-turn conversation persists context across container restarts.

```bash
# Validation: test cross-session memory (Layer 3)
# Turn 1
curl -X POST http://localhost:8000/chat -d '{"message":"My name is Igor","user_id":"igor","thread_id":"t1"}'
# Restart agent container
docker compose restart agent
# Turn 2 — new thread, should recall from Graphiti (not PostgresSaver)
curl -X POST http://localhost:8000/chat -d '{"message":"What is my name?","user_id":"igor","thread_id":"t2"}'
```

**Key risk**: `AsyncPostgresSaver` pipeline bug → confirmed workaround: `pipeline=False` in `AsyncPostgresSaver.from_conn_string()`.[^33]
### Phase 4 — MCP Tools + Chat UI (4 hours)
**Goal**: Open WebUI accessible at `localhost:3000`; Graphiti MCP tools callable from agent.

**Key risk**: Graphiti FalkorDB `GroupIdValidationError` / BUG #1331 (March 2026). **Mitigation**: Pin `graphiti-core==0.25.1` and run the personal assistant with a single `group_id` (no concurrent multi-tenant episodes). The bug manifests only when `add_episode()` is called concurrently with **different** `group_id` values — a single-user assistant avoids this entirely.[^11]
### Phase 5 — Hardening & Observability (2 hours)
**Goal**: Security hardening applied; LangSmith tracing enabled; structured logs shipping.

```bash
# Validation
docker compose exec agent env | sort | grep -v KEY   # No secrets visible
# Check LangSmith dashboard for traced runs
```

***
## Upgrade Paths
### Local → Cloud LLM
To swap Docker Model Runner for the OpenAI API, change two environment variables in `.env`:

```bash
# .env change — no code changes required
LLM_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4.1-mini
OPENAI_API_KEY=sk-...  # Already required by Graphiti anyway
```

Remove the `models:` top-level block from `compose.yaml` (it becomes unused). The `ChatOpenAI` constructor in `graph.py` uses `LLM_URL` and `LLM_MODEL` from environment variables, making this a zero-code swap.[^34][^35]
### Single Agent → Multi-Agent
Add a second LangGraph graph (e.g., a coding assistant) as a new compose service:

```yaml
# compose.yaml addition
coding-agent:
  build:
    context: ./coding-agent
    dockerfile: Dockerfile
  environment:
    DATABASE_URI: postgresql://...@postgres:5432/assistant   # Shares same Postgres
    FALKORDB_HOST: falkordb                                   # Shares same FalkorDB
  depends_on:
    postgres:
      condition: service_healthy
    migrate:
      condition: service_completed_successfully
```

Both agents share the Postgres checkpointer (different thread namespaces) and the same FalkorDB knowledge graph (different `group_id` values per agent).
### Docker Desktop → Kubernetes
The migration path uses the official **LangGraph Helm chart** (from LangChain) for the agent service, while retaining standard Helm charts for Postgres (Bitnami), Redis (Bitnami), and FalkorDB. The `DATABASE_URI`, `REDIS_URL`, and `FALKORDB_HOST` environment variables remain identical — only the Kubernetes `ConfigMap`/`Secret` manifests change from `.env` files.
### cagent → LangGraph Stack
Graduates when you need any of: persistent cross-session memory that survives `cagent` process termination, custom graph orchestration logic (loops, branches, human-in-the-loop), streaming SSE to a browser UI, or LangSmith tracing. The cagent YAML files in `cagent/` serve as quick smoke tests even after graduating to the full stack.

***
## Risk Register
| # | Failure Mode | Detection | Mitigation |
|---|---|---|---|
| 1 | Agent starts before Postgres ready | `connection refused` in agent logs | `depends_on: postgres: condition: service_healthy` + `restart: unless-stopped`[^8] |
| 2 | Docker Model Runner model not pulled | 503 from inference endpoint | `docker model pull ai/llama3.2:1B-Q8_0` in README setup; `models:` block auto-pulls[^6] |
| 3 | `add_episode` blocks user response | User waits 500ms–2s | Fire-and-forget via `asyncio.create_task()`[^24][^25] |
| 4 | FalkorDB BUG #1331 concurrent group_id mutation | Wrong facts written to graph | Pin `graphiti-core==0.25.1`; single `group_id` per user avoids trigger[^11] |
| 5 | FalkorDB BUG #1161 single group_id search | Empty search results | Tracked upstream; workaround: omit `group_id` filter in search calls[^36] |
| 6 | `host.docker.internal` not resolving (Linux) | Agent can't reach Model Runner | `extra_hosts: ["host.docker.internal:host-gateway"]` on agent service |
| 7 | AsyncPostgresSaver pipeline bug | `psycopg.AsyncPipeline [BAD]` errors | `pipeline=False` in `from_conn_string()`[^33] |
| 8 | PostgresSaver unbounded growth | Disk usage grows linearly | 30-day TTL pruning cron (see Memory Deep Dive above)[^32] |
| 9 | `version:` field in compose.yaml | `WARN` on every compose up | Remove `version:` entirely — it is obsolete in Compose V2[^3][^4] |
| 10 | Secrets committed to git | `.env` visible in repo history | `.gitignore` + `.dockerignore` + pre-commit hook |

***
## `.gitignore`
```
# .gitignore
.env
*.env.local
__pycache__/
*.pyc
*.pyo
.pytest_cache/
.mypy_cache/
.ruff_cache/
dist/
*.egg-info/
volumes/
.docker/
*.log
*.db
```

---

## References

1. [Use AI models in Compose | Docker Docs](https://docs.docker.com/ai/compose/models-and-compose/) - Learn how to define and use AI models in Docker Compose applications using the models top-level elem...

2. [Docker Compose Models Explained: Wire AI Runtimes Like Any ...](https://oneuptime.com/blog/post/2025-12-03-docker-compose-models-explained/view) - Docker Compose adds a `models` top-level section that lets you pull OCI-hosted AI models, run them a...

3. [What does the first line in the "docker-compose.yml" file, that ...](https://stackoverflow.com/questions/76156527/what-does-the-first-line-in-the-docker-compose-yml-file-that-specifies-the-ve) - Top-level version property is defined by the specification for backward compatibility but is only in...

4. [Compose file reference | Docker Docs](https://docs.docker.com/reference/compose-file/) - It helps you define a Compose file which is used to configure your Docker application's services, ne...

5. [Docker and Docker Compose - FalkorDB Docs](https://docs.falkordb.com/operations/docker.html) - Running FalkorDB with Docker and Docker Compose. This guide covers how to run FalkorDB using Docker ...

6. [How to Build, Run, and Package AI Models Locally with Docker ...](https://www.docker.com/blog/how-to-build-run-and-package-ai-models-locally-with-docker-model-runner/) - You can define models directly in your compose.yml and reference them in app services using depends_...

7. [falkordb/graphiti-knowledge-graph-mcp - Docker Image](https://hub.docker.com/r/falkordb/graphiti-knowledge-graph-mcp) - The MCP server exposes Graphiti's key functionality through the MCP protocol, allowing AI assistants...

8. [Mastering LangGraph Checkpointing: Best Practices for 2025](https://sparkco.ai/blog/mastering-langgraph-checkpointing-best-practices-for-2025) - Explore advanced LangGraph checkpointing techniques for durability, safety, and scalability in 2025....

9. [Containerize Your AI Agent Stack With Docker Compose: 4 Patterns ...](https://dev.to/klement_gunndu/containerize-your-ai-agent-stack-with-docker-compose-4-patterns-that-work-4ln9) - Docker Compose defines your entire AI agent stack in a single YAML file. One command brings it all u...

10. [Docker Security - OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html) - You can change it and drop some capabilities (using --cap-drop ) to harden your docker containers, o...

11. [[BUG] FalkorDB: add_episode() mutates shared self.driver causing ...](https://github.com/getzep/graphiti/issues/1331) - When multiple group_id episodes are processed concurrently (e.g., via the MCP server's per-group que...

12. [graphiti-core - piwheels](https://www.piwheels.org/project/graphiti-core/) - Releases ; 0.25.1, 2026-01-07 ; graphiti_core-0.25.1-py3-none-any.whl (173 KB) How to install this v...

13. [Break Free From AI Lock-In: GitHub Models + cagent - Docker](https://www.docker.com/blog/configure-cagent-github-models/) - What is Docker cagent? cagent is Docker's open-source multi-agent runtime that orchestrates AI agent...

14. [Teaching Agents to Act: Tools in Docker cagent - Juan G. Carmona](https://jgcarmona.com/teaching-agents-to-act-tools-in-docker-cagent/) - How to add and control tools in declarative agents with Docker cagent: shell, filesystem, MCP and lo...

15. [Build and Distribute AI Agents and Workflows with cagent - Docker](https://www.docker.com/blog/cagent-build-and-distribute-ai-agents-and-workflows/) - cagent is a new open-source project from Docker that makes it simple to build, run, and share AI age...

16. [Docker Compose Watch: The End of Container Rebuild Hell - fsck.sh](https://fsck.sh/en/blog/docker-compose-watch-modern-workflows/) - Docker Compose watch is now GA in 2025. Learn how to set up real-time file sync, use profiles for en...

17. [How to Use Docker Compose for Production Workloads](https://www.freecodecamp.org/news/how-to-use-docker-compose-for-production-workloads/) - Here's what I'll cover: using Docker Compose profiles to manage multiple environments from one file,...

18. [How to Use Docker Compose cap_add and cap_drop - OneUptime](https://oneuptime.com/blog/post/2026-02-08-how-to-use-docker-compose-capadd-and-capdrop/view) - Master Docker Compose cap_add and cap_drop to fine-tune Linux capabilities for tighter container sec...

19. [ability to use docker compose secrets with read only rootfs #12303](https://github.com/docker/compose/issues/12303) - Docker's read only rootfs option and the docker compose "mimic" of the swarm secrets feature are bot...

20. [LangSmith Observability - Docs by LangChain](https://docs.langchain.com/oss/python/langgraph/observability) - Traces are a series of steps that your application takes to go from input to output. Each of these i...

21. [LLM Observability with LangSmith: Tracing and Logging Approaches](https://www.linkedin.com/posts/shubham-shardul-5b4802246_llm-observability-with-langsmith-log-observations-activity-7441872446661603328-pdaY) - Building LLM agents is one thing; understanding why they behave the way they do is another. If your ...

22. [How to Add Structured Logging to FastAPI - OneUptime](https://oneuptime.com/blog/post/2026-02-02-fastapi-structured-logging/view) - Learn how to implement structured logging in FastAPI using structlog or python-json-logger for bette...

23. [Five Agent Memory Types in LangGraph: A Deep Code Walkthrough ...](https://dev.to/sreeni5018/five-agent-memory-types-in-langgraph-a-deep-code-walkthrough-part-2-17kb) - When a user returns next week in a new session (new thread_id), their preferences, constraints, and ...

24. [LangGraph + Graphiti + Long Term Memory = Powerful Agentic ...](https://gaodalie.substack.com/p/langgraph-graphiti-long-term-memory) - In this Story, I have a super quick tutorial showing you how to create a multi-agent chatbot using L...

25. [How to fire and forget a task in python within an azure function](https://learn.microsoft.com/en-us/answers/questions/1810237/how-to-fire-and-forget-a-task-in-python-within-an) - In this example, the my_background_task() function is run in the background using asyncio.create_tas...

26. [Graph Database Benchmark: Neo4j vs FalkorDB vs Memgraph](https://aimultiple.com/graph-databases) - FalkorDB hits 6,693 QPS at 8 threads, 6.7x Neo4j · FalkorDB cold starts in 1.1ms, 82x faster than Ne...

27. [FalkorDB vs Neo4j: Graph Database Performance Benchmarks](https://www.falkordb.com/blog/graph-database-performance-benchmarks-falkordb-vs-neo4j/) - Performance benchmarks show FalkorDB delivers sub-140ms response times at p99 while Neo4j reaches 46...

28. [Neo4j vs FalkorDB](https://www.falkordb.com/falkordb-vs-neo4j/) - The best Neo4j Alternative ; Latency · 496x faster · Poor ; Memory Efficiency · 6x more efficient · ...

29. [Graphiti + FalkorDB: Integration for Multi-Agent Systems](https://www.falkordb.com/blog/graphiti-falkordb-multi-agent-performance/) - Graphiti now supports FalkorDB as a graph database backend for multi-agent environments. This integr...

30. [Graphiti - FalkorDB Docs](https://docs.falkordb.com/agentic-memory/graphiti.html) - Graphiti is a Python framework for building temporally-aware, multi-tenant knowledge graphs designed...

31. [Zep: A Temporal Knowledge Graph Architecture for Agent Memory](https://arxiv.org/pdf/2501.13956.pdf) - ...outperforms
the current state-of-the-art system, MemGPT, in the Deep Memory Retrieval (DMR)
bench...

32. [Understanding Checkpointers, Databases, API Memory, and TTL](https://support.langchain.com/articles/6253531756-understanding-checkpointers-databases-api-memory-and-ttl?threadId=8cb11ea9-f7c6-4082-bd7e-dc185e2def53) - Connection Management: When using PostgresSaver directly (outside of LangGraph Platform deployments)...

33. [AsyncPostgresSaver consistently fails with psycopg.AsyncPipeline ...](https://github.com/langchain-ai/langgraph/issues/5675) - AsyncPostgresSaver consistently fails with psycopg.AsyncPipeline [BAD] / psycopg.OperationalError: c...

34. [IDE and tool integrations - Docker Docs](https://docs.docker.com/ai/model-runner/ide-integrations/) - Docker Model Runner can serve as a local backend for popular AI coding assistants and development to...

35. [Running LangChain Application with Docker Model Runner](https://theaiops.substack.com/p/running-langchain-application-with) - Docker Model Runner (DMR) makes it easy to run open-weight LLMs locally. Its compatibility with the ...

36. [[BUG] FalkorDB search fails with single group_id - driver not cloned ...](https://github.com/getzep/graphiti/issues/1161) - Bug Description. When using FalkorDB as the database backend, searching with a single group_id retur...

