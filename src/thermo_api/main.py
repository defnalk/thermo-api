"""Open Thermodynamics API — FastAPI application."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from thermo_api.routers import (
    activity,
    eos,
    flash,
    kinetics,
    properties,
    separations,
    transport,
)

_STATIC = Path(__file__).parent / "static"

app = FastAPI(
    title="Open Thermodynamics API",
    version="0.1.0",
    description=(
        "Production-grade thermodynamic property calculations via REST. "
        "Equations of state, VLE flash, activity coefficients, transport "
        "correlations, reactor kinetics, and separation unit design.\n\n"
        "Backed by validated Python libraries with 90%+ test coverage."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(eos.router)
app.include_router(activity.router)
app.include_router(flash.router)
app.include_router(transport.router)
app.include_router(kinetics.router)
app.include_router(separations.router)
app.include_router(properties.router)


@app.get("/health", tags=["Health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def root() -> FileResponse:
    return FileResponse(_STATIC / "index.html")
