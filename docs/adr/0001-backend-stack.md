# ADR-0001: Backend stack

Status: PROPOSED

## Context

Phase 0 requires one backend language/framework for services, agents and simulation. The platform needs geospatial (PostGIS/Shapely), optimisation (OR-Tools), ML and simulation in the same codebase. PLAN.md Sec.9 frames the choice as FastAPI (Python) vs Node/Express (TypeScript) - pick ONE stack in the Phase 0 ADR.

## Options considered

1. **FastAPI (Python 3.12), modular monolith** - one deployable, separate later. OR-Tools/Shapely/ML/simulation ecosystem; shared TS types via OpenAPI codegen instead of shared language. Rejected Node = weaker geo/optimiser/ML fit (PLAN Sec.9).
2. **Node/Express** - shared types with frontend, weaker geo/optimiser/ML fit.
3. **Polyglot** - rejected: two hiring/toolchain burdens.

## Decision

FastAPI (Python 3.12), modular monolith - one deployable, separate later. Modules = Sec.6.3 services (weather, vehicles, suppliers, routes, orders, orchestrator).

## Consequences

### Positive
- Direct access to OR-Tools, Shapely, GeoAlchemy2, simulation libraries.
- One Python toolchain (`uv` workspaces) for API, agents, simulation, contracts.
- OpenAPI codegen provides the cross-boundary contract; frontend never imports Python.

### Negative
- TypeScript types must be generated from OpenAPI rather than shared natively.
- Python async/event-loop care needed for high-throughput GPS ingestion.

### Risks / follow-ups
- Split points are module boundaries; extraction is a Phase 6+ decision.
- Monolith must stay modular: no cross-module DB writes; agents call service APIs / publish events (Sec.7.2).

