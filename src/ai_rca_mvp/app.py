"""FastAPI application entrypoint."""

from __future__ import annotations

from fastapi import FastAPI

from ai_rca_mvp.api.routes import router

app = FastAPI(title="AI RCA MVP")
app.include_router(router, prefix="/api/v1")
