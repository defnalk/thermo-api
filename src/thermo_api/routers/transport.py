"""Transport property endpoints (heat transfer, mass transfer, pressure drop)."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from chemeng.transport.heat_transfer import (
    churchill_bernstein,
    dittus_boelter,
    nusselt_condensation,
)
from chemeng.transport.mass_transfer import penetration_theory, sherwood_correlation
from chemeng.transport.pressure_drop import darcy_weisbach, ergun_equation

from thermo_api.schemas.models import (
    ChurchillBernsteinRequest,
    DarcyWeisbachRequest,
    DittusBoelterRequest,
    ErgunRequest,
    HeatTransferResponse,
    MassTransferResponse,
    NusseltCondensationRequest,
    PenetrationTheoryRequest,
    PressureDropResponse,
    SherwoodRequest,
)

router = APIRouter(prefix="/transport", tags=["Transport Properties"])

# ---- Heat transfer --------------------------------------------------------


@router.post(
    "/heat-transfer/dittus-boelter",
    response_model=HeatTransferResponse,
    summary="Dittus-Boelter correlation",
    description="Turbulent forced convection in smooth tubes.",
)
def post_dittus_boelter(req: DittusBoelterRequest) -> HeatTransferResponse:
    try:
        h = dittus_boelter(
            Re=req.Re, Pr=req.Pr, D=req.D, k=req.k, heating=req.heating
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return HeatTransferResponse(h=h)


@router.post(
    "/heat-transfer/churchill-bernstein",
    response_model=HeatTransferResponse,
    summary="Churchill-Bernstein correlation",
    description="External flow over a cylinder.",
)
def post_churchill_bernstein(
    req: ChurchillBernsteinRequest,
) -> HeatTransferResponse:
    try:
        h = churchill_bernstein(Re=req.Re, Pr=req.Pr, D=req.D, k=req.k)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return HeatTransferResponse(h=h)


@router.post(
    "/heat-transfer/nusselt-condensation",
    response_model=HeatTransferResponse,
    summary="Nusselt film condensation",
    description="Laminar film condensation on a vertical plate.",
)
def post_nusselt_condensation(
    req: NusseltCondensationRequest,
) -> HeatTransferResponse:
    try:
        h = nusselt_condensation(
            rho_l=req.rho_l,
            rho_v=req.rho_v,
            mu_l=req.mu_l,
            k_l=req.k_l,
            h_fg=req.h_fg,
            L=req.L,
            T_sat=req.T_sat,
            T_wall=req.T_wall,
            g=req.g,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return HeatTransferResponse(h=h)


# ---- Mass transfer --------------------------------------------------------


@router.post(
    "/mass-transfer/sherwood",
    response_model=MassTransferResponse,
    summary="Sherwood correlation",
    description="Mass transfer coefficient for flat plate, cylinder, or sphere.",
)
def post_sherwood(req: SherwoodRequest) -> MassTransferResponse:
    try:
        kc = sherwood_correlation(
            Re=req.Re, Sc=req.Sc, D_AB=req.D_AB, L=req.L, geometry=req.geometry
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return MassTransferResponse(kc=kc)


@router.post(
    "/mass-transfer/penetration-theory",
    response_model=MassTransferResponse,
    summary="Higbie penetration theory",
    description="Liquid-side mass transfer coefficient from contact time.",
)
def post_penetration_theory(req: PenetrationTheoryRequest) -> MassTransferResponse:
    try:
        kc = penetration_theory(D_AB=req.D_AB, t_contact=req.t_contact)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return MassTransferResponse(kc=kc)


# ---- Pressure drop --------------------------------------------------------


@router.post(
    "/pressure-drop/darcy-weisbach",
    response_model=PressureDropResponse,
    summary="Darcy-Weisbach equation",
    description="Pressure drop in a pipe from friction factor.",
)
def post_darcy_weisbach(req: DarcyWeisbachRequest) -> PressureDropResponse:
    try:
        dp = darcy_weisbach(f=req.f, L=req.L, D=req.D, rho=req.rho, U=req.U)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return PressureDropResponse(delta_P=dp)


@router.post(
    "/pressure-drop/ergun",
    response_model=PressureDropResponse,
    summary="Ergun equation",
    description="Pressure drop through a packed bed.",
)
def post_ergun(req: ErgunRequest) -> PressureDropResponse:
    try:
        dp = ergun_equation(
            U_s=req.U_s,
            mu=req.mu,
            rho=req.rho,
            D_p=req.D_p,
            L=req.L,
            epsilon=req.epsilon,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return PressureDropResponse(delta_P=dp)
