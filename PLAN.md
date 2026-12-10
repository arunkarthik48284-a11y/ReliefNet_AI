# AI-Powered Emergency Response & Supply Chain Coordination Platform - Project Plan

| Field | Detail |
|---|---|
| Version | 1.0 - 2026-12-10 |
| Status | Draft for review |
| MVP Horizon | 16-20 weeks (approx. 18 weeks planned) |

---

## 1. Executive Summary

### 1.1 Problem

During floods, cyclones, wildfires, earthquakes and other emergencies, relief fails less from lack of supplies/vehicles than from lack of shared, timely situational awareness:

- Weather/hazard data arrives in fragmented feeds and is not translated into road-level risk.
- Vehicle locations are siloed; dispatchers cannot see on one map which trucks are where, stalled, or when they will arrive.
- Supplier inventory sits in regional ERPs/spreadsheets with no live view of what is available, where.
- Safe routing is manual and slow. Roads close and hazard zones move faster than planners recompute routes, especially multi-stop deliveries.
- Order coordination across agencies, suppliers, depots and drivers is phone-and-spreadsheet work with no auditable record.
- Emergency managers are flooded with raw data but starved of summaries, forecasts and decision options in human language.

Result: delayed deliveries, duplicated orders, wasted trips into dangerous areas, stock-outs at shelters, spoilage at depots.

### 1.2 Vision

A single real-time platform that **continuously monitors weather and hazards, tracks every vehicle, knows live supplier inventory, computes safe delivery routes around affected areas, and autonomously coordinates relief orders through a collaborative network of specialised AI agents** - while keeping a human-readable real-time dashboard and AI copilot in command for emergency managers, dispatchers and relief coordinators.

Humans set priorities, constraints and approvals. Agents do watching, matching, routing, negotiating and summarising at machine speed, and explain actions for audit.

### 1.3 Value Proposition

| For whom | Value |
|---|---|
| Emergency managers | One operational picture (weather risk, roads, fleet, stock, orders) with risk scores, alerts, plain-language briefings |
| Fleet dispatchers | Live vehicle map, ETAs, stall detection, agent-proposed re-routes/reassignments approved in one click |
| Relief coordinators | Orders matched automatically to nearest safe supplier + vehicle; fewer stock-outs/duplicates |
| Suppliers/depots | Demand signals and pickup tasking without phone coordination; clear auditable commitments |
| Field teams & public | Targeted alerts; read-only public view for transparency |

**Differentiator:** not a dashboard over static data, but a **multi-agent system** that perceives (weather, GPS, inventory), reasons (risk, routing, matching), acts (schedules, negotiates, notifies) and learns (route/demand policy improvement) - every action logged, explainable, overridable.

### 1.4 Operating Principle

> **Simulation-first, integration-ready.** MVP ships with high-fidelity simulation (synthetic weather, vehicles, suppliers, road network) so full agent+dashboard loop can be built/tested/demoed before live integration. Live connectors sit behind same interfaces. Simulation is always clearly labelled (FR-48).

### 1.5 MVP Success Criteria

- End-to-end demo: synthetic cyclone/flood -> hazard alerts -> orders -> agents match supplier+vehicle -> safe multi-stop route -> live map+ETAs -> delivery confirmed -> after-action summary.
- Alert latency (weather change -> dashboard/agent action) <60s in simulation.
- Route recompute <5s single vehicle, <30s for 20-vehicle replan.
- Every agent decision reproducible from `AgentTask`/`AgentMessage` logs.
- Dashboard usable by non-technical manager after 15-min walkthrough.

---

## 2. Goals & Non-Goals

### 2.1 Goals - MVP (Phases 0-6)

1. Unified operational picture: weather/hazards, vehicles, inventory, roads, orders on one real-time dashboard.
2. Continuous monitoring: ingest weather (simulated first, API-backed second), score risk, publish alerts unprompted.
3. Live fleet tracking: GPS ingestion, map, ETA prediction, stall/delay detection.
4. Supplier visibility: inventory polling/feeds (simulated then real); demand-supply matching.
5. Safe route planning: avoid hazard polygons/closures; multi-stop optimisation.
6. Autonomous order coordination: match order->supplier+vehicle, schedule, negotiate, escalate conflicts.
7. Multi-agent architecture: 7-8 specialised agents over message bus with shared state.
8. Real-time dashboard: map-centred UI (Leaflet/Mapbox GL JS), panels, alert timeline, WebSocket/SSE.
9. AI copilot: natural-language chat over live state - queries, summaries, what-ifs.
10. Auditability/safety: every agent action logged with rationale; human override/approval for high-impact actions; RBAC.
11. Deployable: Docker, CI/CD, monitoring, runbooks; dev/prod parity via simulation mode.

### 2.2 Goals - Post-MVP

- Live integrations: met APIs, telematics, supplier ERPs, hospital/shelter systems.
- Offline-first field PWA with store-and-forward sync for low-connectivity zones.
- Demand forecasting on historical disaster data; pre-positioning recommendations.
- Satellite/drone imagery for road-damage detection (computer vision).
- Multi-agency/multi-jurisdiction federation and common operating picture.
- Voice interface; multilingual alerts.
- LearningAgent policy promotion to production after offline evaluation + human review.

### 2.3 Non-Goals

| Non-goal | Rationale |
|---|---|
| Replacing agency command-and-control/CAD | Platform coordinates supply/delivery; statutory command stays with agencies. Integrate, do not replace. |
| Medical triage/clinical decisions | Platform moves supplies; does not decide treatment. |
| Payment/procurement/financial settlement | Operational commitments only; invoicing stays in finance systems. |
| Long-term reconstruction logistics | MVP covers emergency window (hours-weeks). |
| Guaranteeing real-world route safety | Uses best-available data; drivers/authorities retain final safety authority; uncertainty surfaced. |
| Citizen-facing request app in MVP | Public is read-only in MVP; citizen requests via coordinators. |
| Training foundation models from scratch | Hosted LLMs + specialised agents; LearningAgent learns policy/demand over operational data. |

### 2.4 Assumptions & Constraints

- Simulation representative enough to validate agents/UX; live shapes may differ (adapter interfaces, Sec.11).
- Hosted LLM API (or self-hosted small model) available for copilot/CommunicationAgent; rule-based fallback summariser exists.
- OSM-based routing (OSRM/GraphHopper) for MVP; commercial APIs pluggable later.
- Single-region deployment for MVP; multi-region is scaling, not redesign.

---

## 3. Personas & User Roles

| Role | Primary job | Key surfaces | Can approve agent actions? |
|---|---|---|---|
| Emergency Manager | Own operational picture; priorities, zones, constraints; approve high-impact plans | Dashboard, AI copilot, alert timeline, risk board | Yes - plans, priority changes |
| Fleet Dispatcher | Keep vehicles moving safely; reassign, re-route, handle stalls | Map, vehicle panels, route planner, ETA board | Yes - reassignments, re-routes within policy |
| Supplier Admin | Confirm stock, fulfil pickups, flag shortages | Inventory panel, order/tasks inbox, notifications | Confirms own supply commitments |
| AI Agent Orchestrator | Meta-role/operator: agent health, policies, thresholds, guardrails | Agent console, task/message logs, policy editor, audit view | Sets autonomy; can pause agent |
| Public (read-only) | Awareness: affected areas, road closures, distribution points | Public map (aggregated/delayed), alerts list | No |

> Orchestrator is primarily system/operator (platform team + senior ops), modelled separately from day one even if same person holds Manager role in MVP.

**Narratives:** Emergency Manager asks copilot "what changed last hour, what do you recommend?", approves reprioritisation. Dispatcher approves agent detour around flooded underpass in one click. Supplier Admin confirms 800 water pouches, flags medicine short; SupplierInventoryAgent sources balance elsewhere automatically. Orchestrator reviews AgentMessage trace, pauses LearningAgent promotion. Public resident sees hazard zones, closures, distribution points - no vehicle identities/stock detail.

**Permission model:** RBAC per action (view/create order/approve plan/edit inventory/manage agents/export audit); row-level scoping (supplier sees own, dispatcher own fleet/region, manager all in jurisdiction); agent autonomy policy-gated (Sec.7.9).

---

## 4. Functional Requirements

Must = MVP-blocking; Should = if time; Could = post-MVP. IDs stable for tests/roadmap.

### 4.1 Weather & Hazard Monitoring

| ID | Requirement | Priority |
|---|---|---|
| FR-1 | Ingest weather observations/forecasts continuously (wind, rainfall, flood level, temperature, cyclone track) from simulation in MVP and APIs thereafter, normalised schema | Must |
| FR-2 | Maintain hazard zones as polygons (flood, cyclone impact, wildfire, heat) with severity, confidence, valid-from/to, source | Must |
| FR-3 | Detect threshold breaches (rainfall, river level, wind, track shift) and publish alerts to bus | Must |
| FR-4 | Score cells/road segments for weather risk (0-1) from observations+forecasts+proximity; recompute on every update | Must |
| FR-5 | Scenario playback: step simulated weather through time (simulation clock) for training/demos | Should |

### 4.2 Vehicle Tracking & Fleet

| ID | Requirement | Priority |
|---|---|---|
| FR-6 | Ingest GPS pings (vehicle, lat/lon, speed, heading, timestamp) from simulation, later telematics | Must |
| FR-7 | Display all vehicles live on map with status (en route, loading, stalled, delivered, offline), cargo, destination | Must |
| FR-8 | Predict ETA per vehicle per stop, updated on each ping and route/hazard change | Must |
| FR-9 | Detect anomalies: stall, route deviation, speeding, prolonged offline; raise alerts | Must |
| FR-10 | Vehicle capability metadata: capacity, cargo constraints (cold chain, hazmat), fuel/energy, crew, depot | Must |

### 4.3 Supplier & Inventory

| ID | Requirement | Priority |
|---|---|---|
| FR-11 | Supplier registry: depots/warehouses, location, hours, contact, capabilities | Must |
| FR-12 | Inventory per supplier per item (on hand, reserved, lead time, expiry) via polling/feeds/simulation | Must |
| FR-13 | Match demand to stock across suppliers (quantity, lead time, distance/risk, partial fulfilment) | Must |
| FR-14 | Reserve stock on commitment, release on cancel/expiry; prevent double-allocation | Must |
| FR-15 | Alert low stock at priority locations and expiry risk | Should |

### 4.4 Road Network & Route Planning

| ID | Requirement | Priority |
|---|---|---|
| FR-16 | Road graph (segments, nodes, restrictions, closures) from OSM/simulation with live status | Must |
| FR-17 | Compute safe routes avoiding closures/high-risk polygons; expose polyline, distance, duration, risk | Must |
| FR-18 | Optimise multi-stop routes (sequencing across shelters/depots) | Must |
| FR-19 | Auto re-plan affected routes on hazard/closure change; present old-vs-new diffs | Must |
| FR-20 | Constraints: capacity/type, time windows, driver hours, manager no-go zones | Must |
| FR-21 | What-if routing preview ("if this bridge closes?") without committing | Should |

### 4.5 Order Coordination & Delivery

| ID | Requirement | Priority |
|---|---|---|
| FR-22 | Create orders: items/quantities, destination, priority, needed-by, requesting agency | Must |
| FR-23 | Agents match order->supplier(s)+vehicle(s), schedule pickup/delivery, propose plan for approval | Must |
| FR-24 | Lifecycle: requested->matched->reserved->picked up->in transit->delivered->confirmed/closed (+partial) | Must |
| FR-25 | Split deliveries (one order, many suppliers/vehicles) and consolidated (one vehicle, many orders) | Must |
| FR-26 | Confirm delivery (ack, quantity received, exceptions); close loop to inventory/order | Must |
| FR-27 | Escalate unmatched orders to Manager with reason + nearest alternatives | Must |

### 4.6 Multi-Agent Network

| ID | Requirement | Priority |
|---|---|---|
| FR-28 | Specialised agents (Sec.7) over message bus, typed topics, correlation IDs, pub/sub | Must |
| FR-29 | Shared operational state (Redis/Postgres) read consistently by agents/views | Must |
| FR-30 | Every task/message/decision logged with inputs, rationale, confidence, agent+model/policy version | Must |
| FR-31 | Agent-to-agent negotiation (propose/counter/accept/escalate) for capacity/stock/route conflicts | Must |
| FR-32 | Orchestrator: agent health, autonomy/thresholds, pause/resume, replay task | Must |
| FR-33 | Autonomous monitoring/recommendation; committing actions follow approval policy | Must |

### 4.7 Dashboard

| ID | Requirement | Priority |
|---|---|---|
| FR-34 | Map-centred: hazards, closures, vehicles, suppliers, shelters, routes; layered toggles; WebSocket/SSE live | Must |
| FR-35 | Panels: orders board, fleet list, inventory summary, risk board | Must |
| FR-36 | Alert timeline: chronological, filterable, severity + acknowledgement | Must |
| FR-37 | Detail drawers for any entity: full state, history, agent rationale | Must |
| FR-38 | Public read-only view: aggregated hazards/closures/distribution points only | Must |
| FR-39 | Role-tailored home views | Should |

### 4.8 AI Copilot & Communications

| ID | Requirement | Priority |
|---|---|---|
| FR-40 | NL copilot grounded in live state (orders/vehicles/hazards/inventory); answers cite entities | Must |
| FR-41 | Plain-language summaries on demand + schedule (hourly/daily brief, after-action) | Must |
| FR-42 | NL queries with actions: "reroute convoy 3..." -> proposal, user confirms before commit | Must |
| FR-43 | Multi-channel notifications: in-app first; email/SMS/WhatsApp pluggable | Should |
| FR-44 | Multilingual summaries/alerts | Could |

### 4.9 Alerts, Audit & Admin

| ID | Requirement | Priority |
|---|---|---|
| FR-45 | Configurable alert rules per zone/role; acknowledgement + escalation tracking | Must |
| FR-46 | Append-only audit trail (user + agent actions), exportable CSV/JSON | Must |
| FR-47 | User/role mgmt, supplier onboarding, zone/priority config | Must |
| FR-48 | Simulation controls (play/pause/speed/scenario) authorised-only, labelled SIMULATION everywhere | Must |

---

## 5. Non-Functional Requirements

### 5.1 Performance & Latency

| ID | Requirement | Target (MVP) |
|---|---|---|
| NFR-P1 | Weather event -> alert on dashboard + bus | <60s simulation, <120s live |
| NFR-P2 | GPS ping -> map update | <3s |
| NFR-P3 | Single-vehicle route computation | <5s p95 |
| NFR-P4 | Fleet replan (<=50 vehicles) on hazard change | <30s, incremental |
| NFR-P5 | Dashboard paint / entity detail | <2.5s / <500ms office broadband |
| NFR-P6 | Copilot answer (streaming) | <10s total, first token <3s |

### 5.2 Scalability

- NFR-S1: >=200 concurrent vehicles, >=50 suppliers, >=1000 orders/day in MVP load tests; stateless API/agent workers scale horizontally.
- NFR-S2: Bus/state store not bottleneck at 10x MVP load (load-tested Phase 6); partition by region/topic.
- NFR-S3: Map tiles via CDN/vector tiles; server aggregates/throttles GPS per subscription, not raw firehose to browser.

### 5.3 Reliability & Offline Resilience

- NFR-R1: No single agent failure halts ops: bus redelivery, agent restart with state recovery, degradation to last-known routes + human dispatch.
- NFR-R2: Idempotent consumers: duplicate messages/pings must not double-book stock/orders.
- NFR-R3: Health/readiness probes per service/agent; alert on bus lag, stale GPS/weather.
- NFR-R4: Dashboard degrades gracefully offline (stale-data banners, cached last-known state); confirmations store-and-forward. Full offline field app post-MVP, but local-queue+sync endpoints designed in MVP so not precluded.
- NFR-R5: Backups/restore tested (Postgres/Redis); RPO <=1h, RTO <=4h MVP.

### 5.4 Security

- NFR-SEC1: OIDC/OAuth2 (or built-in JWT MVP) + RBAC enforced server-side on APIs and WebSocket subscriptions.
- NFR-SEC2: TLS everywhere; secrets via vault/env injection, never repo; PII minimised/encrypted at rest.
- NFR-SEC3: Public view aggregated/delayed only; no vehicle identities, stock levels, requester details.
- NFR-SEC4: Copilot guardrails: tool allow-list, output filtering, no direct SQL from LLM, prompt-injection defences.
- NFR-SEC5: Dependency/container scanning; pen-test before live-agency pilot.

### 5.5 Auditability & Explainability

- NFR-A1: Every agent decision: triggering events, input refs, rationale, confidence, policy/model version, human approver.
- NFR-A2: Append-only audit log retained >=7 years default (configurable) for post-event review.
- NFR-A3: Reproducibility: replay logged inputs -> same decision path (versions pinned).

### 5.6 Usability & Accessibility

- NFR-U1: Plain language, colour+icon+text (never colour alone), large touch targets for field tablets.
- NFR-U2: WCAG 2.2 AA target; list equivalents for every map entity.
- NFR-U3: Simulation vs live labelled in all views (FR-48).

### 5.7 Maintainability & Operability

- NFR-M1: Modular services, explicit contracts (OpenAPI / typed bus schemas); agents independently replaceable.
- NFR-M2: Structured logging, tracing (correlation IDs end-to-end), metrics (Prometheus/Grafana) from Phase 2.
- NFR-M3: ADRs for every significant choice (Phase 0).

---

## 6. System Architecture

### 6.1 Overview

```mermaid
flowchart TB
    WEB[Web Dashboard React+TS] --> GW[API Gateway auth/ratelimit]
    PUB[Public View] --> GW
    COP[AI Copilot Chat] --> GW
    GW --> SVC[Backend Services]
    WS[WebSocket/SSE Fan-out] --> SVC
    SVC --> BUS[(Message Bus NATS / in-process pub-sub)]
    AG[Agents x8] <--> BUS
    ORCH[AgentOrchestrator] --> AG
    SIM[Simulation Engine] --> BUS
    BUS <--> PG[(Postgres system of record)]
    BUS <--> RD[(Redis shared state)]
    SVC --> PG; SVC --> RD
    AG --> AUD[(Audit Log)]
    EXT[Weather APIs / OSRM-GraphHopper / Supplier ERPs / Notifications / LLM] <--> SVC
    AG --> EXT
```

### 6.2 Frontend

- **React + TypeScript, Vite, Tailwind CSS** (design tokens), headless component primitives.
- **Map: Leaflet** MVP default behind abstraction layer; **Mapbox GL JS** swappable (vector tiles, richer styling) without touching feature code. Layers: hazards, closures, vehicles, routes, suppliers, shelters, toggles.
- **Real-time: WebSocket** primary (subscriptions, copilot streaming), **SSE** fallback. Normalised client store (Zustand/React Query + WS cache), throttled map updates.
- Role-based routes, shared map shell, panels/drawers, alert timeline, simulation clock + SIMULATION banner.
- Type-safe API client from OpenAPI; Playwright E2E for approve-route/ack-alert/confirm-delivery.

### 6.3 API Gateway / Backend Services

Gateway: auth, rate-limit, routing, WS/SSE termination, public-view minimisation (Kong/Traefik/APISIX or framework middleware - Phase 0 ADR).

Backend: **FastAPI (Python) OR Node/Express (TypeScript)** - pick ONE in Phase 0 ADR (default recommendation documented Sec.9). MVP may run modules in one process, deployable separately later.

| Service | Responsibilities | Key APIs / Events |
|---|---|---|
| WeatherService | Ingest/normalise weather+hazards; queries | GET /weather, /hazards; `weather.updated`, `hazard.changed` |
| VehicleService | GPS ingestion, registry, status/ETA read models | POST /vehicles/pings, GET /vehicles; `vehicle.ping/anomaly` |
| SupplierService | Registry, inventory, reservations | GET /suppliers,/inventory, POST /reservations; `inventory.changed` |
| RouteService | Road graph, OSRM/GraphHopper routing, hazard avoidance, what-ifs | POST /routes,/routes/whatif; `route.computed/invalidated` |
| OrderService | Order CRUD + lifecycle state machine, delivery confirmation | POST/GET /orders; `order.created/status_changed` |
| AgentOrchestrator | Agent lifecycle, policy/autonomy, dispatch, health, replay | GET /agents/health, POST /agents/{id}/pause |

### 6.4 Simulation Engine

Interchangeable with live adapters behind same bus/API contracts; agents/UI unaware except SIMULATION label.

| Simulator | Behaviour | Knobs |
|---|---|---|
| Weather | Time-stepped synthetic weather (cyclone track, rainfall, rivers), forecast vs actual | Scenario, clock speed, severity, seed |
| Vehicle | Moves on road graph obeying closures/speeds; emits GPS; can stall | Fleet size, stall injection, speeds |
| Supplier inventory | Stock evolves (consumption, replenishment, spoilage); responds to reservations | Stock-out injection, lead times |
| Road network | Region graph from OSM extract; flood/closure overlays from weather; segment fragility | Closure injection, hazard polygons |

### 6.5 Multi-Agent Layer

- **Bus: NATS** preferred (JetStream persistence, subjects, consumers); **in-process pub/sub** for local dev behind same interface. Typed messages, correlation/causation IDs.
- **Shared state: Redis** (positions, risk cells, reservations, agent working memory, streams) + **Postgres** system of record.
- **Runtime:** base agent class (Phase 2): pub/sub helpers, task executor with retries/idempotency, tool registry, audit hooks, policy injection. Agents stateless over shared state where feasible.
- Collaboration: pub/sub monitoring; request/response + negotiation for conflicts (Sec.7.11); Orchestrator supervises lifecycle/policy, not content.

### 6.6 External Integrations

| Integration | MVP | Later |
|---|---|---|
| Weather APIs | Simulation first; adapter for met APIs (national met, OpenWeather, ECMWF-derived), polling+webhook, rate-limit cache | Multi-source fusion, nowcasting |
| Mapping/Routing | Self-hosted OSRM and/or GraphHopper on OSM (cost, offline, hazard weights); Mapbox GL basemap option | Commercial routing where OSM weak |
| Supplier ERPs | Simulation + CSV/REST/SFTP drop adapter | Native per-ERP connectors, webhooks |
| Notifications | In-app alerts built-in | Email/SMS/WhatsApp via CommunicationAgent |
| LLM | Hosted API behind provider interface; rule-based fallback | Self-hosted option; per-agent model routing |

### 6.7 Data Tier & Deployment

Postgres (PostGIS geometries, transactional reservations/inventory) + Redis (hot projections) + optional object storage (route cache, scenarios, briefings). Docker Compose (dev/pilot) -> Kubernetes (hardened prod, Phase 6).

```
Browser --HTTPS/WSS--> Gateway --> Services + Agents (containers)
Sim/Adapters ----------^                Postgres - Redis - NATS
RouteService/Agents --> OSRM/GraphHopper
```

---

## 7. AI Agent Design

### 7.1 Roster

| # | Agent | Job |
|---|---|---|
| 1 | WeatherMonitorAgent | Ingest weather, score risk, publish alerts |
| 2 | VehicleTrackingAgent | Track GPS, predict ETA, detect stalls |
| 3 | SupplierInventoryAgent | Know live stock, match supply to demand |
| 4 | RoutePlannerAgent | Safe optimised routes around hazards (OSRM/GraphHopper) |
| 5 | OrderCoordinationAgent | Match orders to suppliers+vehicles; schedule; negotiate |
| 6 | RiskAssessmentAgent | Correlate weather+road+inventory into risk scores |
| 7 | CommunicationAgent | Summaries, notifications, AI copilot chat |
| 8 | LearningAgent | Offline RL/bandit policy + demand forecasting (proposals only, MVP) |

### 7.2 Shared Agent Contract (all agents)

- **Inputs:** typed bus subscriptions + shared-state reads via service APIs (no cross-domain DB writes outside owning service).
- **Outputs:** typed bus publications, service-API calls, `AgentTask`/`AgentMessage` audit with rationale+confidence.
- **Tools:** allow-listed registry (routing, inventory, order read, notify...). No raw SQL, no unbounded web.
- **LLM:** only where language/reasoning helps (mainly CommunicationAgent; explanation drafting elsewhere). Core monitoring/routing/matching = deterministic code/optimisation - predictable/testable. Numbers always from tools, never LLM.
- **Failure:** log + `agent.error`, retry/backoff transient, escalate persistent; never silently drop safety alert. Version (logic+model/prompt) stamped on every output (NFR-A3).

### 7.3 WeatherMonitorAgent

- **Inputs:** weather feeds (sim/APIs via WeatherService), hazard updates, gauges. **Outputs:** `weather.updated`, `hazard.changed`, threshold alerts, per-cell/segment risk scores.
- **Tools:** WeatherService, geospatial overlay (point-in-polygon, buffer), alert publisher.
- **LLM prompts:** none core; optional explanation draft ("rainfall crossed X at Y") from structured facts, template fallback.
- **Collaboration:** publishes to RiskAssessment, RoutePlanner (invalidation), Communication.

### 7.4 VehicleTrackingAgent

- **Inputs:** GPS pings, route assignments, hazards/closures. **Outputs:** positions/ETAs, `vehicle.anomaly` (stall/deviation/offline/speeding), ETA-change events.
- **Tools:** VehicleService, RouteService (ETA, map-matching), geospatial utils. **LLM:** none - deterministic map-matching, stall timer, ETA = distance / expected speed adjusted by segment risk/closures.
- **Collaboration:** feeds OrderCoordination, RoutePlanner (replan), Communication (alerts); re-baselines on route changes.

### 7.5 SupplierInventoryAgent

- **Inputs:** inventory feeds/polls, demand signals, reservations/expiry. **Outputs:** available-to-promise view, `inventory.changed`, low-stock/expiry alerts, match proposals.
- **Tools:** SupplierService (query/reserve), consumption-rate projection.
- **LLM:** none core (explanations via Communication templates).
- **Collaboration:** responds to OrderCoordination queries (propose/counter); notifies RiskAssessment on critical shortage.

### 7.6 RoutePlannerAgent

- **Inputs:** stops, vehicle constraints, road graph+closures, hazard polygons/risk, time windows.
- **Outputs:** route (polyline, sequence, per-leg distance/duration/risk, ETAs), `route.computed`, replan diffs.
- **Tools:** **OSRM/GraphHopper** (closure=excluded, hazard=cost penalty prop. to severity), multi-stop optimiser (insertion+local search / OR-Tools-class solver), what-if evaluator.
- **LLM:** none for computation; optional "why this route" explanation from solver output.
- **Collaboration:** request/response with OrderCoordination (candidates); subscribes hazards, proactively replans + publishes diffs for Dispatcher approval.

### 7.7 OrderCoordinationAgent

- **Inputs:** orders, supplier proposals, vehicle availability/position/capability, route candidates/costs, priority/needed-by.
- **Outputs:** fulfilment plans (order->supplier(s)+vehicle(s)+route+schedule), reservations, assignments, escalations.
- **Tools:** Order/Supplier/Vehicle services, RoutePlanner requests, scoring optimiser (priority, distance, risk, consolidation, lead time).
- **LLM:** limited - negotiation drafts/escalation summaries from structured proposals; matching itself deterministic/explainable.
- **Collaboration:** central coordinator - queries SupplierInventory+RoutePlanner, negotiates, commits via services, hands tracking to VehicleTracking, escalates via Communication.

### 7.8 RiskAssessmentAgent

- **Inputs:** weather risk, closures, vehicle states, inventory, order priorities/deadlines, forecasts.
- **Outputs:** composite risk per area/route/order/supplier, priority-ranked risk board, `risk.changed`, priority-change recommendations.
- **Tools:** shared-state readers, versioned weighted scoring (Orchestrator-configurable weights).
- **LLM:** none - deliberately transparent weighted scoring for auditability, not LLM judgement.
- **Collaboration:** consumes Weather/Vehicle/Supplier/RoutePlanner; publishes to dashboard, OrderCoordination, Communication.

### 7.9 CommunicationAgent + AI Copilot

- **Inputs:** bus alerts/risk/order events, copilot user messages, briefing schedules.
- **Outputs:** alerts/notifications (in-app; email/SMS/WhatsApp pluggable), scheduled/on-demand summaries, copilot answers.
- **Tools:** LLM (hosted API behind provider interface) with **tool-calling over service APIs only** (read state; propose actions), notification providers, template renderer fallback.
- **LLM prompts:** system prompt fixes role ("operations copilot; answer only from tool results; cite entity ids; never invent numbers; propose, do not commit actions") + per-task templates (summary/alert/after-action). Prompts versioned/logged. Guardrails: tool allow-list, no SQL, invented-entity/number checks, human-confirm before commit.
- **Collaboration:** subscribes broadly, serves alerts+copilot; narrates structured facts from other agents - does not sense/decide.
- **Copilot rule:** chat is read-only; implied actions ("reroute...") return proposal card (diff+rationale+risk) confirmed by permitted user before services commit it (FR-42).

### 7.10 LearningAgent

- **Inputs:** completed deliveries/routes/outcomes, demand+weather history (offline data). **Outputs:** proposals only in MVP (route-cost policies, demand forecasts, evaluation reports) to Orchestrator; **no live control**.
- **Tools:** offline analytics/ML (bandit/RL policy evaluation, forecasting). **LLM:** optional report drafting from metrics.
- **Collaboration:** batch consumer of logged history; promotion to live influence post-MVP, human-gated.

### 7.11 Collaboration Patterns & Autonomy

```mermaid
sequenceDiagram
    participant W as WeatherMonitor
    participant R as RiskAssessment
    participant RP as RoutePlanner
    participant OC as OrderCoordination
    participant S as SupplierInventory
    participant C as Communication
    W->>R: hazard.changed (new flood polygon)
    R->>RP: route.risk_raised (segment X)
    RP->>RP: replan avoiding polygon
    RP-->>OC: route alternatives + diffs
    OC->>S: confirm stock for revised ETAs
    OC-->>C: dispatcher proposal (approve reroute)
    Note over OC,C: Human approves -> OrderService commits -> audit
```

- Pub/sub monitoring; request/response with timeouts+correlation IDs; negotiation `propose->counter->accept/reject->escalate` (partial fulfilment, vehicle contention, ETA miss) max rounds/deadline then human (FR-27/31).

| Level | Meaning | Examples | MVP default |
|---|---|---|---|
| L0 Observe | Autonomous | Risk scores, positions, ETAs | On |
| L1 Recommend | Autonomous | Propose routes/matches, draft alerts | On |
| L2 Act (auto) | Configurable per action | Reserve stock, notify subscribers | Only within policy bounds after evidence |
| L3 Act (approved) | Human confirm | Commit route for moving vehicle, reprioritise, external notify | Default for commits |

---

## 8. Data Model

Postgres system of record (PostGIS), Redis mirrors hot fields (marked *). UUID ids; `created_at/updated_at`; `version` optimistic locking; `source` = simulation|live:<provider>. UTC timestamps; sim clock separate+labelled.

| Entity | Key fields |
|---|---|
| **User** | id, name, email, role (EMERGENCY_MANAGER, FLEET_DISPATCHER, SUPPLIER_ADMIN, ORCHESTRATOR, PUBLIC), jurisdiction scope, supplier link, auth subject, active |
| **Vehicle** | id, callsign, depot, capacity wt/vol, cargo constraints (cold-chain/hazmat), fuel/energy+level*, status* (EN_ROUTE, LOADING, STALLED, DELIVERED, OFFLINE), position lat/lon/heading/speed*, odometer, crew ref |
| **Supplier** | id, name, type (DEPOT/WAREHOUSE/LOCAL_VENDOR), location, hours, contact, feed config, active |
| **InventoryItem** | id, supplier, SKU/category (water/food/medicine/shelter/fuel), unit, on_hand, reserved, available-to-promise (computed), lead_time, expiry, updated_at/source, available/reserved* |
| **WeatherStation** | id, name, type (GAUGE/MET_API/SIMULATED), location, params (rainfall/river/wind/temp), last_reading* |
| **RoadSegment** | id, OSM refs, geometry, class, restrictions, status* (OPEN/CLOSED/RESTRICTED/FLOODED), risk*, source, valid_to |
| **HazardZone** | id, type (FLOOD/CYCLONE/WILDFIRE/HEAT/LANDSLIDE), polygon, severity 1-5, confidence, valid_from/to, source |
| **Alert** | id, type, severity, structured facts+rendered text, entity refs, status (ACTIVE/ACKED/RESOLVED), ack_by/at |
| **Order** | id, requester, destination (name+lat/lon, shelter/depot ref), lines items/qtys, priority 1-5, needed_by, status (REQUESTED/MATCHED/RESERVED/PICKED_UP/IN_TRANSIT/DELIVERED/CLOSED/ESCALATED), risk* |
| **Delivery** | id, order ref(s), vehicle, supplier(s), route ref, stops, actual pickup/delivery times+qtys, exceptions, status, confirmed_by |
| **AgentTask** | id, agent+version, type, trigger refs, input/output refs, status (PENDING/RUNNING/SUCCEEDED/FAILED/ESCALATED), rationale, confidence, model/prompt version, approved_by, timestamps |
| **AgentMessage** | id, correlation+causation id, from_agent, to/topic, type (event/propose/counter/accept...), typed JSON payload, created_at |
| **Route** *(supporting)* | id, vehicle/order refs, stop sequence, polyline, distance, duration, risk, solver version, status (PLANNED/ACTIVE/SUPERSEDED), supersedes ref |
| **AuditEvent** *(supporting)* | id, actor (user/agent), action, entity refs, before/after diff, rationale, timestamp - append-only |

Relationships: User<Alert(acks); Supplier<InventoryItem; Vehicle<Delivery>Order(supplier via Delivery); Vehicle<Route>RoadSegment; HazardZone overlays segments/vehicles; AgentTask<AgentMessage; Alert->zone/order/vehicle refs. Reservations transactional in Postgres (FR-14), Redis mirrors available qty.

---

## 9. Tech Stack & Rationale

| Layer | Choice (MVP) | Rationale | Alternative considered |
|---|---|---|---|
| Frontend | React + TypeScript, Vite | Fast dev, huge ecosystem, type safety shared with Node option | Vue/Svelte (smaller ecosystem here) |
| Styling/UI | Tailwind CSS + headless primitives | Speed, consistent tokens, no CSS-in-file sprawl | MUI/Bootstrap (heavier, less custom ops look) |
| Map | Leaflet (abstraction) -> Mapbox GL JS | Leaflet light/OSS for MVP; Mapbox vector/3D when polish needed; abstraction prevents lock-in | Google Maps (licensing/cost, less custom hazard styling) |
| Realtime | WebSocket (+SSE fallback) | Bidirectional (copilot, acks), standard | Polling (latency), Socket.IO (vendor protocol, harder scale) |
| Backend | FastAPI XOR Node/Express - Phase 0 ADR, ONE stack | FastAPI: Python agent/ML ecosystem. Node/TS: shared types with frontend. Pick one deliberately | Polyglot both (two hiring/toolchain burdens) |
| API style | REST + OpenAPI; WS for realtime | Contract-first, generated clients/tests | GraphQL-only (overhead for ops CRUD) |
| Message bus | NATS (JetStream) + in-process pub/sub adapter | Lightweight, persistent streams, subjects fit topics; in-process for zero-infra dev | Kafka (heavier ops), RabbitMQ (less stream fit), Redis pub/sub only (durability) |
| DB | PostgreSQL + PostGIS | Relational integrity (orders/reservations), geospatial native, proven | MySQL (weaker geo), Mongo (integrity/reservations harder) |
| Cache/state | Redis | Positions, risk, locks, streams, rate limits; agent working state | Memcached (no persistence/streams) |
| Routing | OSRM and/or GraphHopper self-hosted on OSM | Cost, offline, custom hazard weights/exclusions | Mapbox/Google routing (cost/API dependency; pluggable later) |
| Optimiser | OR-Tools-class / heuristic insertion+local search | Multi-stop sequencing, explainable constraints | Pure greedy (poor multi-stop), commercial solver (cost) |
| LLM | Hosted API behind provider interface + template fallback | Capability now, no training burden; fallback resilience | Self-host only (quality/ops burden MVP); single-vendor lock-in (avoid) |
| Auth | OIDC/OAuth2 provider (or JWT MVP) | Standard, RBAC/SSO-ready for agencies | Custom auth (security risk) |
| Containers/CI | Docker, Docker Compose -> Kubernetes; GitHub Actions CI/CD | Dev/prod parity, pilot portability, K8s hardening path | Bare-metal/VM (drift), serverless-only (long-lived WS/agents fit poor) |
| Observability | Prometheus/Grafana, structured logs, tracing | Agent lag/health, route latency, alert SLOs | Ad-hoc logs only |
| Testing | pytest/Jest-Vitest, Playwright E2E, simulation scenario tests | Agent determinism + UI critical flows | Manual only (unacceptable) |

Decision rule: every row above that is marked ADR-choice gets a short ADR in Phase 0 (context, options, decision, consequences) - no silent defaults.

---

## 10. Implementation Roadmap (Phases & Milestones)

Durations assume small focused team (see Sec.12); phases overlap where dependencies allow (e.g., frontend shell starts Phase 2).

### Phase 0 - Project Scaffolding, CI/CD, Dev Environment, ADR Log (Weeks 1-2)

- **Deliverables:** monorepo layout (frontend/, services/, agents/, simulation/, infra/); Docker Compose dev stack (Postgres/PostGIS, Redis, NATS, routing stub); CI (lint/typecheck/unit-test/build on PR); pre-commit hooks; env/secrets template; OpenAPI + bus-schema conventions; ADR log seeded (backend stack, bus, map, routing, LLM provider, auth); README + run/test/lint commands; simulation-mode labelling convention.
- **Dependencies:** none. **Exit criteria:** new dev productive <1 day; CI green on skeleton; ADRs accepted for backend/bus/map.

### Phase 1 - Data Simulation & Ingestion (Weeks 3-5)

- **Deliverables:** region OSM extract + road graph seed; weather sim (scenario, clock, seed) + WeatherService normalisation; vehicle sim (GPS along graph, stalls) + VehicleService; supplier/inventory sim + SupplierService with reservations; hazard polygons + RoadSegment status overlays; seed data (suppliers, shelters, vehicles, orders); ingestion adapters interfaces (sim now, live later); contract tests for all feeds.
- **Dependencies:** Phase 0. **Exit:** replayable scenario (cyclone/flood) drives live feeds end-to-end into Postgres/Redis/bus.

### Phase 2 - Agent Core Framework + 3 Core Agents (Weeks 5-8)

- **Deliverables:** NATS + in-process bus adapters, typed message schemas, correlation IDs, DLQ/retry/idempotency; BaseAgent class, tool registry, policy/config, audit hooks (AgentTask/Message persisted); shared-state helpers (Redis); **WeatherMonitorAgent, VehicleTrackingAgent, SupplierInventoryAgent**; AgentOrchestrator health/pause API; structured logging/tracing/metrics skeleton.
- **Dependencies:** Phase 1 schemas/feeds. **Exit:** hazard event -> risk/alert published; GPS -> ETA+stall detection; inventory change -> low-stock alert; all audit-logged and replayable.

### Phase 3 - Route Planning & Order Coordination + Integration (Weeks 8-11)

- **Deliverables:** OSRM/GraphHopper deployment with hazard-weighted profiles; **RoutePlannerAgent** (multi-stop, what-if, replan diffs); **OrderCoordinationAgent** (matching, split/consolidated, scheduling, negotiation, escalation, reservations); **RiskAssessmentAgent**; OrderService lifecycle complete; integration tests (order->match->route->pickup->deliver in sim); approval flow API (propose->approve->commit).
- **Dependencies:** Phase 2 agents/bus. **Exit:** synthetic multi-order/multi-stop scenario fulfilled autonomously (L1 proposals) with human approval; forced closure triggers replan+diff.

### Phase 4 - Frontend Dashboard (Weeks 10-14, overlaps Phase 3)

- **Deliverables:** React/TS/Vite/Tailwind shell, map (Leaflet abstraction, layers/toggles), WS/SSE live store; orders board, fleet panel, inventory panel, risk board; alert timeline (+ack); entity drawers with agent rationale; role-tailored homes; public read-only view; simulation controls+banner; accessibility pass (list equivalents, keyboard); Playwright E2E critical flows.
- **Dependencies:** Phase 1 APIs (early), Phase 2 events (live feeds), Phase 3 approvals. **Exit:** dispatcher/manager workflows fully operable in browser against sim; public view data-safe.

### Phase 5 - AI Copilot & Communication Hardening (Weeks 13-16)

- **Deliverables:** **CommunicationAgent** (summaries scheduled/on-demand, after-action, notification fan-out in-app + pluggable channels); copilot chat (tool-calling over service APIs, cited answers, proposal cards, streaming); **LearningAgent** v1 offline (demand forecast + route-policy evaluation reports, Orchestrator review UI/API - no live control); prompt/version registry, guardrail tests (injection, invented numbers, tool allow-list); template fallbacks.
- **Dependencies:** Phases 2-4 (state, events, UI surfaces). **Exit:** copilot answers 20-scripted operational questions correctly from live sim state; unsafe action requests correctly become proposals, never silent commits; LLM-down fallback still delivers summaries.

### Phase 6 - Hardening, Testing, Deployment, Monitoring, Docs (Weeks 15-18)

- **Deliverables:** Docker production images + K8s manifests/Helm (or Compose pilot profile); load/perf tests vs NFR Sec.5 (200 vehicles, fleet replan); chaos/failure drills (kill agent/bus lag/LLM down); security review + dependency/container scanning, pen-test readiness; backup/restore drill (RPO/RTO); observability dashboards+alerts runbooks; user docs, operator runbook, training scenario pack, after-action template; pilot go/no-go checklist (simulation->limited live adapters).
- **Dependencies:** all prior. **Exit:** MVP acceptance demo (Sec.1.5) passed; restore drill passed; known-issue list with owners.

---

## 11. Risks & Mitigations

| Category | Risk | Impact | Mitigation |
|---|---|---|---|
| Technical | Weather/routing API rate limits/cost/outage | Stale hazards, failed routes | Cache+poll intervals, self-hosted OSRM/GraphHopper, provider abstraction, stale-data banners, simulation fallback in dev/demo |
| Technical | LLM hallucination (invented numbers/routes/entities) | Wrong decisions, danger | Numbers only from tools; cited entity ids; deterministic core agents; proposal-not-commit pattern; guardrail test suite; template fallback |
| Technical | Real-time sync divergence (bus/Redis/Postgres/WS client) | Double-book, phantom vehicles | Single-writer per domain (services), transactional reservations, idempotency keys, versioned entities, lag monitors, periodic reconciliation jobs |
| Technical | Routing engine performance on large replan | Late alerts | Incremental replan, time-boxed solver, precomputed hazard weights, load tests Phase 6 |
| Technical | Map/routing data quality (OSM gaps) | Impossible/unsafe routes | Region data audit Phase 1, manager no-go/manual closures, driver confirm flow, uncertainty surfaced |
| Data/Operational | Poor live data quality (stale GPS, wrong stock) | Bad matches/ETAs | Confidence+freshness on every datum, anomaly detection, supplier feed health alerts, sim/live parity contracts |
| Operational | Supplier onboarding friction (ERP variety, trust) | Empty inventory view | CSV/REST/SFTP adapters + admin UI first, phased onboarding, reserve/confirm human-in-loop, value-first pilot supplier |
| Operational | Agency adoption/process mismatch | Platform bypassed | Role-tailored workflows, approval patterns mirroring command structure, training scenario pack, pilot with one district/depot |
| Organisational | Accountability for agent decisions unclear | Legal/trust risk | L3 human approval default, full audit (NFR-A), named Orchestrator role, after-action reviews, clear "agent proposes, human accountable" policy |
| Organisational | Connectivity/power in disaster zones | Field data gaps | Store-and-forward design, graceful degradation, low-bandwidth/aggregated views, offline app roadmap |
| Security | Public view leaks operational data; prompt injection | Harm/misuse | Aggregated delayed public feed, AuthZ tests, tool allow-list, injection test suite, pen-test gate |

Top residual risks to review weekly: live-data shape surprise (mitigate via adapter contracts), LLM behaviour drift (pin versions, regression prompts), and approval latency becoming bottleneck in real ops (measure, tune L2 bounds with evidence).

---

## 12. Timeline Estimate

Assumes core team: 1 tech lead/architect, 2 backend/agent engineers, 1 frontend engineer, 1 ML/agent engineer (part-time to full in Phases 2-5), QA/DevOps part-time; product/ops stakeholder 0.5. Adjust linearly for smaller teams (extend Phases 3-5).

| Phase | Weeks | Calendar (indicative) | Cumulative |
|---|---|---|---|
| 0 Scaffolding/CI/ADRs | 1-2 | Wk 1-2 | 2 |
| 1 Simulation & ingestion | 3-5 | Wk 3-5 | 5 |
| 2 Agent core + 3 agents | 6-8 | Wk 5-8 | 8 |
| 3 Routing + order coordination + Risk agent | 9-11 | Wk 8-11 | 11 |
| 4 Frontend dashboard | 12-14 | Wk 10-14 (overlap) | 14 |
| 5 AI copilot + Communication/Learning agents | 15-16 | Wk 13-16 (overlap) | 16 |
| 6 Hardening/testing/deploy/docs | 17-18+ | Wk 15-18 | ~18 (range 16-20) |

```mermaid
gantt
    title MVP Timeline (~18 weeks)
    dateFormat  YYYY-MM-DD
    section Foundation
    Phase 0 Scaffolding/CI/ADR       :p0, 2026-01-05, 2w
    section Data
    Phase 1 Simulation/Ingestion     :p1, after p0, 3w
    section Agents
    Phase 2 AgentCore+3Agents        :p2, after p1, 4w
    Phase 3 Route+OrderCoordination  :p3, after p2, 4w
    section Experience
    Phase 4 Dashboard                :p4, after p2, 5w
    Phase 5 Copilot/Comms/Learning   :p5, after p3, 4w
    section Release
    Phase 6 Hardening/Deploy/Docs    :p6, after p5, 3w
```

Milestone gates: M0 ADR+CI green (Wk2) - M1 sim scenario live (Wk5) - M2 agents audit-replayable (Wk8) - M3 autonomous fulfilment in sim (Wk11) - M4 dashboard operable (Wk14) - M5 copilot guardrails pass (Wk16) - M6 pilot-ready (Wk18).

Contingency: 2-week buffer inside 16-20 range absorbs routing-engine tuning or live-adapter surprises; scope-shed order if compressed: FR-21 what-if, FR-39 role homes polish, FR-43 extra channels, LearningAgent v1 depth (keep reporting stub).

---

## 13. How AI Is Used To Build This

AI-assisted development accelerates the build; humans own architecture, safety and approvals. AI output is treated as untrusted draft until tests/review pass - same discipline the product applies to its own agents.

| Practice | How used | Guardrails / artefacts |
|---|---|---|
| Code generation (GitHub Copilot / Cursor-class assistants) | Boilerplate services/agents/UI, adapter scaffolding, test stubs, migrations, infra manifests; engineers prompt with repo context + accept/edit/reject | Human review on every PR; no auto-merge; lint/typecheck/tests gate CI (Phase 0) |
| Automated test generation | Unit/contract tests for agents (deterministic cores), scenario tests from sim scripts, Playwright flows, copilot guardrail/abuse cases (injection, invented numbers) | Golden/scenario tests reviewed; coverage targets per service; flaky-test quarantine process |
| Architecture Decision Records via LLM | LLM drafts ADR options/trade-offs (backend stack, bus, map, routing, LLM provider) from constraints; humans decide+record rationale | ADR log (Phase 0) is human-signed; LLM drafts never merged as decision without owner |
| Code review agent | Automated PR review: security smells, secrets, unsafe LLM-tool patterns, missing audit/idempotency in agent code; summarises diffs | Findings are advisory; human approver accountable; allow/block rules in CI |
| Documentation generation | README/runbooks/API docs from OpenAPI+code, after-action templates, training materials from scenarios; kept in sync via doc-generation in CI | Human tech-write pass; docs versioned with code |
| Synthetic data generation for simulation | LLM-assisted scenario authoring (cyclone tracks, supplier profiles, order waves) structured-validated into sim seeds; anomaly injection scripts | Schema validation, seed reproducibility, labelled synthetic/simulation everywhere (FR-48) |
| Agent prompt engineering | Prompt drafts + eval question sets for CommunicationAgent/copilot generated, then human-curated; versioned prompt registry | Eval suite gates prompt/model changes in Phase 5; regression prompts pinned (NFR-A3) |
| Triage & planning | Issue drafting, risk-register drafts (Sec.11), estimate sanity-checks, meeting-to-ticket transforms | Human owner per item; estimates re-validated at phase gates |

Anti-patterns explicitly avoided: LLM-generated code merged unreviewed; LLM as source of operational numbers in the product; training/prompt data containing secrets or real PII; AI-generated tests asserted without checking they test the right behaviour (mutation spot-checks on agent cores).

---

## 14. Appendices

### A. Glossary

| Term | Meaning |
|---|---|
| AgentTask / AgentMessage | Auditable unit of agent work / typed inter-agent communication (Sec.8) |
| Available-to-promise | On-hand minus reserved minus safety/expiry holds |
| Hazard polygon | GeoJSON/PostGIS polygon with severity/confidence/validity |
| L0-L3 autonomy | Observe / Recommend / Act-auto / Act-approved (Sec.7.11) |
| NATS JetStream | Persistent streaming mode chosen for bus durability |
| Sim clock | Explicit simulated time source, labelled, never confused with wall clock |

### B. Requirement Traceability (summary)

FR-1..5 -> WeatherMonitor (Phase 1-2); FR-6..10 -> VehicleTracking (1-2); FR-11..15 -> SupplierInventory (1-2); FR-16..21 -> RoutePlanner (1,3); FR-22..27 -> OrderCoordination (3); FR-28..33 -> Agent core/Orchestrator (2-3); FR-34..39 -> Dashboard (4); FR-40..44 -> Communication/Copilot (5); FR-45..48 -> Alerts/Audit/Admin across 2-6. LearningAgent (7.10) has no MVP FR beyond offline proposals - intentional.

### C. Open Decisions for Phase 0 (ADR backlog)

1. Backend stack FastAPI vs Node/Express (recommendation owner: tech lead, Wk1).
2. Map default Leaflet vs Mapbox GL timing; basemap tile source/licensing.
3. Routing engine OSRM vs GraphHopper (profile/hazard-weight extensibility test).
4. LLM provider(s), model routing, data-retention terms; fallback summariser scope.
5. Region for OSM extract + scenario geography; data licences.
6. Identity provider vs built-in JWT for pilot; agency SSO path.
7. Public-view aggregation/delay policy (with Emergency Manager stakeholder sign-off).

### D. Definition of Done (per phase)

Code merged with tests + audit hooks where agent-related; docs/runbook updated; demo script runnable; no open Must-FR for that phase; simulation labelling intact; ADR updated if decision changed.

---
*End of PLAN.md v1.0 - 2026-12-10*
