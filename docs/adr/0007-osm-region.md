# ADR-0007: OSM region

Status: PROPOSED

## Context

Routing and simulation need a real OSM extract for a specific region (road graph, segment fragility, hazard overlays - PLAN Sec.6.4, Phase 1). Region selection and tile/data licences are App.C-5 open decisions. Phase 0 needs only a stub region to render the basemap and prove the routing-stub loop.

## Options considered

1. **Placeholder region + OSM tile source, licence check Wk1.** Real extract is Phase 1; Phase 0 needs only a stub region.
2. **Final region extract now** - blocks Phase 0 on data procurement/licence review.
3. **Synthetic-only network** - simulation-only graph; loses real-world road shapes for the map.

## Decision

Use a placeholder region with an OSM tile source for Phase 0. Confirm data/tile licensing in Week 1. The real region extract (with data-quality audit) lands in Phase 1.

## Consequences

### Positive
- Phase 0 map shell and routing stub are unblocked immediately.
- Licence check happens early, before the extract is baked into the pipeline.

### Negative
- Placeholder geography must not leak into scenario assumptions or demo scripts.
- Region data quality (OSM gaps) is a known risk (PLAN Sec.11) deferred to Phase 1 audit.

### Risks / follow-ups
- Phase 1: region OSM extract + road graph seed, data-quality audit (unroutable segments, missing restrictions).
- Manager no-go/manual closures and driver-confirm flow mitigate OSM gaps at runtime (Phase 3).

