"""Pydantic request/response models for the thermodynamics API."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# EOS
# ---------------------------------------------------------------------------
class EOSRequest(BaseModel):
    """Input for an equation-of-state calculation."""

    T: float = Field(..., gt=0, description="Temperature [K]")
    P: float = Field(..., gt=0, description="Pressure [Pa]")
    Tc: float = Field(..., gt=0, description="Critical temperature [K]")
    Pc: float = Field(..., gt=0, description="Critical pressure [Pa]")
    omega: float = Field(0.0, description="Acentric factor (dimensionless)")
    phase: Literal["vapor", "liquid", "auto"] = "auto"


class EOSResponse(BaseModel):
    Z: float = Field(..., description="Compressibility factor")
    molar_volume: float = Field(..., description="Molar volume [m³/mol]")
    fugacity_coeff: float = Field(..., description="Fugacity coefficient")
    phase: str = Field(..., description="Identified phase")
    all_Z_roots: list[float] = Field(..., description="All real positive Z roots")


# ---------------------------------------------------------------------------
# Activity coefficients
# ---------------------------------------------------------------------------
class WilsonRequest(BaseModel):
    x: list[float] = Field(..., description="Mole fractions")
    Lambda: list[list[float]] = Field(
        ..., description="Wilson interaction matrix (diagonal = 1)"
    )


class NRTLRequest(BaseModel):
    x: list[float] = Field(..., description="Mole fractions")
    tau: list[list[float]] = Field(
        ..., description="NRTL interaction parameters (diagonal = 0)"
    )
    alpha: list[list[float]] = Field(
        ..., description="Non-randomness parameters (symmetric)"
    )


class UNIQUACRequest(BaseModel):
    x: list[float] = Field(..., description="Mole fractions")
    r: list[float] = Field(..., description="Volume parameters")
    q: list[float] = Field(..., description="Surface area parameters")
    tau: list[list[float]] = Field(
        ..., description="UNIQUAC interaction matrix (diagonal = 1)"
    )
    z: float = Field(10.0, description="Lattice coordination number")


class ActivityResponse(BaseModel):
    gamma: list[float] = Field(..., description="Activity coefficients")


# ---------------------------------------------------------------------------
# Flash
# ---------------------------------------------------------------------------
class PTFlashRequest(BaseModel):
    z: list[float] = Field(..., description="Feed mole fractions")
    T: float = Field(..., gt=0, description="Temperature [K]")
    P: float = Field(..., gt=0, description="Pressure [Pa]")
    Tc: list[float] = Field(..., description="Critical temperatures [K]")
    Pc: list[float] = Field(..., description="Critical pressures [Pa]")
    omega: list[float] = Field(..., description="Acentric factors")


class PHFlashRequest(BaseModel):
    z: list[float] = Field(..., description="Feed mole fractions")
    P: float = Field(..., gt=0, description="Pressure [Pa]")
    H_target: float = Field(..., description="Target molar enthalpy [J/mol]")
    Tc: list[float] = Field(..., description="Critical temperatures [K]")
    Pc: list[float] = Field(..., description="Critical pressures [Pa]")
    omega: list[float] = Field(..., description="Acentric factors")
    Cp: list[float] = Field(..., description="Heat capacities [J/(mol·K)]")
    H_vap: list[float] = Field(
        ..., description="Vaporization enthalpies [J/mol]"
    )
    T_ref: float = Field(298.15, description="Reference temperature [K]")
    T_bounds: list[float] = Field(
        [100.0, 600.0], description="Temperature search bounds [K]"
    )


class FlashResponse(BaseModel):
    vapor_fraction: float
    x: list[float] = Field(..., description="Liquid mole fractions")
    y: list[float] = Field(..., description="Vapor mole fractions")
    K: list[float] = Field(..., description="Equilibrium K-values")
    converged: bool
    iterations: int


class PHFlashResponse(BaseModel):
    flash: FlashResponse
    temperature_k: float = Field(..., description="Converged temperature [K]")


# ---------------------------------------------------------------------------
# Flash drum (sepflows)
# ---------------------------------------------------------------------------
class FlashDrumRequest(BaseModel):
    components: list[str] = Field(..., description="Component names")
    z: list[float] = Field(..., description="Feed mole fractions")
    temperature_k: float = Field(..., gt=0, description="Temperature [K]")
    pressure_pa: float = Field(101_325.0, gt=0, description="Pressure [Pa]")


class FlashDrumResponse(BaseModel):
    vapour_fraction: float
    liquid_fraction: float
    x: list[float]
    y: list[float]
    k_values: list[float]
    temperature_k: float
    pressure_pa: float
    components: list[str]
    converged: bool


class FlashDrumSensitivityRequest(BaseModel):
    components: list[str]
    z: list[float]
    temperatures_k: list[float] = Field(
        ..., description="Temperature sweep values [K]"
    )
    pressure_pa: float = Field(101_325.0, gt=0)


# ---------------------------------------------------------------------------
# Transport — heat transfer
# ---------------------------------------------------------------------------
class DittusBoelterRequest(BaseModel):
    Re: float = Field(..., gt=0, description="Reynolds number")
    Pr: float = Field(..., gt=0, description="Prandtl number")
    D: float = Field(..., gt=0, description="Hydraulic diameter [m]")
    k: float = Field(..., gt=0, description="Thermal conductivity [W/(m·K)]")
    heating: bool = Field(True, description="True for heating (n=0.4)")


class ChurchillBernsteinRequest(BaseModel):
    Re: float = Field(..., gt=0, description="Reynolds number")
    Pr: float = Field(..., gt=0, description="Prandtl number")
    D: float = Field(..., gt=0, description="Cylinder diameter [m]")
    k: float = Field(..., gt=0, description="Thermal conductivity [W/(m·K)]")


class NusseltCondensationRequest(BaseModel):
    rho_l: float = Field(..., gt=0, description="Liquid density [kg/m³]")
    rho_v: float = Field(..., gt=0, description="Vapor density [kg/m³]")
    mu_l: float = Field(..., gt=0, description="Liquid viscosity [Pa·s]")
    k_l: float = Field(..., gt=0, description="Liquid conductivity [W/(m·K)]")
    h_fg: float = Field(..., gt=0, description="Latent heat [J/kg]")
    L: float = Field(..., gt=0, description="Plate height [m]")
    T_sat: float = Field(..., gt=0, description="Saturation temperature [K]")
    T_wall: float = Field(..., gt=0, description="Wall temperature [K]")
    g: float = Field(9.81, gt=0, description="Gravity [m/s²]")


class HeatTransferResponse(BaseModel):
    h: float = Field(
        ..., description="Heat transfer coefficient [W/(m²·K)]"
    )


# ---------------------------------------------------------------------------
# Transport — mass transfer
# ---------------------------------------------------------------------------
class SherwoodRequest(BaseModel):
    Re: float = Field(..., ge=0, description="Reynolds number")
    Sc: float = Field(..., gt=0, description="Schmidt number")
    D_AB: float = Field(
        ..., gt=0, description="Binary diffusion coefficient [m²/s]"
    )
    L: float = Field(..., gt=0, description="Characteristic length [m]")
    geometry: Literal["flat_plate", "cylinder", "sphere"] = "flat_plate"


class MassTransferResponse(BaseModel):
    kc: float = Field(
        ..., description="Mass transfer coefficient [m/s]"
    )


class PenetrationTheoryRequest(BaseModel):
    D_AB: float = Field(..., gt=0, description="Diffusion coefficient [m²/s]")
    t_contact: float = Field(..., gt=0, description="Contact time [s]")


# ---------------------------------------------------------------------------
# Transport — pressure drop
# ---------------------------------------------------------------------------
class DarcyWeisbachRequest(BaseModel):
    f: float = Field(..., ge=0, description="Darcy friction factor")
    L: float = Field(..., gt=0, description="Pipe length [m]")
    D: float = Field(..., gt=0, description="Pipe diameter [m]")
    rho: float = Field(..., gt=0, description="Fluid density [kg/m³]")
    U: float = Field(..., description="Mean flow velocity [m/s]")


class ErgunRequest(BaseModel):
    U_s: float = Field(..., description="Superficial velocity [m/s]")
    mu: float = Field(..., gt=0, description="Viscosity [Pa·s]")
    rho: float = Field(..., gt=0, description="Density [kg/m³]")
    D_p: float = Field(..., gt=0, description="Particle diameter [m]")
    L: float = Field(..., gt=0, description="Bed length [m]")
    epsilon: float = Field(
        ..., gt=0, lt=1, description="Void fraction (0, 1)"
    )


class PressureDropResponse(BaseModel):
    delta_P: float = Field(..., description="Pressure drop [Pa]")


# ---------------------------------------------------------------------------
# Kinetics
# ---------------------------------------------------------------------------
class ArrheniusRateRequest(BaseModel):
    T: list[float] = Field(..., description="Temperature(s) [K]")
    A: float = Field(..., gt=0, description="Pre-exponential factor")
    Ea: float = Field(..., description="Activation energy [J/mol]")


class ArrheniusRateResponse(BaseModel):
    k: list[float] = Field(..., description="Rate constant(s)")


class ArrheniusFitRequest(BaseModel):
    T: list[float] = Field(..., description="Temperatures [K]")
    k: list[float] = Field(..., description="Rate constants")


class ArrheniusFitResponse(BaseModel):
    A: float
    Ea: float = Field(..., description="Activation energy [J/mol]")
    A_uncertainty: float
    Ea_uncertainty: float
    r_squared: float


# ---------------------------------------------------------------------------
# Separations — McCabe-Thiele
# ---------------------------------------------------------------------------
class McCabeThieleRequest(BaseModel):
    alpha: float | None = Field(None, gt=0, description="Relative volatility")
    x_D: float = Field(0.95, ge=0, le=1, description="Distillate composition")
    x_B: float = Field(0.05, ge=0, le=1, description="Bottoms composition")
    x_F: float = Field(0.5, ge=0, le=1, description="Feed composition")
    q: float = Field(1.0, description="Feed quality")
    R: float = Field(1.5, gt=0, description="Reflux ratio L/D")


class McCabeThieleResponse(BaseModel):
    n_stages: int
    feed_stage: int
    x_stages: list[float]
    y_stages: list[float]


# ---------------------------------------------------------------------------
# Separations — Kremser
# ---------------------------------------------------------------------------
class KremserAbsorberRequest(BaseModel):
    y_in: float = Field(..., description="Inlet gas mole fraction")
    y_out: float = Field(..., description="Outlet gas mole fraction")
    x_in: float = Field(0.0, description="Inlet liquid mole fraction")
    m: float = Field(..., gt=0, description="Equilibrium slope y* = mx")
    L_over_G: float = Field(..., gt=0, description="Liquid-to-gas ratio")


class KremserStripperRequest(BaseModel):
    x_in: float = Field(..., description="Inlet liquid mole fraction")
    x_out: float = Field(..., description="Outlet liquid mole fraction")
    y_in: float = Field(0.0, description="Inlet gas mole fraction")
    m: float = Field(..., gt=0, description="Equilibrium slope y* = mx")
    L_over_G: float = Field(..., gt=0, description="Liquid-to-gas ratio")


class KremserResponse(BaseModel):
    N: float = Field(..., description="Number of theoretical stages")
    absorption_factor: float
    recovery: float


# ---------------------------------------------------------------------------
# Separations — shortcut distillation (sepflows)
# ---------------------------------------------------------------------------
class ShortcutDistillationRequest(BaseModel):
    light_key: str
    heavy_key: str
    recovery_lk: float = Field(..., gt=0, lt=1)
    recovery_hk: float = Field(..., gt=0, lt=1)
    feed_flow: float = Field(..., gt=0, description="Feed flow [kmol/h]")
    z_lk: float = Field(..., gt=0, lt=1, description="LK mole fraction")
    z_hk: float = Field(..., gt=0, lt=1, description="HK mole fraction")
    pressure_pa: float = Field(101_325.0, gt=0)
    feed_temperature_k: float = Field(337.0, gt=0)
    q: float = Field(1.0)
    reflux_multiplier: float = Field(1.30, gt=1)
    stages_multiplier: float = Field(2.00, gt=1)


class ShortcutDistillationResponse(BaseModel):
    r_min: float
    r_actual: float
    n_min: float
    n_actual: float
    n_feed: float
    alpha_lk_hk: float
    recovery_lk: float
    recovery_hk: float


# ---------------------------------------------------------------------------
# Separations — CO2 capture (sepflows)
# ---------------------------------------------------------------------------
class CO2CaptureRequest(BaseModel):
    removal_target: float = Field(0.90, gt=0, lt=1)
    inlet_co2_mol_h: float = Field(5000.0, gt=0)
    inlet_total_mol_h: float = Field(50_000.0, gt=0)
    absorber_pressure_pa: float = Field(1.1e5, gt=0)
    stripper_pressure_pa: float = Field(1.8e5, gt=0)
    lean_loading: float = Field(0.20, gt=0)
    rich_loading: float = Field(0.48, gt=0)
    amine_concentration_wt: float = Field(30.0, gt=0)
    lrhx_effectiveness: float = Field(0.85, ge=0, le=1)


class CO2CaptureResponse(BaseModel):
    co2_captured_mol_h: float
    co2_removal_fraction: float
    lean_loading: float
    rich_loading: float
    solvent_circulation_mol_h: float
    reboiler_duty_kw: float
    lean_rich_hx_duty_kw: float
    absorber_height_m: float
    converged: bool


# ---------------------------------------------------------------------------
# Separations — cryogenic ASU (sepflows)
# ---------------------------------------------------------------------------
class ASURequest(BaseModel):
    n2_demand_mol_h: float = Field(10_000.0, ge=0)
    o2_demand_mol_h: float = Field(5_000.0, ge=0)
    n2_purity: float = Field(0.9999, ge=0.9, lt=1)
    o2_purity: float = Field(0.9950, ge=0.9, lt=1)
    recover_argon: bool = False
    hp_pressure_bar: float = Field(5.5, gt=0)
    lp_pressure_bar: float = Field(1.35, gt=0)


class ASUResponse(BaseModel):
    n2_flow_mol_h: float
    o2_flow_mol_h: float
    ar_flow_mol_h: float
    air_feed_mol_h: float
    n2_purity: float
    o2_purity: float
    compression_power_kw: float
    n2_recovery: float
    o2_recovery: float
    hp_column_stages: int
    lp_column_stages: int
    hp_column_pressure_bar: float
    lp_column_pressure_bar: float


# ---------------------------------------------------------------------------
# Properties
# ---------------------------------------------------------------------------
class AntoineRequest(BaseModel):
    component: str
    temperature_k: float = Field(..., gt=0, description="Temperature [K]")


class AntoineResponse(BaseModel):
    component: str
    temperature_k: float
    saturation_pressure_pa: float


class BubblePointRequest(BaseModel):
    components: list[str]
    x: list[float] = Field(..., description="Liquid mole fractions")
    pressure_pa: float = Field(101_325.0, gt=0)


class DewPointRequest(BaseModel):
    components: list[str]
    y: list[float] = Field(..., description="Vapor mole fractions")
    pressure_pa: float = Field(101_325.0, gt=0)


class TemperatureResponse(BaseModel):
    temperature_k: float


class RelativeVolatilityRequest(BaseModel):
    component: str
    reference: str
    temperature_k: float = Field(..., gt=0)
    pressure_pa: float = Field(101_325.0, gt=0)


class RelativeVolatilityResponse(BaseModel):
    component: str
    reference: str
    alpha: float


class SpeciesInfo(BaseModel):
    name: str
    molecular_weight: float | None = None
    normal_boiling_point_k: float | None = None
    critical_temperature_k: float | None = None
    critical_pressure_bar: float | None = None
    acentric_factor: float | None = None
    antoine_A: float | None = None
    antoine_B: float | None = None
    antoine_C: float | None = None
