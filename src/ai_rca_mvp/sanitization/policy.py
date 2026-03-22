"""Sanitization policy loading."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import yaml
from pydantic import Field

from ai_rca_mvp.models.common import ModelBase


class SanitizationPolicy(ModelBase):
    """Configurable sanitization rules."""

    direct_identifiers: Dict[str, str] = Field(default_factory=dict)
    infrastructure_identifiers: Dict[str, str] = Field(default_factory=dict)
    secrets: Dict[str, str] = Field(default_factory=dict)
    forbidden_patterns: List[str] = Field(default_factory=list)

    @classmethod
    def from_file(cls, path: Path) -> "SanitizationPolicy":
        """Load policy from YAML."""

        data = yaml.safe_load(path.read_text()) or {}
        return cls.model_validate(data)
