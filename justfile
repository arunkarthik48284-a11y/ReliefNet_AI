# Cross-platform task runner (just 1.x). Works on Windows (PowerShell) and Unix.
# Install: winget install just, or cargo install just, or choco install just

# --- Variables ---
SHELL := pwsh
.PHONY: dev test lint typecheck check docker-up docker-down fmt

# Default recipe = dev
default: dev

# --- Dev stack ---
docker-up:
	docker compose up -d

docker-down:
	docker compose down -v

docker-logs:
	docker compose logs -f

# --- Backend (Python/uv) ---
backend-test:
	cd services/api && uv run pytest -x -q

backend-lint:
	cd services/api && uv run ruff check .
	cd services/api && uv run ruff format --check .

backend-typecheck:
	cd services/api && uv run mypy --strict .

# --- Frontend (Node/pnpm) ---
frontend-test:
	cd frontend && pnpm test --run

frontend-lint:
	cd frontend && pnpm lint
	cd frontend && pnpm format:check

frontend-typecheck:
	cd frontend && pnpm typecheck

# --- Aggregates ---
test: backend-test frontend-test

lint: backend-lint frontend-lint

typecheck: backend-typecheck frontend-typecheck

check: lint typecheck test

# --- Dev: run API + Frontend + Sim concurrently ---
# Uses background processes; Ctrl+C to stop all
dev: docker-up
	@Write-Host "Starting API, Frontend, and Simulation..."
	Start-Process pwsh -ArgumentList "-NoExit", "-Command", "cd services/api; uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
	Start-Process pwsh -ArgumentList "-NoExit", "-Command", "cd frontend; pnpm dev"
	Start-Process pwsh -ArgumentList "-NoExit", "-Command", "cd simulation; uv run python -m sim.clock"

# --- Format (auto-fix) ---
fmt:
	cd services/api && uv run ruff check --fix .
	cd services/api && uv run ruff format .
	cd frontend && pnpm format

# --- Contracts (libs/contracts) ---
contracts-test:
	cd libs/contracts && uv run pytest -x -q

contracts-lint:
	cd libs/contracts && uv run ruff check .
	cd libs/contracts && uv run ruff format --check .

contracts-typecheck:
	cd libs/contracts && uv run mypy --strict .

# --- Simulation ---
sim-test:
	cd simulation && uv run pytest -x -q

sim-lint:
	cd simulation && uv run ruff check .
	cd simulation && uv run ruff format --check .

sim-typecheck:
	cd simulation && uv run mypy --strict .

# --- Agents ---
agents-test:
	cd agents && uv run pytest -x -q

agents-lint:
	cd agents && uv run ruff check .
	cd agents && uv run ruff format --check .

agents-typecheck:
	cd agents && uv run mypy --strict .

# --- Clean ---
clean:
	Remove-Item -Recurse -Force services/api/.venv -ErrorAction SilentlyContinue
	Remove-Item -Recurse -Force frontend/node_modules -ErrorAction SilentlyContinue
	Remove-Item -Recurse -Force agents/.venv -ErrorAction SilentlyContinue
	Remove-Item -Recurse -Force simulation/.venv -ErrorAction SilentlyContinue
	Remove-Item -Recurse -Force libs/contracts/.venv -ErrorAction SilentlyContinue
	Remove-Item -Recurse -Force .pytest_cache -ErrorAction SilentlyContinue
	Remove-Item -Recurse -Force .mypy_cache -ErrorAction SilentlyContinue
	Remove-Item -Recurse -Force .ruff_cache -ErrorAction SilentlyContinue

