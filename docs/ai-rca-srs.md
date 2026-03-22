# Software Requirements Specification (SRS)

## AI Agent Automation Workflow for IT Root Cause Analysis

**Document Version:** 1.0
**Status:** Draft
**Purpose:** Define the functional and non-functional requirements for an AI-agent-based automation workflow that performs IT system root cause analysis using enterprise observability and operational data, while protecting sensitive information.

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
5. Evidence Summarization
6. Anomaly Extraction
7. Hypothesis Generation
8. Hypothesis Ranking
9. Validation Planning
10. Observational Validation
11. Safe Intervention Selection
12. Measurement and Comparison
13. Hypothesis Scoring
14. Acceptance / Rejection / Refinement Loop
15. Final RCA Report
16. Learning Capture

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

### 3.1.6 AI-Assisted Evidence Summarization

**FR-22** The system shall submit sanitized evidence to AI for cross-source summarization.
**FR-23** The summary shall identify evidence timeline, anomalies, temporal precedence, blast radius, contradictions, and suspected dependency relationships.

### 3.1.7 Anomaly Extraction

**FR-24** The system shall derive ranked anomalies from sanitized evidence.
**FR-25** Each anomaly shall include anomaly ID, description, affected component, time range, evidence sources, severity, and suspected impact.

### 3.1.8 Hypothesis Generation

**FR-26** The system shall use AI to generate multiple competing root-cause hypotheses.
**FR-27** Each hypothesis shall include hypothesis ID, title, description, causal chain, impacted components, expected observations, falsifiers, required validations, and initial confidence score.
**FR-28** The system shall support configurable minimum and maximum hypothesis count.

### 3.1.9 Hypothesis Ranking

**FR-29** The system shall rank hypotheses using AI reasoning plus explicit scoring rules, validation cost, and operational risk.
**FR-30** The ranking output shall include the reason for ordering.

### 3.1.10 Validation Planning

**FR-31** The system shall generate a validation plan for each high-priority hypothesis.
**FR-32** Each validation plan shall include observational checks, required evidence queries, falsifier checks, optional intervention candidates, success criteria, rollback criteria, and expected information gain.

### 3.1.11 Observational Validation

**FR-33** The system shall execute non-invasive validations first.
**FR-34** Observational validations may include time-series correlation, lead-lag analysis, affected vs unaffected component comparison, before vs during comparison, log-template distribution changes, query latency comparisons, and concurrency vs saturation relationships.

### 3.1.12 Safe Intervention Planning

**FR-35** The system shall support policy-controlled intervention proposals.
**FR-36** Allowed interventions shall be configurable and may include feature flag toggle, canary routing, traffic reduction, pool size change, timeout adjustment, rollback of recent deploy, and query plan test in non-production or canary scope.
**FR-37** The system shall not execute an intervention unless permitted by policy.

### 3.1.13 Measurement and Before/After Comparison

**FR-38** The system shall measure pre- and post-validation effects for a selected hypothesis.
**FR-39** The comparison shall support latency delta, error-rate delta, throughput delta, database metric delta, log signature delta, and residual anomaly delta.

### 3.1.14 Root-Cause Scoring

**FR-40** The system shall score candidate root causes against explicit acceptance criteria.
**FR-41** The score shall include symptom coverage, temporal precedence, cross-source agreement, falsifier survival, intervention confirmation, and residual anomaly reduction.
**FR-42** The scoring model shall be configurable.

### 3.1.15 Acceptance / Rejection / Refinement

**FR-43** The system shall accept a root-cause candidate only when configured thresholds are met.
**FR-44** If no hypothesis meets threshold, the system shall refine or split hypotheses, adjust investigation scope, request additional evidence, and continue the loop.
**FR-45** The system shall stop when a root cause is accepted, investigation budget is exhausted, iteration limit is reached, policy requires human review, or a critical data source is unavailable.

### 3.1.16 Final RCA Report

**FR-46** The system shall generate a final RCA report using sanitized evidence.
**FR-47** The report shall include incident summary, investigation scope, evidence timeline, accepted root cause, rejected alternatives, validations performed, measured outcomes, mitigation actions, recommended preventive actions, and limitations or uncertainties.

### 3.1.17 Learning Capture

**FR-48** The system shall store reusable RCA patterns for future investigations.
**FR-49** Learned patterns may include trigger signals, key metrics, anomaly patterns, falsifiers, effective validation methods, and mitigation playbook references.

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

### 3.2.4 Explainability

**NFR-12** Every AI-derived conclusion shall be traceable to supporting evidence.
**NFR-13** The system shall preserve prompt, response, and scoring history for audit and review.

### 3.2.5 Extensibility

**NFR-14** The system shall support pluggable connectors for LLM providers, databases, metrics platforms, logging platforms, and change-execution systems.
**NFR-15** The system shall allow addition of new validation strategies without redesigning the core workflow.

---

## 4. AI / Agent Requirements

### 4.1 Agent Roles

**AR-1 Planner Agent**: incident framing, investigation planning, next-step selection
**AR-2 Analyst Agent**: evidence summarization, anomaly extraction, cross-source correlation
**AR-3 Hypothesis Agent**: generate competing hypotheses, define causal chains, identify falsifiers
**AR-4 Validator Agent**: design validations, interpret outcomes, recommend continuation or acceptance
**AR-5 Reporter Agent**: final RCA report and knowledge capture

Roles may be consolidated if functionally equivalent.

### 4.2 LLM Abstraction

**AR-6** The system shall support multiple LLM backends through an abstraction layer.
**AR-7** The abstraction layer shall support model selection, prompt templates, temperature and token settings, retry logic, timeout handling, and structured output enforcement.
**AR-8** The system shall support local/private model options in addition to external APIs.

### 4.3 Prompting Requirements

**AR-9** All AI steps shall use structured prompts with explicit expected outputs.
**AR-10** Prompts shall instruct the model to use only sanitized evidence, avoid inventing missing facts, distinguish fact from inference, produce structured JSON or YAML where required, and state uncertainty explicitly.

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

---

## 6. Acceptance Criteria for Root Cause

A root cause shall be accepted only if all mandatory criteria are met.

**AC-1 Symptom Coverage**: explain a configurable minimum percentage of major symptoms.
**AC-2 Cross-Source Agreement**: supported by evidence from a configurable minimum number of independent sources.
**AC-3 Temporal Precedence**: the suspected cause occurs before or at incident onset.
**AC-4 Falsifier Survival**: the candidate survives configured falsifier checks.
**AC-5 Validation Confirmation**: supported by observational or interventional validation.
**AC-6 Residual Threshold**: residual unexplained anomaly score is below a configurable threshold.

---

## 7. Policy and Guardrails

**PG-1** The system shall support configurable policies for which data may leave the environment, which models may be used, which interventions are allowed, which environments are eligible for automated action, and whether human approval is required.
**PG-2** The system shall support deny-lists and allow-lists for fields, systems, actions, and models.
**PG-3** The system shall support forced human review for high-risk incidents.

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

---

## 10. Suggested Workflow State Machine

The system should implement the following states:

* INCIDENT_RECEIVED
* INCIDENT_NORMALIZED
* PLAN_CREATED
* DATA_COLLECTED
* DATA_SANITIZED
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

### 11.2 Integration Tests

Must cover:

* connector interactions
* AI prompt and response validation
* workflow progression
* failure handling
* audit logging

### 11.3 Simulation Tests

Must cover:

* known incident scenarios
* incomplete evidence scenarios
* conflicting evidence scenarios
* unavailable data-source scenarios
* sanitization leak detection scenarios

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

---

## 13. Success Criteria

The delivered system shall be considered successful if it can:

* execute the end-to-end workflow on sample incidents
* keep raw sensitive data out of AI prompts
* produce structured hypotheses and validation plans
* explain why a hypothesis was accepted or rejected
* generate an RCA report with evidence traceability
* support iteration and refinement without manual redesign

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

