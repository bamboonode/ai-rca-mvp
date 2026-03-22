# Gap Analysis: Current MVP vs v2 Blueprint

This document compares the current implementation in [`src/ai_rca_mvp/`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp) against the v2 requirements in [`docs/ai-rca-srs-v2.md`](/Users/georgetsang/git-workspace/ai-rca-mvp/docs/ai-rca-srs-v2.md) and [`docs/blueprints/ai-rca-blueprint-v2.yaml`](/Users/georgetsang/git-workspace/ai-rca-mvp/docs/blueprints/ai-rca-blueprint-v2.yaml).

## Summary

The current MVP implements a real but intentionally narrow slice of the target platform:

- Implemented end to end: incident intake, incident normalization, minimal planning, mock evidence collection, deterministic sanitization, sanitized evidence summarization, and hypothesis generation.
- Implemented as scaffolding only: separate stores for raw and sanitized evidence, a minimal state machine, prompt loading, trace entries, and connector abstractions.
- Missing for v2: problem use case identification, troubleshooting pack loading, anomaly extraction as a first-class step, hypothesis ranking, validation planning and execution, scoring, acceptance and refinement loops, reporting, knowledge capture, bulk recurring-error analysis, checkpoint and resume, and full audit and governance coverage.

In short, the MVP proves the sanitization-first workflow shape, but it stops around `HYPOTHESES_GENERATED` while the v2 blueprint expects a full RCA lifecycle.

## What Is Implemented Well

### 1. Sanitization-first orchestration

The strongest alignment with the blueprint is the rule that AI-facing reasoning only receives sanitized inputs.

- Intake description is sanitized before incident normalization in [`workflow.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/orchestration/workflow.py#L41).
- Raw connector evidence is sanitized before summarization or hypothesis generation in [`workflow.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/orchestration/workflow.py#L65).
- The reasoning adapter re-checks payload safety before using sanitized inputs in [`adapter.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/reasoning/adapter.py#L20), [`adapter.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/reasoning/adapter.py#L54), and [`adapter.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/reasoning/adapter.py#L91).
- The sanitization engine already supports redaction, stable tokenization, IP generalization, SQL literal parameterization, and fail-closed checks in [`engine.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/sanitization/engine.py).

This is a meaningful subset of FR-15 through FR-21 and one of the most important architectural constraints in the v2 blueprint.

### 2. Core MVP workflow path

The implemented happy path covers these blueprint states:

- `INCIDENT_RECEIVED`
- `INCIDENT_NORMALIZED`
- `PLAN_CREATED`
- `DATA_COLLECTED`
- `DATA_SANITIZED`
- `EVIDENCE_SUMMARIZED`
- `HYPOTHESES_GENERATED`

That path is encoded in [`state_machine.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/orchestration/state_machine.py) and executed in [`workflow.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/orchestration/workflow.py).

### 3. Schema foundation

The repo already has a reasonable typed model layer for the early workflow stages:

- Incident intake and contract models in [`incident.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/models/incident.py)
- Evidence and summary models in [`evidence.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/models/evidence.py)
- Hypothesis and workflow output models in [`reasoning.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/models/reasoning.py)
- Workflow state models in [`workflow.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/models/workflow.py)

This gives the project a solid base for extending into the missing v2 states without having to redesign the whole API contract first.

### 4. API and connector skeleton

- REST API support exists in [`app.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/app.py) and [`routes.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/api/routes.py).
- Separate mock connectors exist for Prometheus, ElasticSearch, and relational database in [`connectors/`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/connectors).
- The database connector explicitly defaults to read-only mode in [`database.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/connectors/database.py#L14).
- Separate raw and sanitized stores exist in [`evidence_store.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/storage/evidence_store.py).

This matches the intended modular shape even though the implementations are still mock and in-memory.

## Partial Alignment

### 1. Incident intake and normalization

Partial:

- The API accepts a structured incident contract precursor through [`WorkflowRequest`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/models/incident.py#L55) and normalizes it into [`IncidentContract`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/models/incident.py#L24).
- Inferred fields are supported at least minimally through `inferred_fields`.

Gap:

- v2 requires multiple intake sources such as tickets, alerts, events, manual prompts, and APIs. The MVP exposes only a single API shape.
- The normalization path does not derive or infer much beyond missing dependencies.

### 2. Investigation planning

Partial:

- A plan is generated in [`adapter.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/reasoning/adapter.py#L39).
- The plan includes metric, log, and database queries plus basic constraints and guardrails.

Gap:

- v2 expects richer planning around required data sources, evidence priorities, expected dependencies, investigation constraints, and next-best-step selection.
- Planner logic is deterministic and consolidated into one mock adapter, not a planner role with prompt-managed structured outputs.

### 3. Evidence collection and normalization

Partial:

- All three required data-source categories are represented.
- A common evidence model exists with `timestamp`, `source_system`, `component`, `correlation_key`, `severity`, and `payload`.

Gap:

- Connectors are fixtures, not real query adapters.
- v2 connector capabilities such as range queries, label filtering, aggregations, grouping, baseline comparison, and time-window comparison are not implemented.
- The common evidence model does not yet explicitly preserve statistical summaries, extraction confidence, or richer correlation identities expected by FR-13 and FR-14.
- Database evidence coverage is narrower than v2. The blueprint expects sessions, lock waits, plan regressions, business activity queries, and other patterns beyond the single mock slow-query example.

### 4. Sanitization policy and quality controls

Partial:

- YAML policy loading exists in [`policy.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/sanitization/policy.py).
- Stable tokenization is implemented within a single process run.
- Raw and sanitized evidence stores are separated.

Gap:

- The active engine is still mostly hard-coded regex logic, not fully policy-driven classification and masking.
- The quality check only scans a subset of sensitive classes after replacement.
- v2 requires broader coverage including customer names, business identifiers, pod names, URLs with confidential parameters, cookies, secrets, and free-text identifiers. The current engine covers some but not all of that surface.
- Stable alias mapping is not durable across runs because token maps live only in memory.
- The blueprint calls for `fail_if_forbidden_data_remains`; the MVP approximates this, but not across the full sensitive-data taxonomy.

### 5. Reasoning layer structure

Partial:

- Prompt-loading utility exists in [`prompts.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/reasoning/prompts.py).
- Output schemas exist for summaries and hypotheses.
- The current adapter preserves the "sanitized inputs only" contract.

Gap:

- There is no real LLM provider connector, model routing, retry control, timeout control, or schema-enforced external response handling.
- The blueprint’s planner, analyst, hypothesis, validator, and reporter roles are collapsed into one deterministic class in [`adapter.py`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/reasoning/adapter.py).
- Prompt templates are not the active driver of behavior.

## Major v2 Gaps

### 1. Missing workflow states after hypothesis generation

The current state machine ends at `HYPOTHESES_GENERATED` plus `FAILED`. It does not implement these v2 states:

- `HYPOTHESES_RANKED`
- `VALIDATION_PLANNED`
- `VALIDATION_EXECUTED`
- `MEASUREMENT_COMPLETED`
- `SCORE_UPDATED`
- `ROOT_CAUSE_ACCEPTED`
- `ROOT_CAUSE_REJECTED`
- `LOOP_REFINED`
- `BULK_ANALYSIS_COMPLETED`
- `REPORT_GENERATED`
- `KNOWLEDGE_CAPTURED`
- `WAITING_FOR_HUMAN_APPROVAL`

This is the largest architectural gap because many downstream features depend on those states existing as first-class orchestration steps.

### 2. Problem use case registry and troubleshooting packs

The v2 blueprint adds a full problem-use-case layer. None of this exists in the current codebase:

- Problem use case registration
- Use-case identification from incident signals
- Troubleshooting pack loading
- Pack-fit scoring and ranking
- Pack inheritance or composition
- Case-specific query templates, hypotheses, validation rules, and acceptance criteria

This is a major v2-specific delta versus the older blueprint and is one of the biggest missing capability areas.

### 3. Anomaly extraction and ranking pipeline

There is an [`Anomaly`](/Users/georgetsang/git-workspace/ai-rca-mvp/src/ai_rca_mvp/models/evidence.py#L42) schema, but anomalies are only embedded as strings inside the evidence summary. There is no separate:

- anomaly extraction step
- ranked anomaly list output
- anomaly severity and impact scoring pipeline
- transition into `ANOMALIES_IDENTIFIED`

### 4. Hypothesis ranking, validation, and scoring

The MVP generates hypotheses but does not yet implement the decision-making loop that turns them into an RCA:

- No hypothesis ranking output with reasons for ordering
- No validation-plan schema
- No execution of observational validation
- No measurement before and after validation
- No scoring engine
- No acceptance thresholds
- No acceptance or refinement loop

Without this, the system can suggest possibilities but cannot justify an accepted root cause.

### 5. Reporting and knowledge capture

There is no implementation yet for:

- Final RCA report generation
- Executive summary generation
- Learning artifact capture
- Bulk summary report generation

That means the current system produces investigation artifacts, not a finished RCA package.

### 6. Bulk recurring-error analysis

Bulk analysis is entirely absent from the current MVP. Missing pieces include:

- ingestion of repeated occurrences
- clustering and grouped analysis
- group-level hypothesis evaluation
- aggregated summary generation
- `BULK_ANALYSIS_COMPLETED` workflow support

This is another major v2 expansion beyond the earlier MVP scope.

### 7. Audit, governance, and resumability

The blueprint expects auditable and resumable execution. The MVP currently has only lightweight trace entries.

Missing capabilities:

- audit log capture for workflow and connector actions
- prompt and response traceability
- policy decision logging
- checkpoint and resume
- retry and timeout management
- durable workflow state persistence

### 8. Human approval and controlled intervention

The v2 blueprint includes optional change execution and explicit waiting-for-approval behavior. The MVP has none of this:

- no human approval gate
- no intervention candidate model
- no change execution connector
- no rollback workflow
- no state transition into `WAITING_FOR_HUMAN_APPROVAL`

## Capability-by-Capability Assessment

| Capability Area | Current MVP Status | Notes |
| --- | --- | --- |
| REST API | Implemented | One `/workflows/run` flow exists |
| CLI | Missing | Blueprint lists CLI as a supported interface |
| Incident intake | Partial | Single API request shape only |
| Incident normalization | Partial | Minimal inference logic |
| Planning | Partial | Deterministic minimal plan only |
| Prometheus connector | Partial | Mock only |
| ElasticSearch connector | Partial | Mock only |
| Database connector | Partial | Mock only, read-only default present |
| Evidence normalization | Partial | Common model exists, metadata is still thin |
| Sanitization engine | Partial | Good base, not full v2 taxonomy or policy depth |
| Raw vs sanitized evidence stores | Partial | Separate but in-memory only |
| Problem use case registry | Missing | No registry or selection logic |
| Troubleshooting packs | Missing | No load or pack composition support |
| Evidence summarization | Implemented | Deterministic and sanitized-input-only |
| Anomaly extraction | Missing | Schema exists but step does not |
| Hypothesis generation | Implemented | Deterministic and capped by `max_hypotheses` |
| Hypothesis ranking | Missing | No ranking output or reasons |
| Validation planning | Missing | Not modeled yet |
| Validation execution | Missing | Not modeled yet |
| Measurement | Missing | Not modeled yet |
| Scoring engine | Missing | Not modeled yet |
| RCA acceptance loop | Missing | Not modeled yet |
| Bulk analysis | Missing | Entire capability absent |
| Report generation | Missing | Not modeled yet |
| Learning capture | Missing | Not modeled yet |
| Audit and governance | Partial | Trace entries only |
| Checkpoint and resume | Missing | No persistence or resume support |
| Human approval workflow | Missing | No approval state or guardrail workflow |
| LLM provider connector | Missing | Mock adapter only |

## Key Risks If v2 Is Built Directly on the Current MVP

- The orchestrator currently assumes a straight-line happy path. Extending it into loops, approvals, bulk analysis, and resumable execution will likely require restructuring `WorkflowOrchestrator`, not just appending steps.
- The reasoning layer is intentionally monolithic and mock-based. Moving to role-based prompts and structured outputs will require a cleaner separation between planner, analyst, hypothesis, validator, and reporter concerns.
- The sanitization engine is the right architectural anchor, but today it mixes classification, transformation, and quality control in one place. Scaling to the full policy surface will become harder without a more explicit policy model.
- In-memory evidence stores and token maps are sufficient for demos, but they block traceability, resumability, and durable stable alias mapping.
- Returning sanitized evidence directly in the API response is useful for debugging, but may not match the eventual audience, tenancy, or governance model.

## Recommended Next Steps

1. Extend the workflow model to include the missing post-hypothesis states, especially anomaly extraction, ranking, validation, scoring, and acceptance or refinement.
2. Introduce a dedicated problem use case registry and troubleshooting pack loader before adding more reasoning sophistication, because v2 behavior depends heavily on pack-driven logic.
3. Upgrade sanitization from regex-only heuristics toward policy-driven classification, broader sensitive-data coverage, stronger leak checks, and durable token mapping.
4. Replace the single mock reasoning adapter with a role-based reasoning interface that still supports mock backends first, but cleanly separates planner, analyst, hypothesis, validator, and reporter responsibilities.
5. Add persistence for workflow checkpoints, evidence stores, token maps, and audit logs so resumability and governance become possible.
6. Implement hypothesis ranking, validation planning, and scoring before report generation, because the reporting layer depends on those artifacts.
7. Add bulk recurring-error analysis after the single-incident decision loop is solid, since it builds on many of the same schema and scoring primitives.
