# Implementation Plan - Phase 0 Scaffolding (Weeks 1-2)

Source: `PLAN.md` v1.0 (2026-12-10) Sec.6, Sec.9, Sec.10 Phase 0, App.C.
Goal (M0 exit): new dev productive in <1 day, skeleton runs end-to-end locally,
CI green on PR, backend/bus/map ADRs accepted. Scope is scaffolding only -
no real agents, routing, LLM, or live integrations yet.

## 1. Day-1 decisions (defaults pending ADR sign-off in Week 1)

Do not block scaffolding on these. Build to the default; ADR records the
final choice. Changing later must stay behind the noted abstraction.

| ADR | Decision (default) | Why / abstraction that protects it |
|---|---|---|
| 0001 Backend | **FastAPI (Python 3.12), modular monolith** - one deployable, separate later | OR-Tools/Shapely/ML/simulation ecosystem; shared TS types via OpenAPI codegen instead of shared language. Rejected Node = weaker geo/optimiser/ML fit (PLAN Sec.9) |
| 0002 Bus | **NATS JetStream + in-process adapter** behind one `BusAdapter` protocol | Zero-infra local dev; durable prod. Agents/services import protocol only |
| 0003 Map | **Leaflet behind `frontend/src/lib/map/` adapter**; Mapbox GL later | Feature code never imports Leaflet directly |
| 0004 Routing | **Self-hosted OSRM, stub in Phase 0**; GraphHopper bake-off Phase 1/3 | `RouteService` HTTP interface fixed now; engine swappable |
| 0005 LLM | **Provider interface + template fallback only, no vendor SDK in Phase 0** | Vendor/cost/retention decided Wk2 (App.C-4); nothing operational depends on it |
| 0006 Auth | **Built-in JWT (RBAC claims) behind OIDC-ready interface** | Pilot-fast; agency SSO later without API change |
| 0007 Region/tiles | **Placeholder region + OSM tile source, licence check Wk1** | Real extract is Phase 1; Phase 0 needs only a stub region |
| 0008 Layout | **Single monorepo, modular monolith** (not polyglot microservices) | One CI/toolchain; split points = module boundaries in Sec.6.3 |

## 2. Project structure (monorepo, single git repo)

```text
Project/
|-- PLAN.md
|-- README.md                  # run/test/lint commands, architecture pointers
|-- docker-compose.yml         # DEV entrypoint: pg+postgis, redis, nats, routing-stub
|-- .env.example               # every var named, no secrets committed
|-- .gitignore / .editorconfig
|-- justfile                   # cross-platform tasks (Windows-friendly; no make-only flow)
|-- .github/workflows/ci.yml
|-- .pre-commit-config.yaml
|-- frontend/                  # React+TS+Vite app (single app; public view = route)
|   |-- package.json           # node 22, pnpm
|   |-- vite.config.ts / tsconfig.json / tailwind.config / eslint.config / playwright.config.ts
|   `-- src/
|       |-- main.tsx / app/          # router, providers, role routes (stub)
|       |-- lib/api/                 # generated client (openapi-typescript) - DO NOT hand-edit
|       |-- lib/map/                 # MapAdapter interface + Leaflet impl (ADR-0003)
|       |-- lib/realtime/            # WebSocket client + Zustand store (SSE fallback stub)
|       `-- features/                # map-shell, orders, fleet, alerts, copilot, public (stubs)
|-- services/api/              # FastAPI modular monolith (ADR-0001/0008)
|   |-- pyproject.toml         # uv workspace member; ruff/mypy/pytest config here or root
|   |-- Dockerfile
|   |-- alembic/.ini + migrations/env.py   # init only; first revision Phase 1
|   |-- app/main.py            # create_app(): routers, /health, /ready, SIMULATION banner field
|   |-- app/core/              # config.py, db.py, redis.py, bus.py (ADR-0002), security.py (ADR-0006), logging.py
|   `-- app/modules/           # weather/ vehicles/ suppliers/ routes/ orders/ orchestrator/ (router+stub service each)
|-- agents/                    # Python package (same uv workspace)
|   `-- emergency_agents/
|       |-- base.py            # BaseAgent stub: bus subscribe/publish, AgentTask audit hook (full impl Phase 2)
|       |-- registry.py        # agent roster Sec.7.1, all disabled/stub
|       `-- weather_monitor.py # 1 stub agent to prove the loop; other 7 = empty modules Phase 2/3/5
|-- simulation/                # Python package (same uv workspace)
|   `-- sim/
|       |-- clock.py           # sim clock (labelled, never wall-clock) - Phase 0 stub: tick + heartbeat event
|       |-- scenarios/cyclone.json   # placeholder scenario seed (schema-validated Phase 1)
|       `-- weather_sim.py / vehicle_sim.py / supplier_sim.py  # empty stubs behind adapter interfaces
|-- libs/contracts/            # shared Python package - SINGLE source for events/entities
|   `-- contracts/
|       |-- events.py          # topic constants + pydantic payloads (weather.updated, vehicle.ping, ...)
|       `-- entities.py        # Sec.8 entities as pydantic models (User, Vehicle, Order, AgentTask, ... stubs)
|-- infra/
|   |-- docker/api.Dockerfile / frontend.Dockerfile (multi-stage, non-root)
|   |-- osrm/                  # routing-stub service (returns straight-line polyline) + README to swap real OSRM
|   `-- README.md              # Compose -> K8s path (Phase 6); no K8s manifests in Phase 0
|-- docs/
|   |-- adr/                   # 0000-template.md + 0001..0008 (status PROPOSED -> ACCEPTED)
|   `-- runbooks/local-dev.md  # setup, ports, troubleshooting (Windows/WSL2 first)
`-- tests/e2e/               # Playwright smoke only (loads shell, no MUST flows until Phase 4)
```

Rationale: `libs/contracts` + OpenAPI are the only cross-boundary contracts
(PLAN NFR-M1). Frontend never imports Python; agents never write another
module's tables - they call service APIs / publish events (Sec.7.2).

## 3. Tech stack (pinned majors; lockfiles committed)

| Layer | Pick | Notes |
|---|---|---|
| Runtime/tooling | Node 22 LTS + pnpm 10; Python 3.12 + `uv` workspaces | Docker Desktop + WSL2 required on Windows; `just` wraps both |
| Frontend | React 19 + TypeScript 5.7 + Vite 6, Tailwind CSS 4 | Zustand (client/WS state) + TanStack Query (server state) |
| Map | Leaflet 1.9.x behind `lib/map/` (ADR-0003) | OSM tiles Phase 0; token-free |
| API client | `openapi-typescript` + `openapi-fetch` generated from FastAPI OpenAPI | Regenerate in CI, fail on drift |
| Realtime | Native WebSocket (no Socket.IO); SSE fallback stub | PLAN Sec.6.2; throttled client-side |
| Backend | FastAPI 0.115+ / Uvicorn, Pydantic v2, SQLAlchemy 2.0 (async) + asyncpg, Alembic | Modular monolith; modules = Sec.6.3 services |
| Geo | PostGIS 3.5 on `postgres:17-postgis`, GeoAlchemy2, Shapely | Hazard/road geometries (Phase 1) |
| Bus/cache | `nats:2.11` (JetStream on), `redis:7.4-alpine`, `nats-py` 2.x, `redis-py` | In-process `BusAdapter` impl for tests/no-infra dev |
| Routing stub | Local stub HTTP service matching OSRM `/route/v1/driving/...` shape | Real OSRM/GraphHopper + OSM extract: Phase 1/3 (ADR-0004) |
| Optimiser | `ortools` - declared Phase 3 only | Not a Phase 0 dependency |
| Auth | PyJWT + argon2-cffi, JWT behind `core/security.py` interface (ADR-0006) | No auth UI Phase 0; dev seed users Phase 1 |
| LLM | None (interface stub only, ADR-0005) | SDK pinned when vendor chosen Wk2 |
| Observability | stdlib logging -> JSON (structlog if adopted by ADR-0008), `/health` `/ready` `/metrics` stub | Prometheus/Tracing dashboards: Phase 2/6 |
| Test/lint | pytest + pytest-asyncio, ruff, mypy (strict in `agents/`, `libs/`) | Frontend: eslint 9 flat + prettier + `tsc --noEmit`, Vitest, Playwright smoke |
| CI | GitHub Actions `ubuntu-24.04`: checkout/setup-python/setup-node, cache uv+pnpm | Stages in Sec.5 |

## 4. Execution order (do in this sequence; each step ends runnable)

1. **Repo hygiene** - `git init`, `.gitignore` (node_modules, .venv, .env, __pycache__), `.editorconfig`, `README.md` skeleton, `.env.example` (DATABASE_URL, REDIS_URL, NATS_URL, OSRM_URL, SIMULATION_MODE=true, JWT_SECRET=change-me, VITE_API_URL, VITE_WS_URL). *Check: fresh clone reads README and knows prerequisites.*
2. **ADR log** - `docs/adr/0000-template.md` + 0001-0008 from Sec.1 table, status PROPOSED, owner + decision-by date filled. *Check: template has Context/Options/Decision/Consequences.*
3. **Dev stack** - root `docker-compose.yml` (postgres-postgis:5432, redis:6379, nats:4222/8222 JetStream, routing-stub:5000), `infra/osrm/` stub returning valid OSRM-shaped JSON. *Check: `docker compose up` healthy, `nats` monitoring responds.*
4. **Contracts first** - `libs/contracts/events.py` (topic constants from Sec.6.3 + payload stubs: weather.updated, hazard.changed, vehicle.ping, inventory.changed, order.created/status_changed, route.computed) and `entities.py` (Sec.8 fields, enums for roles/order/vehicle/agent status). *Check: `uv run pytest libs/` imports clean; this file is the Phase 1/2 schema seed.*
5. **API skeleton** - `services/api`: `pyproject.toml`, `app/main.py` (`/health` liveness, `/ready` checks PG/Redis/NATS, root returns `mode: SIMULATION` when SIMULATION_MODE), `app/core/{config,db,redis,bus,logging}.py` (bus = protocol + in-process impl; NATS impl wired but optional at boot), one empty router per Sec.6.3 module. Dockerfile. *Check: `curl localhost:8000/health` + `/openapi.json` lists stub routes.*
6. **Simulation + agent proof-of-loop** - `simulation/clock.py` ticking sim clock publishing `weather.updated` heartbeat via in-process bus; `agents/base.py` BaseAgent stub + `weather_monitor.py` consuming it and writing an `AgentMessage` audit stub. Other 7 agents = docstring-only modules. *Check: one command runs clock+agent, log line shows correlation_id end-to-end.*
7. **Frontend skeleton** - Vite+React+TS+Tailwind, `lib/map/MapAdapter` + Leaflet impl rendering OSM basemap at placeholder region, `lib/realtime` WS client connecting to API `/ws` stub (echo/heartbeat), app shell with permanent **SIMULATION** banner (FR-48) in dev/sim mode, generated API client wired to `/openapi.json`. *Check: `pnpm dev` shows map + banner, no console errors.*
8. **Cross-platform tasks** - `justfile`: `just dev` (compose up + api + frontend), `just test`, `just lint`, `just typecheck`, `just check` (all gates). Windows alternative `scripts/dev.ps1` if `just` unavailable. *Check: new dev goes clone -> running app without reading source.*
9. **Pre-commit** - `.pre-commit-config.yaml`: ruff (py), mypy scoped, eslint/prettier via local hook, gitleaks-style secret scan for `.env` keys. *Check: committing a secret-shaped string or lint error is blocked.*
10. **CI** - `.github/workflows/ci.yml` on PR + push to main (Sec.5). Branch protection: `ci` required, no direct push to main. *Check: intentionally broken PR goes red; skeleton PR green.*
11. **Playwright smoke** - `tests/e2e/smoke.spec.ts`: loads frontend, asserts SIMULATION banner + map canvas present. *Check: runs in CI against compose stack or preview build.*
12. **Docs close-out** - `docs/runbooks/local-dev.md` (ports table, reset-data command, WSL2 notes), README command table final. Demo script = "compose up, open map, see sim heartbeat logs". *Check: M0 exit criteria below.*

## 5. CI/CD pipeline (Phase 0 = CI only; CD deferred to Phase 6 pilot)

```text
PR -> [lint: ruff + eslint/prettier] -> [typecheck: mypy + tsc --noEmit]
   -> [unit: pytest (services/agents/libs/ fail-under threshold TBD) + vitest]
   -> [contract: regenerate OpenAPI client, git-diff must be empty]
   -> [build: docker build api + frontend + routing-stub]
   -> [smoke: compose up, health checks, playwright smoke]
Merge to main -> same pipeline + push images to GHCR (tag=sha) [no deploy yet]
```

## 6. Conventions fixed in Phase 0 (avoid rework later)

- **Env/secrets:** `.env.example` is canonical; real `.env` gitignored; secrets injected, never committed (NFR-SEC2). Defaults above are dev-only.
- **Bus topics:** dotted `<domain>.<event>` (Sec.6.3 list); every message carries `correlation_id`, `causation_id`, `source: simulation|live:<provider>`, `entity_version` - fields stubbed in `contracts/events.py` now, enforced Phase 2.
- **API:** REST + OpenAPI, `/api/v1/...`; error shape `{code, message, correlation_id}` stubbed in `core`.
- **IDs/time:** UUID PKs, UTC ISO-8601, sim clock separate and labelled (Sec.8). Optimistic `version` field on entities from day one.
- **Logging:** JSON, `correlation_id` + `agent`/`module` fields on every line; no PII, no secrets.
- **SIMULATION labelling (FR-48):** `SIMULATION_MODE=true` default in dev; banner + API `mode` field + bus `source` field. Live mode must be an explicit env flip, never default.

## 7. Exit criteria (M0 gate, PLAN Sec.10 Phase 0)

- [ ] `docker compose up` + `just dev` -> frontend map + API health + sim heartbeat, on a clean machine <1 day onboarding
- [ ] CI green on skeleton PR; red on broken lint/type/test (proves gates work)
- [ ] ADR-0001/0002/0003 ACCEPTED (others may stay PROPOSED with owners/dates)
- [ ] Contract-drift check passes (generated client committed and current)
- [ ] No secrets in repo; `.env.example` covers every var the code reads

## 8. Explicitly NOT Phase 0 (defer to phase noted)

Real OSRM extract/GraphHopper (Ph.1/3) - OR-Tools (Ph.3) - full Sec.8
PostGIS schema + seed data (Ph.1; `entities.py` pydantic stubs only now) -
7 remaining agents (Ph.2/3/5) - auth UI/OIDC (Ph.1+) - LLM SDK/prompts
(Ph.5, ADR-0005 Wk2) - Mapbox (post-MVP option) - Kubernetes/Helm,
Grafana dashboards, load/chaos tests (Ph.6) - offline PWA (post-MVP).
