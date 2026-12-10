# ADR-0004: Routing engine

Status: PROPOSED

## Context

Safe routing must avoid closures/high-risk polygons, support multi-stop optimisation and what-ifs (FR-16..21). PLAN Sec.9/11 note self-hosted OSRM/GraphHopper on OSM for cost, offline operation and custom hazard weights. Phase 0 needs only a stub; the real extract and engine bake-off land in Phase 1/3.

## Options considered

1. **Self-hosted OSRM, stub in Phase 0**; GraphHopper bake-off Phase 1/3. `RouteService` HTTP interface fixed now; engine swappable.
2. **GraphHopper now** - bake-off deferred; profile/hazard-weight extensibility test in Phase 1/3.
3. **Commercial routing (Mapbox/Google)** - cost/API dependency; pluggable later only.

## Decision

Self-hosted OSRM, stub in Phase 0 (`infra/osrm/` routing-stub returning valid OSRM-shaped JSON with straight-line polylines). Real OSRM/GraphHopper + OSM extract: Phase 1/3. The `OSRM_URL` interface (`/route/v1/driving/...` shape) is fixed now.

## Consequences

### Positive
- Phase 0 unblocked: frontend/agents code against a stable HTTP shape.
- Self-hosted = offline-capable, no per-request cost, custom hazard weights/exclusions later.
- Engine swappable behind `RouteService` without API change.

### Negative
- Stub routes are geometrically naive (straight-line) - never presented as real routes.
- Bake-off (OSRM vs GraphHopper profile extensibility) remains open until Phase 1/3.

### Risks / follow-ups
- Hazard-weighted profiles (closure = excluded, hazard = cost penalty) are the Phase 3 deliverable; validate performance on 20-vehicle replan (<30s).
- OSM extract region and data licences: see ADR-0007.

