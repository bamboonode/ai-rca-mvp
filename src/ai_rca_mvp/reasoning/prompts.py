"""Prompt template loading."""

from __future__ import annotations

from pathlib import Path


def load_prompt(prompts_dir: Path, name: str) -> str:
    """Load a prompt template by file stem."""

    return (prompts_dir / f"{name}.txt").read_text().strip()
