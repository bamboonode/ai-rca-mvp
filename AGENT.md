# AGENTS.md

## Project Purpose
This repository implements an AI-agent-based root cause analysis (RCA) MVP for enterprise IT systems.

Primary goals:
- build a minimal but production-minded MVP
- protect sensitive data before any AI reasoning step
- keep the architecture modular and testable
- prefer correctness, traceability, and simplicity over cleverness

## Mandatory Rules
1. Never send raw sensitive data to any AI reasoning module.
2. Implement sanitization before any AI-driven analysis step.
3. Treat all database access as read-only unless explicitly approved.
4. Do not add production integrations in the MVP.
5. Use mock connectors first for Prometheus, ElasticSearch, and relational database.
6. Keep files small and focused.
7. Add or update tests for any non-trivial behavior.
8. Prefer explicit schemas and typed models over loose dictionaries.
9. Do not introduce secrets, tokens, or hard-coded credentials into the repository.
10. Ask for confirmation before deleting large sections of code or changing public interfaces.

## MVP Scope
Implement only:
- workflow orchestrator
- sanitization engine
- mock connectors
- schema models
- one AI reasoning flow:
  incident intake -> sanitization -> evidence summary -> hypothesis generation

Do not implement yet:
- real production connectors
- autonomous production changes
- intervention execution in production
- internet-dependent logic
- complex UI

## Tech Stack
Preferred stack:
- Python
- FastAPI
- Pydantic
- pytest

## Directory Expectations
- docs/ contains SRS and blueprint documents
- src/ contains application code
- tests/ contains unit and integration tests
- prompts/ contains prompt templates if needed
- config/ contains app configuration
- .codex/ contains Codex project config

## Architecture Rules
- Separate orchestration, connectors, sanitization, reasoning, scoring, and reporting modules.
- Keep AI prompts and deterministic logic separate.
- Validate all AI outputs against schemas.
- Store raw evidence and sanitized evidence separately.
- Preserve stable token mapping during sanitization.

## Implementation Priorities
1. Define schemas
2. Build sanitization engine
3. Build mock connectors
4. Build workflow state machine
5. Build AI reasoning adapter
6. Add tests
7. Add README

## Code Quality Expectations
- Write clear, readable code
- Add docstrings for public functions/classes
- Prefer composition over large monolithic classes
- Use dependency injection where practical
- Handle errors explicitly
- Avoid premature optimization

## Testing Expectations
At minimum, add tests for:
- sanitization rules
- stable token consistency
- schema validation
- state transitions
- mock connector behavior

## Prompting Rules
When generating prompts for AI modules:
- use sanitized evidence only
- distinguish facts from inference
- require structured JSON output
- do not invent missing evidence
- state uncertainty clearly

## Delivery Style
When implementing:
- propose the file structure first
- then create code incrementally
- explain important design choices briefly
- avoid unnecessary dependencies
- whenever a step list, phased plan, or "next steps" sequence is proposed, record it in `docs/progress-log.md` with date, current status, and any changes in direction so future sessions can recover context
- whenever an architecture or design decision is made or reinforced, record it in `docs/architecture-decisions.md` with context, decision, rationale, and consequences
