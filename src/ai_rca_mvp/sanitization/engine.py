"""Deterministic sanitization engine."""

from __future__ import annotations

import re
from collections import defaultdict
from copy import deepcopy
from typing import Any, Dict, Iterable, List, Tuple

from ai_rca_mvp.models.evidence import RawEvidenceRecord, SanitizedEvidenceRecord
from ai_rca_mvp.sanitization.policy import SanitizationPolicy


class SanitizationError(RuntimeError):
    """Raised when sanitization fails policy checks."""


class SanitizationEngine:
    """Applies deterministic masking and stable tokenization."""

    EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
    PHONE_RE = re.compile(r"\b(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?){2}\d{4}\b")
    IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
    HOST_RE = re.compile(r"\b[a-zA-Z0-9][a-zA-Z0-9-]*(?:\.[a-zA-Z0-9-]+)+\b")
    TOKEN_RE = re.compile(
        r"\bBearer\s+[A-Za-z0-9._\-]{12,}\b|\b(?=[A-Za-z0-9_\-]{24,}\b)(?=[A-Za-z0-9_\-]*[A-Z])(?=[A-Za-z0-9_\-]*[a-z])(?=[A-Za-z0-9_\-]*\d)[A-Za-z0-9_\-]+\b"
    )
    SQL_STRING_RE = re.compile(r"'([^']*)'")
    FREE_TEXT_ID_RE = re.compile(r"\b[A-Z]{2,}-\d{2,}\b")
    PLACEHOLDER_RE = re.compile(r"\[[A-Z_0-9]+\]")

    def __init__(self, policy: SanitizationPolicy) -> None:
        self.policy = policy
        self._token_map: Dict[Tuple[str, str], str] = {}
        self._token_counters = defaultdict(int)

    @property
    def token_map(self) -> Dict[Tuple[str, str], str]:
        """Expose stable token mapping for audit and tests."""

        return dict(self._token_map)

    def sanitize_text(self, text: str) -> tuple[str, Dict[str, int]]:
        """Sanitize free text while preserving stable replacements."""

        summary: Dict[str, int] = defaultdict(int)
        sanitized = text
        sanitized = self._replace_pattern(
            sanitized,
            self.EMAIL_RE,
            "EMAIL",
            "redact",
            summary,
            replacement="[REDACTED_EMAIL]",
        )
        sanitized = self._replace_pattern(
            sanitized,
            self.PHONE_RE,
            "PHONE",
            "redact",
            summary,
            replacement="[REDACTED_PHONE]",
        )
        sanitized = self._replace_pattern(
            sanitized,
            self.IP_RE,
            "IP_ADDRESS",
            "generalize",
            summary,
            replacement="[IP_PRIVATE]",
        )
        sanitized = self._replace_pattern(
            sanitized,
            self.TOKEN_RE,
            "SECRET",
            "redact",
            summary,
            replacement="[REDACTED_SECRET]",
        )
        sanitized = self._replace_pattern(
            sanitized,
            self.HOST_RE,
            "HOSTNAME",
            "tokenize",
            summary,
        )
        sanitized = self._replace_pattern(
            sanitized,
            self.FREE_TEXT_ID_RE,
            "FREE_TEXT_IDENTIFIER",
            "tokenize",
            summary,
        )
        sanitized = self.SQL_STRING_RE.sub(self._parameterize_sql_literal(summary), sanitized)
        self.assert_safe_text(sanitized)
        return sanitized, dict(summary)

    def sanitize_evidence_records(
        self, records: Iterable[RawEvidenceRecord]
    ) -> List[SanitizedEvidenceRecord]:
        """Sanitize raw evidence for AI-safe reasoning use."""

        sanitized_records: List[SanitizedEvidenceRecord] = []
        for record in records:
            payload_summary: Dict[str, int] = defaultdict(int)
            payload = self._sanitize_value(deepcopy(record.payload), payload_summary)
            record_data = record.model_dump()
            record_data["payload"] = payload
            sanitized = SanitizedEvidenceRecord(
                **record_data,
                sanitization_summary=dict(payload_summary),
            )
            self.assert_safe_text(sanitized.model_dump_json())
            sanitized_records.append(sanitized)
        return sanitized_records

    def assert_safe_text(self, text: str) -> None:
        """Fail closed if forbidden sensitive patterns remain."""

        normalized = self.PLACEHOLDER_RE.sub(" ", text)
        forbidden_patterns = [
            self.EMAIL_RE,
            self.PHONE_RE,
            self.TOKEN_RE,
        ]
        for pattern in forbidden_patterns:
            if pattern.search(normalized):
                raise SanitizationError("forbidden sensitive data remains after sanitization")

    def _sanitize_value(self, value: Any, summary: Dict[str, int]) -> Any:
        if isinstance(value, dict):
            return {key: self._sanitize_value(inner, summary) for key, inner in value.items()}
        if isinstance(value, list):
            return [self._sanitize_value(item, summary) for item in value]
        if isinstance(value, str):
            return self._sanitize_string(value, summary)
        return value

    def _sanitize_string(self, value: str, summary: Dict[str, int]) -> str:
        key_lower = value.lower()
        if any(secret_hint in key_lower for secret_hint in ("bearer", "token", "cookie", "apikey", "api_key")):
            summary["secret_redacted"] += 1
            return "[REDACTED_SECRET]"

        sanitized, text_summary = self.sanitize_text(value)
        for key, count in text_summary.items():
            summary[key] += count
        return sanitized

    def _replace_pattern(
        self,
        text: str,
        pattern: re.Pattern[str],
        category: str,
        action: str,
        summary: Dict[str, int],
        replacement: str | None = None,
    ) -> str:
        def replacer(match: re.Match[str]) -> str:
            raw_value = match.group(0)
            summary[f"{category.lower()}_{action}"] += 1
            if replacement is not None:
                return replacement
            return self._stable_token(category, raw_value)

        return pattern.sub(replacer, text)

    def _parameterize_sql_literal(self, summary: Dict[str, int]):
        def replacer(match: re.Match[str]) -> str:
            summary["sql_literal_parameterized"] += 1
            return "'?'"

        return replacer

    def _stable_token(self, category: str, raw_value: str) -> str:
        key = (category, raw_value)
        if key not in self._token_map:
            self._token_counters[category] += 1
            self._token_map[key] = f"[{category}_{self._token_counters[category]:03d}]"
        return self._token_map[key]
