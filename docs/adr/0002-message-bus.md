# ADR-0002: Message bus

Status: PROPOSED

## Context

Agents, simulation and services communicate over typed pub/sub with correlation/causation IDs (PLAN Sec.6.5, Sec.7.2). Phase 0 must run with zero infra locally but provide durable delivery in production. Agents and services must not depend on a concrete broker implementation.

## Options considered

1. **NATS JetStream + in-process adapter** behind one `BusAdapter` protocol - zero-infra local dev; durable prod. Agents/services import protocol only.
2. **Kafka** - heavier ops; subjects less natural fit.
3. **RabbitMQ** - less stream fit.
4. **Redis pub/sub only** - no durability.

## Decision

NATS JetStream (`nats:2.11`, JetStream on) + in-process adapter, both behind a single `BusAdapter` protocol in `services/api/app/core/bus.py`. Agents and services import the protocol only.

## Consequences

### Positive
- Zero-infra local dev via in-process adapter; tests run without NATS.
- JetStream persistence, consumers, ack/retry/redelivery for at-least-once prod delivery.
- Broker swappable behind the protocol without touching feature code.

### Negative
- Two implementations to maintain (in-process + NATS).
- In-process adapter has no durability - dev/tests only.

### Risks / follow-ups
- Idempotent consumers required: duplicate delivery must not double-book stock/orders (NFR-R2).
- Topic naming: dotted `<domain>.<event>` (Sec.6.3); every message carries `correlation_id`, `causation_id`, `source`, `entity_version` - stubbed in `contracts/events.py` now, enforced Phase 2.

