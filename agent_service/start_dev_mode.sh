#!/bin/bash
# Development mode startup script for agent_service

set -e

# Get absolute paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

AGENT_SERVICE_DIR="$SCRIPT_DIR"


# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

ENV_FILE="$PROJECT_ROOT/.env"
if [ -f "$ENV_FILE" ]; then
    echo -e "\n${GREEN}Loading environment from${NC} $ENV_FILE"
    set -a
    # shellcheck disable=SC1090
    source "$ENV_FILE"
    set +a
else
    echo -e "\n${YELLOW}No .env at${NC} $ENV_FILE ${YELLOW}(copy .env.example to .env)${NC}"
fi

echo -e "\n${YELLOW}Configuration:${NC}"
echo -e "  Project Root:  $PROJECT_ROOT"
echo -e "  Database:      $AGENT_SERVICE_DIR/test_wksp/content.db"
echo -e "  LanceDB:       $AGENT_SERVICE_DIR/test_wksp/vs.db"

# Dev workspace overrides (take precedence over .env)
export AI_DB_FILE="${AI_DB_FILE:-$AGENT_SERVICE_DIR/test_wksp/memory.db}"
export VS_DB_URL="${VS_DB_URL:-$AGENT_SERVICE_DIR/test_wksp/vs.db}"
export AGENT_SERVICE_URL="${AGENT_SERVICE_URL:-http://localhost:8100}"
export AGNO_DEBUG="${AGNO_DEBUG:-1}"
export TRACE_LLM_PROMPT="${TRACE_LLM_PROMPT:-1}"


# Function to cleanup on exit (only kills processes we started)
cleanup() {
    echo -e "\n${YELLOW}Shutting down services...${NC}"
    if [ -n "$AGENT_SERVICE_PID" ]; then
        kill $AGENT_SERVICE_PID 2>/dev/null && echo -e "${GREEN}Agent service stopped${NC}"
    fi
    exit 0
}

trap cleanup SIGINT SIGTERM

# Check for required tools
check_requirements() {
    local missing=0
    
    if ! command -v uv &> /dev/null; then
        echo -e "${RED}Error: 'uv' is not installed${NC}"
        echo "Install with: curl -LsSf https://astral.sh/uv/install.sh | sh"
        missing=1
    fi
    
    if [ $missing -eq 1 ]; then
        exit 1
    fi
}

# Probe LLM server (non-blocking; do not start or wait on it).
# The LLM server is expected to be already running by the user.
ensure_llm_server() {
    local url="${LLM_BASE_URL:-http://localhost:7999}"
    echo -e "  ${YELLOW}LLM server:${NC} $url"
    if curl -s -f "$url/health" > /dev/null 2>&1; then
        echo -e "  ${GREEN}LLM server is running${NC} ($url/health)"
    else
        echo -e "  ${YELLOW}LLM server not reachable at${NC} $url/health ${YELLOW}(chat/RAG will fail)${NC}"
    fi
}

# Start agent_service only if not already running (LLM server-backed chat, RAG, extract, tag)
ensure_agent_service() {
    if curl -s http://localhost:8100/health > /dev/null 2>&1; then
        echo -e "\n${GREEN}Agent service already running${NC} (http://localhost:8100)"
        return
    fi
    echo -e "\n${GREEN}Starting Agent Service...${NC}"
    echo -e "  Port: 8100"
    echo -e "  Project: $AGENT_SERVICE_DIR"
    
    cd "$AGENT_SERVICE_DIR"
    
    uv run  python  agent_service/main.py
    
    AGENT_SERVICE_PID=$!
    echo -e "  PID: $AGENT_SERVICE_PID"
    
    echo -e "  ${YELLOW}Waiting for agent service to start...${NC}"
    for i in {1..30}; do
        if curl -s http://localhost:8100/health > /dev/null 2>&1; then
            echo -e "  ${GREEN}Agent service is ready!${NC}"
            break
        fi
        sleep 1
    done
}


# Main execution
check_requirements
ensure_llm_server
ensure_agent_service

# Do not block on the LLM server: it is assumed to be already running.
echo -e "\n${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}Development environment is running!${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e ""
echo -e "  ${YELLOW}Agent Service:${NC}  http://localhost:8100 (backend proxies chat/RAG to it)"
echo -e "  ${YELLOW}LLM server:${NC}     ${LLM_BASE_URL:-http://localhost:7999} (must be running in another terminal)"
echo -e ""
echo -e "  Press ${RED}Ctrl+C${NC} to stop services we started"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

# Wait for processes
wait

