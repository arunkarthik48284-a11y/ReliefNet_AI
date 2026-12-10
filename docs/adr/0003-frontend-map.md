# ADR-0003: Frontend map

Status: PROPOSED

## Context

The dashboard is map-centred (PLAN Sec.6.2): hazards, closures, vehicles, routes, suppliers, shelters with layered toggles. Phase 0 needs a token-free basemap. Later polish (vector tiles, 3D, custom hazard styling) favours Mapbox GL JS. Feature code must not be locked into one map library.

## Options considered

1. **Leaflet behind `frontend/src/lib/map/` adapter**; Mapbox GL later. Feature code never imports Leaflet directly.
2. **Mapbox GL JS now** - needs token, licence/cost; richer styling later.
3. **Google Maps** - licensing/cost, less custom hazard styling (rejected in PLAN Sec.9).

## Decision

Leaflet 1.9.x behind a `MapAdapter` interface in `frontend/src/lib/map/`; OSM tiles in Phase 0 (token-free). Mapbox GL JS is a post-MVP / later option behind the same adapter.

## Consequences

### Positive
- No token, no licence cost for MVP; fast Phase 0 delivery.
- Feature code depends on `MapAdapter`, not Leaflet - engine swap is contained.
- Raster OSM tiles are sufficient for Phase 0/4 MVP layers.

### Negative
- Leaflet has weaker styling/3D than Mapbox GL - acceptable for MVP.
- Adapter must be disciplined: direct Leaflet imports outside `lib/map/` are reviewed out.

### Risks / follow-ups
- Basemap tile source/licensing to confirm Week 1 (ADR-0007 placeholder region).
- Mapbox migration, if chosen, is an adapter-internal change; verify marker/layer APIs map cleanly before committing.

