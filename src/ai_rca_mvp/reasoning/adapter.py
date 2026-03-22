"""Mock AI reasoning adapter that only accepts sanitized inputs."""

from __future__ import annotations

from collections import Counter
from typing import List

from ai_rca_mvp.models.evidence import EvidenceSummary, SanitizedEvidenceRecord
from ai_rca_mvp.models.incident import IncidentContract, IncidentNormalizationInput, InvestigationPlan
from ai_rca_mvp.models.reasoning import Hypothesis, RankedHypothesis, ValidationPlan
from ai_rca_mvp.sanitization.engine import SanitizationEngine


class MockReasoningAdapter:
    """Deterministic reasoning layer with schema-shaped outputs."""

    def __init__(self, sanitization_engine: SanitizationEngine) -> None:
        self.sanitization_engine = sanitization_engine

    def normalize_incident(self, sanitized_input: IncidentNormalizationInput) -> IncidentContract:
        """Create a structured incident contract from sanitized intake."""

        self.sanitization_engine.assert_safe_text(sanitized_input.sanitized_description)
        inferred_fields = []
        if not sanitized_input.incident.dependencies:
            inferred_fields.append("dependencies")

        return IncidentContract(
            incident_id=sanitized_input.incident.incident_id,
            service_name=sanitized_input.incident.service_name,
            environment=sanitized_input.incident.environment,
            symptom_type=sanitized_input.incident.symptom_type,
            primary_metric=sanitized_input.incident.primary_metric,
            suspected_time_window=sanitized_input.incident.suspected_time_window,
            affected_scope=sanitized_input.incident.affected_scope,
            baseline_window_minutes=sanitized_input.incident.baseline_window_minutes,
            dependencies=sanitized_input.incident.dependencies,
            investigation_status="normalized",
            description_summary=sanitized_input.sanitized_description[:280],
            inferred_fields=inferred_fields,
        )

    def create_plan(self, incident_contract: IncidentContract) -> InvestigationPlan:
        """Create a minimal investigation plan for mock collection."""

        return InvestigationPlan(
            metrics_queries=[f"inspect {incident_contract.primary_metric} during incident window"],
            log_queries=["search for timeouts, retries, and connection failures"],
            db_queries=["check slow queries, waits, and pool pressure"],
            constraints=["read_only_database_access"],
            guardrails=["sanitize_before_reasoning", "no_production_integrations"],
        )

    def summarize_evidence(
        self, incident_contract: IncidentContract, evidence: List[SanitizedEvidenceRecord]
    ) -> EvidenceSummary:
        """Summarize sanitized evidence only."""

        serialized = "\n".join(record.model_dump_json() for record in evidence)
        self.sanitization_engine.assert_safe_text(serialized)

        timeline = []
        findings = []
        anomalies = []
        dependencies = []
        evidence_sources = sorted({record.source_system for record in evidence})
        component_counts = Counter(record.component for record in evidence)

        for record in sorted(evidence, key=lambda item: item.timestamp):
            timeline.append(
                f"{record.timestamp.isoformat()} {record.source_system} {record.component} {record.severity}"
            )
            findings.append(
                f"{record.source_system} reported {record.severity} signal on {record.component}"
            )
            anomalies.append(f"{record.component} showed abnormal {record.source_type} behavior")
            if "postgres" in record.component.lower():
                dependencies.append("postgres dependency saturation")

        strongest_component = component_counts.most_common(1)[0][0] if component_counts else "unknown"
        findings.append(f"Cross-source concentration is strongest on {strongest_component}")

        return EvidenceSummary(
            incident_id=incident_contract.incident_id,
            timeline=timeline,
            key_findings=findings,
            anomalies=sorted(set(anomalies)),
            contradictions=[],
            suspected_dependencies=sorted(set(dependencies)),
            evidence_sources=evidence_sources,
        )

    def generate_hypotheses(
        self, summary: EvidenceSummary, evidence: List[SanitizedEvidenceRecord], max_hypotheses: int
    ) -> List[Hypothesis]:
        """Generate deterministic competing hypotheses from sanitized inputs."""

        serialized = summary.model_dump_json() + "\n" + "\n".join(
            record.model_dump_json() for record in evidence
        )
        self.sanitization_engine.assert_safe_text(serialized)

        candidates = [
            Hypothesis(
                hypothesis_id="H1",
                title="Database connection saturation",
                description=(
                    "Database wait pressure propagated into API latency during the incident window."
                ),
                causal_chain=[
                    "Connection pool wait increased",
                    "Requests queued on database access",
                    "API latency rose for reservation operations",
                ],
                impacted_components=["postgres", "reservation_api"],
                expected_observations=[
                    "Elevated pool wait metrics",
                    "Slow query evidence on postgres",
                    "Timeout logs in the API tier",
                ],
                falsifiers=[
                    "No database latency elevation in the same window",
                    "Unaffected endpoints show equal timeout rate",
                ],
                required_validations=[
                    "Compare postgres wait metrics against baseline",
                    "Correlate API timeout burst with db wait spike",
                ],
                initial_confidence=0.79,
            ),
            Hypothesis(
                hypothesis_id="H2",
                title="Application-side timeout regression after deploy",
                description="A recent deployment introduced slower database calls or stricter timeouts.",
                causal_chain=[
                    "Deployment changed request behavior",
                    "Requests hit slower paths",
                    "Timeout volume and p95 latency increased",
                ],
                impacted_components=["reservation_api"],
                expected_observations=[
                    "Error burst near deployment marker",
                    "Only recently deployed version affected",
                ],
                falsifiers=[
                    "Same issue appears on older deployment versions",
                    "Database saturation fully precedes application symptoms",
                ],
                required_validations=[
                    "Compare request latency by deployment version",
                    "Review config or rollout timing against symptom onset",
                ],
                initial_confidence=0.58,
            ),
        ]
        return candidates[:max_hypotheses]

    def rank_hypotheses(
        self, hypotheses: List[Hypothesis], summary: EvidenceSummary
    ) -> List[RankedHypothesis]:
        """Rank hypotheses using deterministic evidence strength and validation cost."""

        self.sanitization_engine.assert_safe_text(summary.model_dump_json())

        ranked: List[RankedHypothesis] = []
        for hypothesis in hypotheses:
            impacted_components = {component.lower() for component in hypothesis.impacted_components}
            matched_anomalies = sum(
                1
                for anomaly in summary.anomalies
                if any(component in anomaly.lower() for component in impacted_components)
            )
            evidence_strength = min(1.0, hypothesis.initial_confidence + (0.08 * matched_anomalies))
            validation_cost = min(
                1.0,
                0.2
                + (0.12 * len(hypothesis.required_validations))
                + (0.05 * len(hypothesis.impacted_components)),
            )
            ranking_score = max(0.0, min(1.0, evidence_strength - (validation_cost * 0.2)))
            ranked.append(
                RankedHypothesis(
                    hypothesis=hypothesis,
                    rank=1,
                    ranking_reason=(
                        "Strongest cross-source alignment and lowest-cost validation path"
                        if matched_anomalies
                        else "Moderate evidence support with a higher-cost validation path"
                    ),
                    evidence_strength=round(evidence_strength, 2),
                    validation_cost=round(validation_cost, 2),
                    ranking_score=round(ranking_score, 2),
                )
            )

        ranked.sort(
            key=lambda item: (
                item.ranking_score,
                item.evidence_strength,
                -item.validation_cost,
            ),
            reverse=True,
        )

        for index, item in enumerate(ranked, start=1):
            item.rank = index

        return ranked

    def create_validation_plans(
        self, ranked_hypotheses: List[RankedHypothesis]
    ) -> List[ValidationPlan]:
        """Create validation plans for ranked hypotheses with observational checks first."""

        serialized = "\n".join(item.model_dump_json() for item in ranked_hypotheses)
        self.sanitization_engine.assert_safe_text(serialized)

        plans: List[ValidationPlan] = []
        for ranked in ranked_hypotheses:
            hypothesis = ranked.hypothesis
            observational_checks = list(hypothesis.required_validations) + list(
                hypothesis.expected_observations
            )
            plans.append(
                ValidationPlan(
                    hypothesis_id=hypothesis.hypothesis_id,
                    rank=ranked.rank,
                    observational_checks=observational_checks,
                    falsifier_checks=list(hypothesis.falsifiers),
                    optional_interventions=[],
                    success_criteria=[
                        "At least one observational check confirms the expected signal chain",
                        "No critical falsifier check is triggered",
                    ],
                    rollback_criteria=[
                        "Stop if any planned check would require a production write",
                    ],
                    expected_information_gain=(
                        "High"
                        if ranked.rank == 1
                        else "Medium"
                    ),
                    requires_human_approval=False,
                )
            )

        return plans
