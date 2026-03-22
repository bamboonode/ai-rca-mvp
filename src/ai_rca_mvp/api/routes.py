"""FastAPI routes."""

from __future__ import annotations

from fastapi import APIRouter

from ai_rca_mvp.models.incident import WorkflowRequest, WorkflowResponseMetadata
from ai_rca_mvp.models.reasoning import WorkflowOutput
from ai_rca_mvp.runtime import build_orchestrator

router = APIRouter()


class WorkflowApiResponse(WorkflowOutput):
    """Response body including workflow metadata."""

    metadata: WorkflowResponseMetadata


@router.get("/health")
def health() -> dict[str, str]:
    """Simple health endpoint."""

    return {"status": "ok"}


@router.post("/workflows/run", response_model=WorkflowApiResponse)
def run_workflow(request: WorkflowRequest) -> WorkflowApiResponse:
    """Run the scoped RCA MVP workflow."""

    orchestrator = build_orchestrator()
    output, metadata = orchestrator.run(request)
    return WorkflowApiResponse(**output.model_dump(), metadata=metadata)
