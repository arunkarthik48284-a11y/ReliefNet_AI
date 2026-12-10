# Emergency Response & Supply Chain Coordination Platform

AI-powered emergency response and supply chain coordination platform. Continuously monitors weather and hazards, tracks every vehicle, knows live supplier inventory, computes safe delivery routes around affected areas, and autonomously coordinates relief orders through a collaborative network of specialised AI agents.

Humans set priorities, constraints and approvals. Agents do watching, matching, routing, negotiating and summarising at machine speed, and explain actions for audit.

## Tech stack

| Layer | Pick |
|---|---|
| Frontend | React 19 + TypeScript 5.7 + Vite 6, Tailwind CSS 4 |
| Map | Leaflet 1.9.x behind `frontend/src/lib/map/` adapter |
| Backend | FastAPI + Uvicorn, Pydantic v2, SQLAlchemy 2.0 (async) |
| Message bus | NATS JetStream + in-process adapter |
| Database | Postgres 17 + PostGIS 3.5 |
| Cache / state | Redis 7.4 |
| Routing | Self-hosted OSRM stub (Phase 0); real engine Phase 1/3 |
| LLM | Provider interface only (no SDK yet) |
| Auth | Built-in JWT behind OIDC-ready interface |

See `PLAN.md` (tech stack Sec.9, architecture Sec.6, roadmap Sec.10).

## Quickstart

Prerequisites: Docker Desktop (WSL2 on Windows), Node 22 LTS + pnpm 10, Python 3.12 + `uv`, `just`.

```
# 1. Clone and configure
cp .env.example .env
# edit .env if needed (dev defaults work out of the box)

# 2. Start infrastructure
just docker-up

# 3. Run dev stack (API + frontend + sim)
just dev
```

Then open `http://localhost:5173` (frontend) and `http://localhost:8000/health` (API health).

### Common tasks

```
just test        # run backend + frontend tests
just lint        # ruff + eslint/prettier
just typecheck   # mypy + tsc --noEmit
just check       # all gates (lint + typecheck + test)
just docker-down # stop infrastructure
```

See `docs/runbooks/local-dev.md` for ports, reset-data command, and WSL2 notes.

## Architecture

Monorepo layout (single git repo, modular monolith):

```
Project/
+-- frontend/              # React+TS+Vite app
+-- services/api/          # FastAPI modular monolith
+-- agents/                # Python agent package (uv workspace)
+-- simulation/            # Python simulation package (uv workspace)
+-- libs/contracts/        # shared events/entities contracts
+-- infra/                 # Dockerfiles, routing stub
+-- docs/
¦   +-- adr/               # ADR log (0000-template + 0001-0008)
+-- tests/e2e/             # Playwright smoke tests
+-- PLAN.md                # full project plan
+-- README.md              # this file
+-- justfile               # cross-platform tasks
```

Architecture decisions are recorded in `docs/adr/`. The canonical architecture and requirements live in `PLAN.md`; this README points to it and documents run/test/lint commands.

Simulation-first: `SIMULATION_MODE=true` by default; all simulation output is labelled `SIMULATION` (FR-48). Live integrations sit behind the same interfaces.
