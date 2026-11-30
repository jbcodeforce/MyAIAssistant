# [MyAIAssistant: Intelligent Todo and Knowledge Management](https://jbcodeforce.github.io/MyAIAssistant)

An intelligent personal productivity and knowledge management tool that integrates task management with a semantic knowledge base using LLM, GraphRAG.

[Read the documentation online](https://jbcodeforce.github.io/MyAIAssistant).

## Core Features

| Feature | Status | Description |
| ------- | ------ | ----------- |
| Kanban-style Todo Management | Completed | Todos categorized by Importance/Urgency (Eisenhower Matrix) |
| Organization Management | Completed | Track organizations with stakeholders, team, strategy |
| Project Management | Completed | Manage projects with status lifecycle (Draft, Active, On Hold, Completed, Cancelled) linked to organizations |
| Asset management | Completed | To list assets that you are developing and need recurring activities | 
| Task/Note Integration | Planned | Automatic linking of Todos to relevant knowledge artifacts |
| Meeting notes | completed | manage meeting notes linked to orgs |
| Set of agents | Under construction | Expose agents to do common work |

## Quick Start

### Option 1: One-line Install (No Clone Required)

```bash
curl -fsSL https://raw.githubusercontent.com/jbcodeforce/MyAIAssistant/main/install.sh | bash
```

This script:
- Checks for Docker or container cli and offers to install them if missing
- Downloads `docker-compose.yml` and creates a default `config.yaml`
- Sets up the installation in `~/myaiassistant` (override with `MYAIASSISTANT_DIR`)

After installation:
```bash
cd ~/myaiassistant
# non mac os > tahoe
docker compose up -d
# macos > tahoe
./start_assistant.sh
# Web UI: http://localhost:80
```

### Option 2: Clone and Run

```sh
git clone https://github.com/jbcodeforce/MyAIAssistant.git
cd MyAIAssistant
# non mac os or macos < tahoe
docker compose up -d
# macos >= tahoe
./start_assistant.sh
# Web UI: http://localhost:80
```

### For local development

* Only during development run backend and frontend using `uv` and `npm`.
    ```bash
    # Backend
    cd backend && uv sync && uv run uvicorn app.main:app --reload

    # Frontend
    cd frontend && npm install && npm run dev

    # Access points:
    # - User interface - Web Application main pages: http://localhost:3000
    # - Backend API: http://localhost:8000
    # - API Docs: http://localhost:8000/docs
    ```

* **Database file vs API:** Edits from the UI go to whatever URL is in `database_url` for the running backend (see `CONFIG_FILE`, `backend/app/config.yaml`, or `http://localhost:8000/debug/config`). If you inspect `workspaces/biz-db/data/biz-assistant.db` with SQLite, ensure the backend is actually configured with that file (for example `database_url: "sqlite+aiosqlite:///./data/biz-assistant.db"` in the workspace `config.yaml` used by `CONFIG_FILE`, with uvicorn started from that workspace so relative paths resolve). Otherwise the API may be writing to Postgres or another SQLite path and the file you open will look unchanged.

* **If `uv sync` is slow:** First run is often slow (dependency resolution and downloads). Subsequent runs use the lock file and are faster. To see where time goes, run `uv sync --verbose`. You can try: `uv upgrade` (use a recent uv); on fast networks `UV_CONCURRENT_DOWNLOADS=50 uv sync`; behind a proxy, lower concurrency or use a direct PyPI URL. On macOS, the first run after a cold start can be much slower than later runs.

* Build docker images:
    ```sh
    ./build.sh           # builds with :latest tag
    # or
    ./build.sh v1.0.0    # builds with :v1.0.0 tag
    ```

## Documentation

Full documentation available at [https://jeromeboyer.net/myaiassistant](https://jeromeboyer.net/myaiassistant)

## Technical Stack

| Layer | Technology |
| ----- | ---------- |
| Frontend | Vue.js 3 with Vite |
| Backend | Python FastAPI |
| Database | SQLite |
| Vector Store | ChromaDB |

## Project Structure

```
MyAIAssistant/
├── backend/        # FastAPI application
├── frontend/       # Vue.js application
├── agent_service/     # Agent framework on top of Agno
├── mcp_todos/     # mcp server on top of the ai-assistant services
├── docs/           # MkDocs documentation
├── worksapces     # content of database, notes and wiki
└── docker-compose.yml
```

## MCP server (agents)

The `mcp_todos` package exposes todo create/search/update/delete as MCP tools so agents (e.g. Claude Code, Pi) can manage todos in the backend.

**Run the MCP server** (backend must be running, e.g. `http://localhost:8000`):

```bash
cd mcp_todos && uv sync && uv run python -m mcp_todos
```

**Configuration**

- **MYAI_BACKEND_URL**: Backend base URL. Default: `http://localhost:8000`. Set this if the backend runs on another host or port.

**MCP client configuration**

Register the stdio server with your agent (portable definition, absolute path):

```bash
claude mcp add myai-todos -- uv run --directory /path/to/MyAIAssistant/mcp_todos python -m mcp_todos
```

For Pi or a JSON-based client, add the equivalent `mcpServers.myai-todos` entry. See [mcp_todos/README.md](mcp_todos/README.md) for the full definition and troubleshooting.

## License

Apache 
