"""Activity coefficient model endpoints."""

from __future__ import annotations

import numpy as np
from fastapi import APIRouter, HTTPException

from chemeng.thermodynamics.activity import nrtl, uniquac, wilson

from thermo_api.schemas.models import (
    ActivityResponse,
    NRTLRequest,
    UNIQUACRequest,
    WilsonRequest,
)

router = APIRouter(prefix="/activity", tags=["Activity Coefficients"])


@router.post(
    "/wilson",
    response_model=ActivityResponse,
    summary="Wilson activity coefficients",
)
def post_wilson(req: WilsonRequest) -> ActivityResponse:
    try:
        gamma = wilson(
            x=np.array(req.x, dtype=np.float64),
            Lambda=np.array(req.Lambda, dtype=np.float64),
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return ActivityResponse(gamma=gamma.tolist())


@router.post(
    "/nrtl",
    response_model=ActivityResponse,
    summary="NRTL activity coefficients",
)
def post_nrtl(req: NRTLRequest) -> ActivityResponse:
    try:
        gamma = nrtl(
            x=np.array(req.x, dtype=np.float64),
            tau=np.array(req.tau, dtype=np.float64),
            alpha=np.array(req.alpha, dtype=np.float64),
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return ActivityResponse(gamma=gamma.tolist())


@router.post(
    "/uniquac",
    response_model=ActivityResponse,
    summary="UNIQUAC activity coefficients",
)
def post_uniquac(req: UNIQUACRequest) -> ActivityResponse:
    try:
        gamma = uniquac(
            x=np.array(req.x, dtype=np.float64),
            r=np.array(req.r, dtype=np.float64),
            q=np.array(req.q, dtype=np.float64),
            tau=np.array(req.tau, dtype=np.float64),
            z=req.z,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return ActivityResponse(gamma=gamma.tolist())
