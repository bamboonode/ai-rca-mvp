# Architecture And Design Decisions

This file is the project decision register.

Use it to capture important architecture and design choices so later sessions can understand why the code looks the way it does, not just what changed.

## Recording Rule

Add an entry whenever we:

- choose one architecture approach over another
- introduce or reinforce an important design constraint
- define a durable interface or workflow contract
- intentionally defer a capability for MVP scope reasons
- make a tradeoff that future contributors should know about

Each entry should include:

- decision ID
- date
- status
- context
- decision
- rationale
- consequences

Suggested statuses:

- proposed
- accepted
- superseded
- deprecated

## ADR-001

- Date: 2026-03-22
- Status: accepted

### Context

The project handles enterprise incident and evidence data that may include sensitive business or infrastructure identifiers. The MVP also aims to use AI reasoning safely without leaking raw data.

### Decision

All AI-facing reasoning must operate on sanitized inputs only. Raw evidence and sanitized evidence remain separate, and sanitization must occur before normalization, summarization, hypothesis generation, ranking, or validation planning.

### Rationale

This is the most important architectural safety constraint in the repo. It reduces leakage risk, keeps reasoning behavior auditable, and aligns the implementation with the documented v2 blueprint.

### Consequences

- The sanitization engine is a first-class dependency of the workflow.
- Reasoning adapters must assert payload safety before processing.
- Prompt or model integrations added later must accept sanitized evidence only.
- Raw and sanitized evidence stores need to remain separate.

## ADR-002

- Date: 2026-03-22
- Status: accepted

### Context

The repo targets a production-minded RCA workflow, but the current implementation is intentionally MVP-scoped and not ready for real connector or execution risk.

### Decision

The MVP uses deterministic mock connectors and deterministic reasoning logic before introducing live LLM providers, real production integrations, or write-capable operations.

### Rationale

This keeps the early system testable, safe, and easier to reason about while the workflow contracts and schemas are still evolving.

### Consequences

- Current reasoning behavior is schema-shaped but deterministic.
- Connectors remain mock and read-only in practice.
- Later production integrations must preserve the same safety and contract boundaries.

## ADR-003

- Date: 2026-03-22
- Status: accepted

### Context

The state model already reflects the broader v2 lifecycle, but the original implementation only executed through `HYPOTHESES_GENERATED`. The next increment needed to extend the workflow without overreaching into full RCA automation.

### Decision

Extend the implemented flow one bounded slice further to:

`PROBLEM_USE_CASE_IDENTIFIED` fallback -> `EVIDENCE_SUMMARIZED` -> `HYPOTHESES_GENERATED` -> `HYPOTHESES_RANKED` -> `VALIDATION_PLANNED`

The fallback path continues without troubleshooting packs when none are available.

### Rationale

This adds meaningful downstream RCA structure while staying within a deterministic, testable MVP boundary. It also aligns the orchestrator more closely with the documented v2 state machine.

### Consequences

- The API response now includes ranked hypotheses and validation plans.
- The current implemented terminal point is `VALIDATION_PLANNED`.
- Validation execution, scoring, acceptance, reporting, and knowledge capture remain future work.

## ADR-004

- Date: 2026-03-22
- Status: accepted

### Context

Session context can be lost between turns, and earlier planning was not recoverable from the repository alone.

### Decision

Keep lightweight in-repo memory artifacts:

- [progress-log.md](/Users/georgetsang/git-workspace/ai-rca-mvp/docs/progress-log.md) for step lists and session progress
- this file for architecture and design decisions

### Rationale

This makes future work more resilient to context loss and helps maintain continuity across sessions.

### Consequences

- New plans should be logged in the progress log.
- Significant decisions should be added here as they are made.
