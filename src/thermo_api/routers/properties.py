"""Thermodynamic property lookup endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from sepflows.constants import (
    ANTOINE,
    CRITICAL_PROPERTIES,
    MOLECULAR_WEIGHTS,
    NORMAL_BOILING_POINTS,
)
from sepflows.utils.thermodynamics import (
    antoine_pressure,
    bubble_point_temperature,
    dew_point_temperature,
    relative_volatility,
)

import numpy as np

from thermo_api.schemas.models import (
    AntoineRequest,
    AntoineResponse,
    BubblePointRequest,
    DewPointRequest,
    RelativeVolatilityRequest,
    RelativeVolatilityResponse,
    SpeciesInfo,
    TemperatureResponse,
)

router = APIRouter(prefix="/properties", tags=["Properties"])


def _build_species_info(name: str) -> SpeciesInfo:
    """Build a SpeciesInfo from the constants databases."""
    antoine = ANTOINE.get(name)
    crit = CRITICAL_PROPERTIES.get(name)
    return SpeciesInfo(
        name=name,
        molecular_weight=MOLECULAR_WEIGHTS.get(name),
        normal_boiling_point_k=NORMAL_BOILING_POINTS.get(name),
        critical_temperature_k=crit["Tc"] if crit else None,
        critical_pressure_bar=crit["Pc"] if crit else None,
        acentric_factor=crit.get("omega") if crit else None,
        antoine_A=antoine["A"] if antoine else None,
        antoine_B=antoine["B"] if antoine else None,
        antoine_C=antoine["C"] if antoine else None,
    )


@router.get(
    "/species",
    response_model=list[SpeciesInfo],
    summary="List all available species",
)
def get_species() -> list[SpeciesInfo]:
    all_names = sorted(
        set(ANTOINE.keys())
        | set(MOLECULAR_WEIGHTS.keys())
        | set(CRITICAL_PROPERTIES.keys())
    )
    return [_build_species_info(name) for name in all_names]


@router.get(
    "/species/{name}",
    response_model=SpeciesInfo,
    summary="Get properties for a single species",
)
def get_species_by_name(name: str) -> SpeciesInfo:
    all_names = (
        set(ANTOINE.keys())
        | set(MOLECULAR_WEIGHTS.keys())
        | set(CRITICAL_PROPERTIES.keys())
    )
    if name not in all_names:
        raise HTTPException(
            status_code=404,
            detail=f"Species '{name}' not found. Available: {sorted(all_names)}",
        )
    return _build_species_info(name)


@router.post(
    "/antoine",
    response_model=AntoineResponse,
    summary="Antoine saturation pressure",
    description="Compute saturation pressure at a given temperature.",
)
def post_antoine(req: AntoineRequest) -> AntoineResponse:
    try:
        p_sat = antoine_pressure(
            component=req.component, temperature_k=req.temperature_k
        )
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return AntoineResponse(
        component=req.component,
        temperature_k=req.temperature_k,
        saturation_pressure_pa=p_sat,
    )


@router.post(
    "/bubble-point",
    response_model=TemperatureResponse,
    summary="Bubble-point temperature",
    description="Compute bubble-point temperature for a liquid mixture.",
)
def post_bubble_point(req: BubblePointRequest) -> TemperatureResponse:
    try:
        T_bp = bubble_point_temperature(
            components=req.components,
            x=np.array(req.x, dtype=np.float64),
            pressure_pa=req.pressure_pa,
        )
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return TemperatureResponse(temperature_k=T_bp)


@router.post(
    "/dew-point",
    response_model=TemperatureResponse,
    summary="Dew-point temperature",
    description="Compute dew-point temperature for a vapor mixture.",
)
def post_dew_point(req: DewPointRequest) -> TemperatureResponse:
    try:
        T_dp = dew_point_temperature(
            components=req.components,
            y=np.array(req.y, dtype=np.float64),
            pressure_pa=req.pressure_pa,
        )
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return TemperatureResponse(temperature_k=T_dp)


@router.post(
    "/relative-volatility",
    response_model=RelativeVolatilityResponse,
    summary="Relative volatility",
    description="Compute relative volatility alpha_ij at given T and P.",
)
def post_relative_volatility(
    req: RelativeVolatilityRequest,
) -> RelativeVolatilityResponse:
    try:
        alpha = relative_volatility(
            component=req.component,
            reference=req.reference,
            temperature_k=req.temperature_k,
            pressure_pa=req.pressure_pa,
        )
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return RelativeVolatilityResponse(
        component=req.component,
        reference=req.reference,
        alpha=alpha,
    )
