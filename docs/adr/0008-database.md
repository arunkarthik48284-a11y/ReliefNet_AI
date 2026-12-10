# ADR-0008: Database

Status: PROPOSED

## Context

The platform needs a system of record with transactional reservations/inventory integrity (FR-14: prevent double-allocation) and native geospatial types for hazard polygons and road geometries (PLAN Sec.6.7, Sec.8). Hot projections (vehicle positions, risk cells, available stock) need a low-latency store agents can read consistently (FR-29).

## Options considered

1. **Postgres + PostGIS (system of record) + Redis (hot projections)** - relational integrity, geospatial native, proven. Versions: `postgres:17-postgis` (PostGIS 3.5), `redis:7.4-alpine`.
2. **MySQL** - weaker geo.
3. **MongoDB** - integrity/reservations harder.
4. **Redis-only** - no transactional/geospatial guarantees.

## Decision

PostgreSQL + PostGIS as the system of record (SQLAlchemy 2.0 async + asyncpg, Alembic, GeoAlchemy2, Shapely); Redis mirrors hot fields (positions*, risk*, available/reserved*) per PLAN Sec.8. Single-writer per domain: services write their tables; agents call service APIs / publish events, never cross-domain writes (Sec.7.2).

## Consequences

### Positive
- Transactional reservations prevent double-allocation; PostGIS handles polygons/buffers natively.
- Redis gives agents/dashboard low-latency shared state without hammering Postgres.
- One proven store for pilot and production; backups/RPO-RTO drills in Phase 6.

### Negative
- Two stores to operate and keep consistent (sync divergence risk, PLAN Sec.11).
- PostGIS schema is Phase 1; Phase 0 ships `entities.py` pydantic stubs only.

### Risks / follow-ups
- Mitigate divergence: versioned entities (`version` optimistic locking from day one), idempotency keys, lag monitors, periodic reconciliation jobs.
- Redis is a projection, not the record: rebuildable from Postgres + bus replay.

