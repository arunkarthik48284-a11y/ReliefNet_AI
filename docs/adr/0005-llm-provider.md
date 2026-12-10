# ADR-0005: LLM provider

Status: PROPOSED

## Context

The AI copilot and CommunicationAgent need a hosted LLM behind a provider interface, with a rule-based/template fallback summariser (PLAN Sec.6.6, Sec.7.9). Vendor, cost and data-retention terms are an App.C-4 open decision (Week 2). Nothing operational in Phase 0 depends on a live LLM.

## Options considered

1. **Provider interface + template fallback only, no vendor SDK in Phase 0.** Vendor/cost/retention decided Wk2 (App.C-4); nothing operational depends on it.
2. **Pick a vendor SDK now** - pins cost/retention/quality terms prematurely; single-vendor lock-in (avoid).
3. **Self-host small model now** - quality/ops burden; only as later option.

## Decision

Define the provider interface + template fallback only in Phase 0. No vendor SDK. Vendor selection (hosted API vs self-hosted, model routing, retention terms) is decided in Week 2 (App.C-4); the SDK is pinned then.

## Consequences

### Positive
- No premature vendor lock-in; cost/retention negotiated deliberately.
- Template fallback guarantees summaries/alerts work with `LLM_PROVIDER=none`.
- Core agents are deterministic (PLAN Sec.7.2): LLM is used mainly by CommunicationAgent, so Phase 0 progress is unaffected.

### Negative
- Copilot is a stub until Phase 5 (by design).
- Interface must be designed to accommodate streaming + tool-calling later without rewrites.

### Risks / follow-ups
- Guardrails (tool allow-list, no SQL from LLM, invented-number checks, human-confirm before commit) are Phase 5 deliverables (NFR-SEC4).
- Numbers always come from tools, never the LLM (Sec.7.2) - interface design must enforce this.

