"""Flash calculation endpoints."""

from __future__ import annotations

import numpy as np
from fastapi import APIRouter, HTTPException

from chemeng.thermodynamics.flash import ph_flash, pt_flash
from sepflows import FlashDrum

from thermo_api.schemas.models import (
    FlashDrumRequest,
    FlashDrumResponse,
    FlashDrumSensitivityRequest,
    FlashResponse,
    PHFlashRequest,
    PHFlashResponse,
    PTFlashRequest,
)

router = APIRouter(prefix="/flash", tags=["Flash Calculations"])


@router.post(
    "/pt",
    response_model=FlashResponse,
    summary="PT flash (isothermal)",
    description="Isothermal flash at fixed T and P using Wilson K-values.",
)
def post_pt_flash(req: PTFlashRequest) -> FlashResponse:
    try:
        res = pt_flash(
            z=np.array(req.z, dtype=np.float64),
            T=req.T,
            P=req.P,
            Tc=np.array(req.Tc, dtype=np.float64),
            Pc=np.array(req.Pc, dtype=np.float64),
            omega=np.array(req.omega, dtype=np.float64),
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return FlashResponse(
        vapor_fraction=res.vapor_fraction,
        x=res.x.tolist(),
        y=res.y.tolist(),
        K=res.K.tolist(),
        converged=res.converged,
        iterations=res.iterations,
    )


@router.post(
    "/ph",
    response_model=PHFlashResponse,
    summary="PH flash (pressure-enthalpy)",
    description=(
        "Find temperature matching target enthalpy at fixed pressure."
    ),
)
def post_ph_flash(req: PHFlashRequest) -> PHFlashResponse:
    try:
        res, T_conv = ph_flash(
            z=np.array(req.z, dtype=np.float64),
            P=req.P,
            H_target=req.H_target,
            Tc=np.array(req.Tc, dtype=np.float64),
            Pc=np.array(req.Pc, dtype=np.float64),
            omega=np.array(req.omega, dtype=np.float64),
            Cp=np.array(req.Cp, dtype=np.float64),
            H_vap=np.array(req.H_vap, dtype=np.float64),
            T_ref=req.T_ref,
            T_bounds=(req.T_bounds[0], req.T_bounds[1]),
        )
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return PHFlashResponse(
        flash=FlashResponse(
            vapor_fraction=res.vapor_fraction,
            x=res.x.tolist(),
            y=res.y.tolist(),
            K=res.K.tolist(),
            converged=res.converged,
            iterations=res.iterations,
        ),
        temperature_k=T_conv,
    )


@router.post(
    "/drum",
    response_model=FlashDrumResponse,
    summary="Flash drum (sepflows)",
    description=(
        "Two-phase flash using Antoine/Raoult K-values via sepflows."
    ),
)
def post_flash_drum(req: FlashDrumRequest) -> FlashDrumResponse:
    try:
        drum = FlashDrum(
            components=req.components,
            temperature_k=req.temperature_k,
            pressure_pa=req.pressure_pa,
        )
        res = drum.solve(z=np.array(req.z, dtype=np.float64))
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return FlashDrumResponse(
        vapour_fraction=res.vapour_fraction,
        liquid_fraction=res.liquid_fraction,
        x=res.x.tolist(),
        y=res.y.tolist(),
        k_values=res.k_values.tolist(),
        temperature_k=res.temperature_k,
        pressure_pa=res.pressure_pa,
        components=list(res.components),
        converged=res.converged,
    )


@router.post(
    "/drum/sensitivity",
    response_model=list[FlashDrumResponse],
    summary="Flash drum temperature sweep",
    description="Run flash drum over a range of temperatures.",
)
def post_flash_drum_sensitivity(
    req: FlashDrumSensitivityRequest,
) -> list[FlashDrumResponse]:
    try:
        drum = FlashDrum(
            components=req.components,
            temperature_k=req.temperatures_k[0],
            pressure_pa=req.pressure_pa,
        )
        results = drum.sensitivity(
            z=np.array(req.z, dtype=np.float64),
            temperatures_k=np.array(req.temperatures_k, dtype=np.float64),
        )
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return [
        FlashDrumResponse(
            vapour_fraction=r.vapour_fraction,
            liquid_fraction=r.liquid_fraction,
            x=r.x.tolist(),
            y=r.y.tolist(),
            k_values=r.k_values.tolist(),
            temperature_k=r.temperature_k,
            pressure_pa=r.pressure_pa,
            components=list(r.components),
            converged=r.converged,
        )
        for r in results
    ]
