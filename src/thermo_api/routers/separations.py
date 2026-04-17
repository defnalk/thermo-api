"""Separation process endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from chemeng.separations.kremser import kremser_absorber, kremser_stripper
from chemeng.separations.mccabe_thiele import mccabe_thiele
from sepflows import AmineAbsorber, CryogenicASU, ShortcutColumn

from thermo_api.schemas.models import (
    ASURequest,
    ASUResponse,
    CO2CaptureRequest,
    CO2CaptureResponse,
    KremserAbsorberRequest,
    KremserResponse,
    KremserStripperRequest,
    McCabeThieleRequest,
    McCabeThieleResponse,
    ShortcutDistillationRequest,
    ShortcutDistillationResponse,
)

router = APIRouter(prefix="/separations", tags=["Separations"])


@router.post(
    "/mccabe-thiele",
    response_model=McCabeThieleResponse,
    summary="McCabe-Thiele binary distillation",
    description=(
        "Graphical stepping-off method for binary distillation design. "
        "Returns stage count and stepping coordinates (no plot)."
    ),
)
def post_mccabe_thiele(req: McCabeThieleRequest) -> McCabeThieleResponse:
    try:
        res = mccabe_thiele(
            alpha=req.alpha,
            x_D=req.x_D,
            x_B=req.x_B,
            x_F=req.x_F,
            q=req.q,
            R=req.R,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    import matplotlib.pyplot as plt

    plt.close(res.figure)

    return McCabeThieleResponse(
        n_stages=res.n_stages,
        feed_stage=res.feed_stage,
        x_stages=res.x_stages,
        y_stages=res.y_stages,
    )


@router.post(
    "/kremser/absorber",
    response_model=KremserResponse,
    summary="Kremser absorber",
    description="Analytical stage count for dilute gas absorption.",
)
def post_kremser_absorber(req: KremserAbsorberRequest) -> KremserResponse:
    try:
        res = kremser_absorber(
            y_in=req.y_in,
            y_out=req.y_out,
            x_in=req.x_in,
            m=req.m,
            L_over_G=req.L_over_G,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return KremserResponse(
        N=res.N,
        absorption_factor=res.absorption_factor,
        recovery=res.recovery,
    )


@router.post(
    "/kremser/stripper",
    response_model=KremserResponse,
    summary="Kremser stripper",
    description="Analytical stage count for dilute stripping.",
)
def post_kremser_stripper(req: KremserStripperRequest) -> KremserResponse:
    try:
        res = kremser_stripper(
            x_in=req.x_in,
            x_out=req.x_out,
            y_in=req.y_in,
            m=req.m,
            L_over_G=req.L_over_G,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return KremserResponse(
        N=res.N,
        absorption_factor=res.absorption_factor,
        recovery=res.recovery,
    )


@router.post(
    "/distillation/shortcut",
    response_model=ShortcutDistillationResponse,
    summary="DSTWU shortcut distillation",
    description=(
        "Fenske-Underwood-Gilliland shortcut method for multicomponent "
        "distillation column design."
    ),
)
def post_shortcut_distillation(
    req: ShortcutDistillationRequest,
) -> ShortcutDistillationResponse:
    try:
        col = ShortcutColumn(
            light_key=req.light_key,
            heavy_key=req.heavy_key,
            recovery_lk=req.recovery_lk,
            recovery_hk=req.recovery_hk,
            pressure_pa=req.pressure_pa,
            feed_temperature_k=req.feed_temperature_k,
            q=req.q,
            reflux_multiplier=req.reflux_multiplier,
            stages_multiplier=req.stages_multiplier,
        )
        res = col.solve(
            feed_flow=req.feed_flow,
            z_lk=req.z_lk,
            z_hk=req.z_hk,
        )
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return ShortcutDistillationResponse(
        r_min=res.r_min,
        r_actual=res.r_actual,
        n_min=res.n_min,
        n_actual=res.n_actual,
        n_feed=res.n_feed,
        alpha_lk_hk=res.alpha_lk_hk,
        recovery_lk=res.recovery_lk,
        recovery_hk=res.recovery_hk,
    )


@router.post(
    "/co2-capture",
    response_model=CO2CaptureResponse,
    summary="MEA CO₂ capture sizing",
    description="Absorber-stripper design for post-combustion CO₂ capture.",
)
def post_co2_capture(req: CO2CaptureRequest) -> CO2CaptureResponse:
    try:
        absorber = AmineAbsorber(
            removal_target=req.removal_target,
            inlet_co2_mol_h=req.inlet_co2_mol_h,
            inlet_total_mol_h=req.inlet_total_mol_h,
            absorber_pressure_pa=req.absorber_pressure_pa,
            stripper_pressure_pa=req.stripper_pressure_pa,
            lean_loading=req.lean_loading,
            rich_loading=req.rich_loading,
            amine_concentration_wt=req.amine_concentration_wt,
            lrhx_effectiveness=req.lrhx_effectiveness,
        )
        res = absorber.solve()
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return CO2CaptureResponse(
        co2_captured_mol_h=res.co2_captured_mol_h,
        co2_removal_fraction=res.co2_removal_fraction,
        lean_loading=res.lean_loading,
        rich_loading=res.rich_loading,
        solvent_circulation_mol_h=res.solvent_circulation_mol_h,
        reboiler_duty_kw=res.reboiler_duty_kw,
        lean_rich_hx_duty_kw=res.lean_rich_hx_duty_kw,
        absorber_height_m=res.absorber_height_m,
        converged=res.converged,
    )


@router.post(
    "/asu",
    response_model=ASUResponse,
    summary="Cryogenic air separation unit",
    description="Linde-Frankl double-column ASU sizing.",
)
def post_asu(req: ASURequest) -> ASUResponse:
    try:
        asu = CryogenicASU(
            n2_demand_mol_h=req.n2_demand_mol_h,
            o2_demand_mol_h=req.o2_demand_mol_h,
            n2_purity=req.n2_purity,
            o2_purity=req.o2_purity,
            recover_argon=req.recover_argon,
            hp_pressure_bar=req.hp_pressure_bar,
            lp_pressure_bar=req.lp_pressure_bar,
        )
        res = asu.solve()
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return ASUResponse(
        n2_flow_mol_h=res.n2_flow_mol_h,
        o2_flow_mol_h=res.o2_flow_mol_h,
        ar_flow_mol_h=res.ar_flow_mol_h,
        air_feed_mol_h=res.air_feed_mol_h,
        n2_purity=res.n2_purity,
        o2_purity=res.o2_purity,
        compression_power_kw=res.compression_power_kw,
        n2_recovery=res.n2_recovery,
        o2_recovery=res.o2_recovery,
        hp_column_stages=res.hp_column_stages,
        lp_column_stages=res.lp_column_stages,
        hp_column_pressure_bar=res.hp_column_pressure_bar,
        lp_column_pressure_bar=res.lp_column_pressure_bar,
    )
