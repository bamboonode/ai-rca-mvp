"""In-memory raw and sanitized evidence stores."""

from __future__ import annotations

from typing import List

from ai_rca_mvp.models.evidence import RawEvidenceRecord, SanitizedEvidenceRecord


class RawEvidenceStore:
    """Separate raw evidence store for controlled access."""

    def __init__(self) -> None:
        self._records: List[RawEvidenceRecord] = []

    def add_many(self, records: List[RawEvidenceRecord]) -> None:
        self._records.extend(records)

    def list_all(self) -> List[RawEvidenceRecord]:
        return list(self._records)


class SanitizedEvidenceStore:
    """Separate sanitized evidence store for AI-safe access."""

    def __init__(self) -> None:
        self._records: List[SanitizedEvidenceRecord] = []

    def add_many(self, records: List[SanitizedEvidenceRecord]) -> None:
        self._records.extend(records)

    def list_all(self) -> List[SanitizedEvidenceRecord]:
        return list(self._records)
