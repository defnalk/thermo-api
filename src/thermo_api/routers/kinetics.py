"""Kinetics endpoints (Arrhenius rate and parameter fitting)."""

from __future__ import annotations

import numpy as np
from fastapi import APIRouter, HTTPException

from chemeng.kinetics.arrhenius import arrhenius_rate, fit_arrhenius

from thermo_api.schemas.models import (
    ArrheniusFitRequest,
    ArrheniusFitResponse,
    ArrheniusRateRequest,
    ArrheniusRateResponse,
)

router = APIRouter(prefix="/kinetics", tags=["Kinetics"])


@router.post(
    "/arrhenius-rate",
    response_model=ArrheniusRateResponse,
    summary="Arrhenius rate constant",
    description="Compute k(T) = A exp(-Ea / RT) at one or more temperatures.",
)
def post_arrhenius_rate(req: ArrheniusRateRequest) -> ArrheniusRateResponse:
    try:
        T_arr = np.array(req.T, dtype=np.float64)
        k = arrhenius_rate(T=T_arr, A=req.A, Ea=req.Ea)
        k_list = k.tolist() if isinstance(k, np.ndarray) else [float(k)]
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return ArrheniusRateResponse(k=k_list)


@router.post(
    "/arrhenius-fit",
    response_model=ArrheniusFitResponse,
    summary="Fit Arrhenius parameters",
    description=(
        "Estimate A and Ea from experimental (T, k) data using "
        "linearised + nonlinear least-squares fitting."
    ),
)
def post_arrhenius_fit(req: ArrheniusFitRequest) -> ArrheniusFitResponse:
    try:
        fit = fit_arrhenius(
            T=np.array(req.T, dtype=np.float64),
            k=np.array(req.k, dtype=np.float64),
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return ArrheniusFitResponse(
        A=fit.A,
        Ea=fit.Ea,
        A_uncertainty=fit.A_uncertainty,
        Ea_uncertainty=fit.Ea_uncertainty,
        r_squared=fit.r_squared,
    )
