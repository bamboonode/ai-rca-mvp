# Software Requirements Specification (SRS)

## AI Agent Automation Workflow for IT Root Cause Analysis

**Document Version:** 1.1
**Status:** Draft
**Purpose:** Define the functional and non-functional requirements for an AI-agent-based automation workflow that performs IT system root cause analysis using enterprise observability and operational data, while protecting sensitive information and supporting configurable business-aware troubleshooting packs.

---

## 1. Introduction

### 1.1 Purpose

This document specifies the requirements for a system that automates and accelerates root cause analysis for IT incidents by orchestrating AI agents and deterministic tools.

The system shall:

* collect evidence from Prometheus, ElasticSearch, and relational databases
* sanitize sensitive data before any AI reasoning step
* generate and rank root-cause hypotheses
* design and execute validation steps
* measure results against explicit acceptance criteria
* iterate until a root cause is accepted or the investigation budget is exhausted
* produce a final RCA report with evidence traceability and recommended actions
* support configurable business-aware troubleshooting packs for recurring error patterns
* support bulk recurring-error analysis and grouped root-cause findings

### 1.2 Scope

The system is intended for enterprise incident investigation workflows involving application, platform, infrastructure, database, and business-domain symptoms.

In scope:

* automated incident intake
* investigation planning
* evidence retrieval from metrics, logs, and databases
* evidence normalization and sanitization
* AI-assisted reasoning and planning
* deterministic validation execution and measurement
* root-cause confidence scoring
* RCA report generation
* knowledge capture for reuse
* configurable troubleshooting packs
* bulk recurring-error analysis and clustering

Out of scope for the initial release:

* unrestricted autonomous production changes
* unrestricted write access to production databases
* internet-dependent reasoning
* unsupervised self-modifying code
* replacement of existing observability platforms

### 1.3 Intended Audience

* Site Reliability Engineers
* Application Support Engineers
* Platform Engineers
* Database Administrators
* Incident Managers
* Architects
* Security and Compliance reviewers
* AI engineering teams implementing the workflow

### 1.4 Definitions and Abbreviations

* **RCA**: Root Cause Analysis
* **LLM**: Large Language Model
* **AI Agent**: A role-based AI component that performs a defined reasoning task
* **Incident Contract**: Structured representation of an incident
* **Sanitized Evidence**: Evidence with sensitive content redacted, tokenized, hashed, generalized, or renamed
* **Observational Validation**: Non-invasive validation using collected evidence only
* **Interventional Validation**: Controlled test that changes system behavior under policy guardrails
* **Problem Use Case**: A configurable business or technical troubleshooting scenario with its own domain context and investigation rules
* **Troubleshooting Pack**: A machine-readable definition of a Problem Use Case, including entities, hypotheses, correlation rules, query templates, and acceptance criteria
* **Bulk Recurring-Error Analysis**: The processing of many occurrences of the same problem type to identify grouped root-cause patterns

---

## 2. Overall Description

### 2.1 Product Perspective

The product is a workflow-driven RCA automation platform that combines deterministic execution with AI reasoning.

Core principle:

> No raw sensitive operational data shall be sent to external AI models. All AI reasoning must consume sanitized evidence only.

Logical pipeline:

1. Incident Intake
2. Investigation Planning
3. Data Collection
4. Evidence Sanitization
5. Problem Use Case Identification
6. Troubleshooting Pack Loading
7. Evidence Summarization
8. Anomaly Extraction
9. Hypothesis Generation
10. Hypothesis Ranking
11. Validation Planning
12. Observational Validation
13. Safe Intervention Selection
14. Measurement and Comparison
15. Hypothesis Scoring
16. Acceptance / Rejection / Refinement Loop
17. Bulk Analysis Summary (when applicable)
18. Final RCA Report
19. Learning Capture

### 2.2 Product Functions

The system shall support:

* incident normalization
* investigation planning
* Prometheus, ElasticSearch, and relational database access
* evidence normalization
* sensitive data sanitization with stable replacement
* AI-assisted evidence summarization
* anomaly extraction
* hypothesis generation and ranking
* validation planning
* deterministic validation execution
* before/after measurement
* root-cause scoring
* acceptance or rejection loop
* final report generation
* knowledge capture
* problem use case registration and selection
* troubleshooting pack loading
* case-specific and bulk recurring-error analysis

### 2.3 User Characteristics

Users are expected to understand enterprise observability, incidents, and operational workflows. The solution must present traceable reasoning and structured outputs suitable for technical and audit review.

### 2.4 Constraints

* Raw sensitive data must remain inside controlled boundaries.
* Database access must default to read-only.
* Intervention execution must be policy-controlled.
* All AI outputs must be schema-validated.
* The workflow must be resumable and auditable.

---

## 3. Specific Requirements

## 3.1 Functional Requirements

### 3.1.1 Incident Intake

**FR-1** The system shall accept incident input from manual prompts, tickets, alert payloads, event notifications, or APIs.
**FR-2** The system shall transform incident input into a structured Incident Contract containing at minimum: incident ID, service name, environment, symptom type, primary metric, suspected time window, affected scope, baseline comparison window, known dependencies, and investigation status.
**FR-3** The system shall support incomplete incident descriptions and explicitly mark inferred fields.

### 3.1.2 Investigation Planning

**FR-4** The system shall generate an initial investigation plan from the Incident Contract.
**FR-5** The investigation plan shall identify required data sources, metrics, log categories, database evidence, expected dependencies, constraints, and guardrails.

### 3.1.3 Evidence Collection

#### Prometheus

**FR-6** The system shall query Prometheus for latency, throughput, error rate, CPU, memory, GC indicators where available, throttling where available, connection pool metrics where available, downstream latency, and custom metrics if configured.
**FR-7** The system shall support instant queries, range queries, label filtering, and baseline vs incident comparison.

#### ElasticSearch

**FR-8** The system shall query ElasticSearch for error, warning, timeout, retry, connection failure, stack trace, correlation ID, deployment, and configuration-change evidence.
**FR-9** The system shall support keyword search, structured field search, aggregation, grouping, and time-window comparison.

#### Relational Database

**FR-10** The system shall support read-only access to one or more relational databases.
**FR-11** The system shall retrieve active sessions, long-running queries, lock contention, wait events, execution statistics, slow SQL, plan regressions, deadlocks, replication lag if applicable, and checkpoint or flush-related evidence where available.
**FR-12** Database access shall default to read-only mode.

### 3.1.4 Evidence Normalization

**FR-13** The system shall normalize raw evidence into a common evidence model.
**FR-14** The common evidence model shall preserve timestamps, source system, metric or log or query type, component identity, correlation identity, severity, statistical summaries, and extraction confidence.

### 3.1.5 Sensitive Data Sanitization

**FR-15** The system shall sanitize sensitive data before any AI reasoning step.
**FR-16** Sanitization shall support redaction, stable tokenization, hashing, generalization, field renaming, and SQL literal parameterization.
**FR-17** The sanitization engine shall detect and process at minimum customer names, emails, phone numbers, account/member IDs, booking/order/reference IDs, IP addresses, hostnames, pod names, URLs with confidential parameters, tokens, cookies, secrets, SQL literals, and free-text identifiers.
**FR-18** The sanitization process shall preserve relational meaning so repeated values map to stable aliases.
**FR-19** The system shall maintain separate stores for raw evidence and sanitized evidence.
**FR-20** The system shall support a configurable sanitization policy.
**FR-21** The system shall include a sanitization quality check that fails processing if forbidden data remains in sanitized evidence.

### 3.1.6 Problem Use Case Identification

**FR-22** The system shall support configurable problem use cases that define business-aware troubleshooting logic for recurring incident patterns.
**FR-23** Each problem use case shall be identifiable by a unique problem type ID.
**FR-24** The system shall identify an applicable problem use case based on incident input, observed symptoms, or explicit user selection.
**FR-25** The system shall support multiple problem use cases for the same high-level symptom and rank them by fit.

### 3.1.7 Troubleshooting Pack Loading

**FR-26** The system shall load a troubleshooting pack associated with the selected problem use case before hypothesis generation.
**FR-27** A troubleshooting pack shall allow definition of business symptom description, trigger conditions, relevant entities, correlation keys, relevant data sources, query templates, candidate hypotheses, ranking hints, validation rules, acceptance criteria, and reporting guidance.
**FR-28** The system shall allow new troubleshooting packs to be added through configuration or plugin registration without modifying the core orchestration logic.
**FR-29** The system shall support inheritance or composition of troubleshooting packs so that a new use case may extend an existing one.
**FR-30** The system shall support case-specific hypothesis generation, where hypotheses may be seeded, constrained, or replaced by the selected troubleshooting pack.

### 3.1.8 AI-Assisted Evidence Summarization

**FR-31** The system shall submit sanitized evidence to AI for cross-source summarization.
**FR-32** The summary shall identify evidence timeline, anomalies, temporal precedence, blast radius, contradictions, suspected dependency relationships, and where applicable, business transaction correlations defined by the troubleshooting pack.

### 3.1.9 Anomaly Extraction

**FR-33** The system shall derive ranked anomalies from sanitized evidence.
**FR-34** Each anomaly shall include anomaly ID, description, affected component, time range, evidence sources, severity, and suspected impact.

### 3.1.10 Hypothesis Generation

**FR-35** The system shall use AI to generate multiple competing root-cause hypotheses.
**FR-36** Each hypothesis shall include hypothesis ID, title, description, causal chain, impacted components, expected observations, falsifiers, required validations, and initial confidence score.
**FR-37** The system shall support configurable minimum and maximum hypothesis count.
**FR-38** The system shall support case-specific evidence correlation rules across database, ElasticSearch, and Prometheus.
**FR-39** The system shall support case-specific validation and root-cause acceptance criteria.

### 3.1.11 Hypothesis Ranking

**FR-40** The system shall rank hypotheses using AI reasoning plus explicit scoring rules, validation cost, operational risk, and troubleshooting-pack ranking hints.
**FR-41** The ranking output shall include the reason for ordering.

### 3.1.12 Validation Planning

**FR-42** The system shall generate a validation plan for each high-priority hypothesis.
**FR-43** Each validation plan shall include observational checks, required evidence queries, falsifier checks, optional intervention candidates, success criteria, rollback criteria, and expected information gain.

### 3.1.13 Observational Validation

**FR-44** The system shall execute non-invasive validations first.
**FR-45** Observational validations may include time-series correlation, lead-lag analysis, affected vs unaffected component comparison, before vs during comparison, log-template distribution changes, query latency comparisons, concurrency vs saturation relationships, and business transaction history correlation.

### 3.1.14 Safe Intervention Planning

**FR-46** The system shall support policy-controlled intervention proposals.
**FR-47** Allowed interventions shall be configurable and may include feature flag toggle, canary routing, traffic reduction, pool size change, timeout adjustment, rollback of recent deploy, and query plan test in non-production or canary scope.
**FR-48** The system shall not execute an intervention unless permitted by policy.

### 3.1.15 Measurement and Before/After Comparison

**FR-49** The system shall measure pre- and post-validation effects for a selected hypothesis.
**FR-50** The comparison shall support latency delta, error-rate delta, throughput delta, database metric delta, log signature delta, and residual anomaly delta.

### 3.1.16 Root-Cause Scoring

**FR-51** The system shall score candidate root causes against explicit acceptance criteria.
**FR-52** The score shall include symptom coverage, temporal precedence, cross-source agreement, falsifier survival, intervention confirmation, and residual anomaly reduction.
**FR-53** The scoring model shall be configurable.

### 3.1.17 Acceptance / Rejection / Refinement

**FR-54** The system shall accept a root-cause candidate only when configured thresholds are met.
**FR-55** If no hypothesis meets threshold, the system shall refine or split hypotheses, adjust investigation scope, request additional evidence, and continue the loop.
**FR-56** The system shall stop when a root cause is accepted, investigation budget is exhausted, iteration limit is reached, policy requires human review, or a critical data source is unavailable.

### 3.1.18 Bulk Recurring-Error Analysis

**FR-57** The system shall support bulk analysis mode, where a problem use case can be applied to many occurrences of the same symptom and produce grouped root-cause findings.
**FR-58** The system shall support bulk ingestion of repeated error events for the same problem type.
**FR-59** The system shall cluster occurrences by shared business and technical characteristics, including but not limited to entity keys, operation history, exception signature, component path, and timeline pattern.
**FR-60** The system shall perform group-level hypothesis evaluation to identify dominant root-cause patterns across many occurrences.
**FR-61** The system shall output both per-occurrence findings and aggregated summaries by root-cause category, confidence, and frequency.

### 3.1.19 Final RCA Report

**FR-62** The system shall generate a final RCA report using sanitized evidence.
**FR-63** The report shall include incident summary, investigation scope, evidence timeline, accepted root cause, rejected alternatives, validations performed, measured outcomes, mitigation actions, recommended preventive actions, and limitations or uncertainties.
**FR-64** In bulk analysis mode, the report shall also include grouped clusters, per-cluster counts, confidence levels, representative examples, and unresolved-case summaries.

### 3.1.20 Learning Capture

**FR-65** The system shall store reusable RCA patterns for future investigations.
**FR-66** Learned patterns may include trigger signals, key metrics, anomaly patterns, falsifiers, effective validation methods, mitigation playbook references, and troubleshooting-pack refinements.

## 3.2 Non-Functional Requirements

### 3.2.1 Security and Privacy

**NFR-1** Raw sensitive data shall never be sent to external LLMs.
**NFR-2** All credentials shall be stored using approved secret management.
**NFR-3** All data source access shall be authenticated and authorized.
**NFR-4** The system shall maintain audit logs for data access, sanitization actions, prompts, AI responses, scoring outputs, intervention proposals, and execution.
**NFR-5** The system shall support role-based access control.

### 3.2.2 Reliability

**NFR-6** The system shall degrade gracefully if one data source is unavailable.
**NFR-7** Failures in AI reasoning steps shall not corrupt raw evidence or investigation state.
**NFR-8** The workflow state shall be checkpointed and resumable.

### 3.2.3 Performance

**NFR-9** The system should provide an initial investigation plan within a configurable time target.
**NFR-10** The system should support bounded evidence retrieval windows.
**NFR-11** The system shall support configurable query limits and concurrency controls.
**NFR-12** In bulk recurring-error mode, the system shall support batched processing and partial-progress checkpointing.

### 3.2.4 Explainability

**NFR-13** Every AI-derived conclusion shall be traceable to supporting evidence.
**NFR-14** The system shall preserve prompt, response, and scoring history for audit and review.

### 3.2.5 Extensibility

**NFR-15** The system shall support pluggable connectors for LLM providers, databases, metrics platforms, logging platforms, and change-execution systems.
**NFR-16** The system shall allow addition of new validation strategies without redesigning the core workflow.
**NFR-17** The system shall allow addition of new problem use cases and troubleshooting packs without redesigning the core workflow.

---

## 4. AI / Agent Requirements

### 4.1 Agent Roles

**AR-1 Planner Agent**: incident framing, investigation planning, next-step selection, and problem use case identification
**AR-2 Analyst Agent**: evidence summarization, anomaly extraction, cross-source correlation, and business transaction correlation
**AR-3 Hypothesis Agent**: generate competing hypotheses, define causal chains, identify falsifiers, and apply troubleshooting-pack hypothesis strategy
**AR-4 Validator Agent**: design validations, interpret outcomes, recommend continuation or acceptance, and perform cluster-level interpretation for bulk mode
**AR-5 Reporter Agent**: final RCA report and knowledge capture

Roles may be consolidated if functionally equivalent.

### 4.2 LLM Abstraction

**AR-6** The system shall support multiple LLM backends through an abstraction layer.
**AR-7** The abstraction layer shall support model selection, prompt templates, temperature and token settings, retry logic, timeout handling, and structured output enforcement.
**AR-8** The system shall support local/private model options in addition to external APIs.

### 4.3 Prompting Requirements

**AR-9** All AI steps shall use structured prompts with explicit expected outputs.
**AR-10** Prompts shall instruct the model to use only sanitized evidence, avoid inventing missing facts, distinguish fact from inference, produce structured JSON or YAML where required, and state uncertainty explicitly.
**AR-11** When a troubleshooting pack is selected, prompts shall include the selected problem use case context, relevant entity definitions, and case-specific hypothesis instructions.

---

## 5. Data Model Requirements

The implementation shall define structured models for at minimum:

* IncidentContract
* InvestigationPlan
* RawEvidenceRecord
* SanitizedEvidenceRecord
* EvidenceSummary
* Anomaly
* Hypothesis
* ValidationPlan
* ValidationResult
* RootCauseScore
* RCAReport
* LearningArtifact
* SanitizationPolicy
* AuditRecord
* ProblemUseCase
* TroubleshootingPack
* BulkAnalysisRequest
* BulkAnalysisCluster
* BulkAnalysisSummary

---

## 6. Acceptance Criteria for Root Cause

A root cause shall be accepted only if all mandatory criteria are met.

**AC-1 Symptom Coverage**: explain a configurable minimum percentage of major symptoms.
**AC-2 Cross-Source Agreement**: supported by evidence from a configurable minimum number of independent sources.
**AC-3 Temporal Precedence**: the suspected cause occurs before or at incident onset.
**AC-4 Falsifier Survival**: the candidate survives configured falsifier checks.
**AC-5 Validation Confirmation**: supported by observational or interventional validation.
**AC-6 Residual Threshold**: residual unexplained anomaly score is below a configurable threshold.
**AC-7 Troubleshooting-Pack Conformance**: when a troubleshooting pack is applied, case-specific acceptance criteria shall also be satisfied.

---

## 7. Policy and Guardrails

**PG-1** The system shall support configurable policies for which data may leave the environment, which models may be used, which interventions are allowed, which environments are eligible for automated action, and whether human approval is required.
**PG-2** The system shall support deny-lists and allow-lists for fields, systems, actions, and models.
**PG-3** The system shall support forced human review for high-risk incidents or high-impact bulk findings.

---

## 8. Audit and Observability of the RCA System

**AO-1** The system shall log workflow step transitions, tool inputs and outputs, sanitization actions, prompts and responses, scoring changes, intervention actions, and final decision path.
**AO-2** The system shall expose internal metrics for workflow duration, data-source latency, AI latency, token usage, success/failure counts, sanitization failures, acceptance rates, and human override rates.

---

## 9. Suggested Implementation Modules

### M1 Workflow Orchestrator

* state machine
* step transitions
* retries
* timeouts
* loop control

### M2 Connector Layer

* Prometheus connector
* ElasticSearch connector
* database connector
* model provider connector
* optional change-execution connector

### M3 Sanitization Engine

* field classification
* masking rules
* stable tokenization
* policy enforcement
* quality checks

### M4 AI Reasoning Layer

* prompt templates
* structured response validation
* agent role orchestration
* model abstraction

### M5 Scoring Engine

* hypothesis scoring
* acceptance threshold evaluation
* ranking logic

### M6 Report Generator

* RCA report generation
* summary views
* knowledge artifact generation

### M7 Audit and Governance

* prompt audit
* evidence traceability
* policy decision logging

### M8 Problem Use Case Registry

* problem use case registration
* troubleshooting pack loading
* pack inheritance or composition
* fit scoring and pack selection

### M9 Bulk Analysis Engine

* recurring-error ingestion
* clustering
* group-level hypothesis evaluation
* aggregated summary generation

---

## 10. Suggested Workflow State Machine

The system should implement the following states:

* INCIDENT_RECEIVED
* INCIDENT_NORMALIZED
* PLAN_CREATED
* DATA_COLLECTED
* DATA_SANITIZED
* PROBLEM_USE_CASE_IDENTIFIED
* TROUBLESHOOTING_PACK_LOADED
* EVIDENCE_SUMMARIZED
* ANOMALIES_IDENTIFIED
* HYPOTHESES_GENERATED
* HYPOTHESES_RANKED
* VALIDATION_PLANNED
* VALIDATION_EXECUTED
* MEASUREMENT_COMPLETED
* SCORE_UPDATED
* ROOT_CAUSE_ACCEPTED
* ROOT_CAUSE_REJECTED
* LOOP_REFINED
* BULK_ANALYSIS_COMPLETED
* REPORT_GENERATED
* KNOWLEDGE_CAPTURED
* FAILED
* WAITING_FOR_HUMAN_APPROVAL

---

## 11. Testing Requirements

### 11.1 Unit Tests

Must cover:

* sanitization rules
* token consistency
* evidence normalization
* scoring logic
* threshold evaluation
* state transitions
* problem use case registration and selection
* troubleshooting-pack loading
* clustering behavior for bulk analysis

### 11.2 Integration Tests

Must cover:

* connector interactions
* AI prompt and response validation
* workflow progression
* failure handling
* audit logging
* problem use case selection and pack-driven hypothesis behavior

### 11.3 Simulation Tests

Must cover:

* known incident scenarios
* incomplete evidence scenarios
* conflicting evidence scenarios
* unavailable data-source scenarios
* sanitization leak detection scenarios
* bulk recurring-error analysis scenarios
* domain-specific scenarios such as assign seat failed due to stale seat hold

---

## 12. Deliverables Expected from Implementation

The implementation should include:

1. source code
2. configuration files
3. prompt templates
4. sanitization policy template
5. sample workflow definition
6. API specification or CLI usage
7. test suite
8. sample RCA report output
9. README and deployment instructions
10. sample troubleshooting packs
11. sample bulk-analysis report output

---

## 13. Success Criteria

The delivered system shall be considered successful if it can:

* execute the end-to-end workflow on sample incidents
* keep raw sensitive data out of AI prompts
* produce structured hypotheses and validation plans
* explain why a hypothesis was accepted or rejected
* generate an RCA report with evidence traceability
* support iteration and refinement without manual redesign
* load new troubleshooting packs without core workflow changes
* analyze repeated error occurrences and output grouped root-cause summaries

---

## 14. Future Enhancements

Future versions may add:

* topology-aware causal graph reasoning
* change-event correlation from CI/CD systems
* knowledge graph of recurring incidents
* reinforcement from operator feedback
* multi-agent debate for competing hypotheses
* cost-aware dynamic model routing
* private fine-tuned RCA models

---

## Appendix A. Example Troubleshooting Pack

```yaml
problem_type_id: assign_seat_failed
name: Assign Seat Failed During PNR Creation
category: business_transaction_failure

trigger:
  event_code: ASSIGN_SEAT_FAILED
  operation: create_pnr

entities:
  - pnr_id
  - seat_no
  - car_no
  - train_no
  - travel_date
  - segment
  - related_pnr_id
  - transaction_id

correlation_keys:
  - seat_no
  - car_no
  - train_no
  - travel_date
  - segment

relevant_data_sources:
  - database
  - elasticsearch
  - prometheus

initial_hypotheses:
  - id: H1
    title: Previous cancel PNR failed and seat was not released
  - id: H2
    title: Previous modify PNR failed and stale seat hold remained
  - id: H3
    title: Reconciliation job failed to clear orphan seat hold
  - id: H4
    title: Partial transaction failure caused business state inconsistency
  - id: H5
    title: Concurrent seat assignment race caused apparent stale occupancy

hypothesis_mode: seeded
bulk_analysis_enabled: true

query_templates:
  database:
    - find_current_seat_holder
    - find_prior_operations_on_related_pnr
    - find_release_status
    - find_compensating_release_events
  elasticsearch:
    - search_related_business_errors
    - search_modify_cancel_failure_logs
    - search_reconciliation_failures
  prometheus:
    - seat_service_error_rate
    - downstream_timeout_rate
    - reconciliation_job_failures

validation_rules:
  - confirm seat is still associated with another PNR
  - confirm prior modify or cancel failed or partially failed
  - confirm no successful later release exists
  - confirm timeline precedence
  - confirm database and logs agree

acceptance_criteria:
  - current failed assign-seat references a seat held by another PNR
  - a prior release-related operation on that holding PNR failed or partially failed
  - no subsequent successful release exists
  - at least two independent sources support the finding
  - timeline shows the prior failure occurred before the current failure
```
