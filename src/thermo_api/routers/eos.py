"""Equation of state endpoints."""

from __future__ import annotations

import numpy as np
from fastapi import APIRouter, HTTPException

from chemeng.thermodynamics.eos import peng_robinson, van_der_waals

from thermo_api.schemas.models import EOSRequest, EOSResponse

router = APIRouter(prefix="/eos", tags=["Equations of State"])


@router.post(
    "/peng-robinson",
    response_model=EOSResponse,
    summary="Peng-Robinson EOS",
    description=(
        "Solve the Peng-Robinson cubic EOS for compressibility factor, "
        "molar volume, and fugacity coefficient."
    ),
)
def post_peng_robinson(req: EOSRequest) -> EOSResponse:
    try:
        res = peng_robinson(
            T=req.T,
            P=req.P,
            Tc=req.Tc,
            Pc=req.Pc,
            omega=req.omega,
            phase=req.phase,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return EOSResponse(
        Z=res.Z,
        molar_volume=res.molar_volume,
        fugacity_coeff=res.fugacity_coeff,
        phase=res.phase,
        all_Z_roots=res.all_Z_roots.tolist(),
    )


@router.post(
    "/van-der-waals",
    response_model=EOSResponse,
    summary="Van der Waals EOS",
    description=(
        "Solve the van der Waals cubic EOS for compressibility factor, "
        "molar volume, and fugacity coefficient."
    ),
)
def post_van_der_waals(req: EOSRequest) -> EOSResponse:
    try:
        res = van_der_waals(
            T=req.T,
            P=req.P,
            Tc=req.Tc,
            Pc=req.Pc,
            phase=req.phase,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return EOSResponse(
        Z=res.Z,
        molar_volume=res.molar_volume,
        fugacity_coeff=res.fugacity_coeff,
        phase=res.phase,
        all_Z_roots=res.all_Z_roots.tolist(),
    )
