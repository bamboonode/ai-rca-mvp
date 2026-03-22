"""MVP workflow orchestrator."""

from __future__ import annotations

from typing import List

from ai_rca_mvp.connectors.database import MockDatabaseConnector
from ai_rca_mvp.connectors.elasticsearch import MockElasticSearchConnector
from ai_rca_mvp.connectors.prometheus import MockPrometheusConnector
from ai_rca_mvp.models.common import TraceEntry
from ai_rca_mvp.models.incident import IncidentNormalizationInput, WorkflowRequest, WorkflowResponseMetadata
from ai_rca_mvp.models.reasoning import WorkflowOutput
from ai_rca_mvp.models.workflow import WorkflowContext, WorkflowState
from ai_rca_mvp.orchestration.state_machine import WorkflowStateMachine
from ai_rca_mvp.reasoning.adapter import MockReasoningAdapter
from ai_rca_mvp.sanitization.engine import SanitizationEngine
from ai_rca_mvp.storage.evidence_store import RawEvidenceStore, SanitizedEvidenceStore


class WorkflowOrchestrator:
    """Coordinates the implemented MVP flow."""

    def __init__(
        self,
        sanitization_engine: SanitizationEngine,
        reasoning_adapter: MockReasoningAdapter,
        prometheus_connector: MockPrometheusConnector,
        elasticsearch_connector: MockElasticSearchConnector,
        database_connector: MockDatabaseConnector,
        raw_store: RawEvidenceStore,
        sanitized_store: SanitizedEvidenceStore,
        state_machine: WorkflowStateMachine,
    ) -> None:
        self.sanitization_engine = sanitization_engine
        self.reasoning_adapter = reasoning_adapter
        self.prometheus_connector = prometheus_connector
        self.elasticsearch_connector = elasticsearch_connector
        self.database_connector = database_connector
        self.raw_store = raw_store
        self.sanitized_store = sanitized_store
        self.state_machine = state_machine

    def run(self, request: WorkflowRequest) -> tuple[WorkflowOutput, WorkflowResponseMetadata]:
        """Execute the scoped MVP workflow."""

        context = WorkflowContext()
        trace: List[TraceEntry] = []

        sanitized_description, _ = self.sanitization_engine.sanitize_text(request.incident.description)
        incident_contract = self.reasoning_adapter.normalize_incident(
            IncidentNormalizationInput(
                incident=request.incident,
                sanitized_description=sanitized_description,
            )
        )
        trace.append(TraceEntry(step="incident_normalized", detail="Incident normalized from sanitized intake"))
        self.state_machine.transition(context, WorkflowState.INCIDENT_NORMALIZED)

        plan = self.reasoning_adapter.create_plan(incident_contract)
        trace.append(TraceEntry(step="plan_created", detail=f"Plan created with {len(plan.metrics_queries)} metric query"))
        self.state_machine.transition(context, WorkflowState.PLAN_CREATED)

        raw_records = []
        if request.include_mock_evidence:
            raw_records.extend(self.prometheus_connector.collect(incident_contract))
            raw_records.extend(self.elasticsearch_connector.collect(incident_contract))
            raw_records.extend(self.database_connector.collect(incident_contract))
        self.raw_store.add_many(raw_records)
        trace.append(TraceEntry(step="data_collected", detail=f"Collected {len(raw_records)} raw evidence records"))
        self.state_machine.transition(context, WorkflowState.DATA_COLLECTED)

        sanitized_records = self.sanitization_engine.sanitize_evidence_records(raw_records)
        self.sanitized_store.add_many(sanitized_records)
        trace.append(
            TraceEntry(
                step="data_sanitized",
                detail=f"Sanitized {len(sanitized_records)} records before reasoning",
            )
        )
        self.state_machine.transition(context, WorkflowState.DATA_SANITIZED)

        trace.append(
            TraceEntry(
                step="problem_use_case_identified",
                detail="No troubleshooting pack matched; using default reasoning path",
            )
        )
        self.state_machine.transition(context, WorkflowState.PROBLEM_USE_CASE_IDENTIFIED)

        summary = self.reasoning_adapter.summarize_evidence(incident_contract, sanitized_records)
        trace.append(TraceEntry(step="evidence_summarized", detail="Evidence summarized from sanitized records"))
        self.state_machine.transition(context, WorkflowState.EVIDENCE_SUMMARIZED)

        hypotheses = self.reasoning_adapter.generate_hypotheses(
            summary=summary,
            evidence=sanitized_records,
            max_hypotheses=request.max_hypotheses,
        )
        trace.append(TraceEntry(step="hypotheses_generated", detail=f"Generated {len(hypotheses)} hypotheses"))
        self.state_machine.transition(context, WorkflowState.HYPOTHESES_GENERATED)

        ranked_hypotheses = self.reasoning_adapter.rank_hypotheses(hypotheses, summary)
        trace.append(
            TraceEntry(
                step="hypotheses_ranked",
                detail=f"Ranked {len(ranked_hypotheses)} hypotheses for downstream validation",
            )
        )
        self.state_machine.transition(context, WorkflowState.HYPOTHESES_RANKED)

        validation_plans = self.reasoning_adapter.create_validation_plans(ranked_hypotheses)
        trace.append(
            TraceEntry(
                step="validation_planned",
                detail=f"Created {len(validation_plans)} validation plans",
            )
        )
        self.state_machine.transition(context, WorkflowState.VALIDATION_PLANNED)

        output = WorkflowOutput(
            incident_contract=incident_contract,
            sanitized_evidence=sanitized_records,
            evidence_summary=summary,
            hypotheses=hypotheses,
            ranked_hypotheses=ranked_hypotheses,
            validation_plans=validation_plans,
            trace=trace if request.trace else [],
        )
        metadata = WorkflowResponseMetadata(
            final_state=context.current_state.value,
            raw_evidence_records=len(self.raw_store.list_all()),
            sanitized_evidence_records=len(self.sanitized_store.list_all()),
            sanitization_passed=True,
            trace_entries=len(trace if request.trace else []),
        )
        return output, metadata
