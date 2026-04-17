"""End-to-end tests for the thermodynamics API."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from thermo_api.main import app

client = TestClient(app)


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------
class TestHealth:
    def test_health(self) -> None:
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json() == {"status": "ok"}


# ---------------------------------------------------------------------------
# EOS
# ---------------------------------------------------------------------------
class TestEOS:
    def test_peng_robinson_methane(self) -> None:
        r = client.post(
            "/eos/peng-robinson",
            json={"T": 300, "P": 1e5, "Tc": 190.6, "Pc": 4.6e6, "omega": 0.011},
        )
        assert r.status_code == 200
        data = r.json()
        assert data["phase"] == "supercritical"
        assert 0.99 < data["Z"] < 1.01

    def test_peng_robinson_liquid(self) -> None:
        r = client.post(
            "/eos/peng-robinson",
            json={
                "T": 100, "P": 1e6, "Tc": 190.6, "Pc": 4.6e6,
                "omega": 0.011, "phase": "liquid",
            },
        )
        assert r.status_code == 200
        assert r.json()["phase"] == "liquid"

    def test_van_der_waals(self) -> None:
        r = client.post(
            "/eos/van-der-waals",
            json={"T": 300, "P": 1e5, "Tc": 190.6, "Pc": 4.6e6},
        )
        assert r.status_code == 200
        assert 0.99 < r.json()["Z"] < 1.01

    def test_eos_invalid_temperature(self) -> None:
        r = client.post(
            "/eos/peng-robinson",
            json={"T": -10, "P": 1e5, "Tc": 190.6, "Pc": 4.6e6, "omega": 0.011},
        )
        assert r.status_code == 422


# ---------------------------------------------------------------------------
# Activity coefficients
# ---------------------------------------------------------------------------
class TestActivity:
    def test_wilson(self) -> None:
        r = client.post(
            "/activity/wilson",
            json={"x": [0.4, 0.6], "Lambda": [[1.0, 0.5], [1.5, 1.0]]},
        )
        assert r.status_code == 200
        gamma = r.json()["gamma"]
        assert len(gamma) == 2
        assert all(g > 0 for g in gamma)

    def test_nrtl(self) -> None:
        r = client.post(
            "/activity/nrtl",
            json={
                "x": [0.4, 0.6],
                "tau": [[0.0, 1.5], [0.5, 0.0]],
                "alpha": [[0.0, 0.3], [0.3, 0.0]],
            },
        )
        assert r.status_code == 200
        assert len(r.json()["gamma"]) == 2

    def test_uniquac(self) -> None:
        r = client.post(
            "/activity/uniquac",
            json={
                "x": [0.4, 0.6],
                "r": [2.1055, 1.4311],
                "q": [1.972, 1.432],
                "tau": [[1.0, 0.8], [1.3, 1.0]],
            },
        )
        assert r.status_code == 200
        assert len(r.json()["gamma"]) == 2

    def test_wilson_bad_diagonal(self) -> None:
        r = client.post(
            "/activity/wilson",
            json={"x": [0.5, 0.5], "Lambda": [[2.0, 0.5], [1.5, 1.0]]},
        )
        assert r.status_code == 422


# ---------------------------------------------------------------------------
# Flash
# ---------------------------------------------------------------------------
class TestFlash:
    def test_pt_flash(self) -> None:
        r = client.post(
            "/flash/pt",
            json={
                "z": [0.5, 0.3, 0.2],
                "T": 250, "P": 2e6,
                "Tc": [190.6, 305.3, 369.8],
                "Pc": [4.6e6, 4.87e6, 4.25e6],
                "omega": [0.011, 0.099, 0.152],
            },
        )
        assert r.status_code == 200
        data = r.json()
        assert data["converged"] is True
        assert 0 <= data["vapor_fraction"] <= 1
        assert len(data["x"]) == 3
        assert len(data["y"]) == 3
        # Mole fractions sum to 1
        assert abs(sum(data["x"]) - 1.0) < 1e-6
        assert abs(sum(data["y"]) - 1.0) < 1e-6

    def test_ph_flash(self) -> None:
        r = client.post(
            "/flash/ph",
            json={
                "z": [0.5, 0.5],
                "P": 1e5, "H_target": 5000.0,
                "Tc": [190.6, 305.3],
                "Pc": [4.6e6, 4.87e6],
                "omega": [0.011, 0.099],
                "Cp": [35.7, 52.5],
                "H_vap": [8200.0, 14700.0],
            },
        )
        assert r.status_code == 200
        data = r.json()
        assert "flash" in data
        assert "temperature_k" in data
        assert data["temperature_k"] > 0

    def test_flash_drum(self) -> None:
        r = client.post(
            "/flash/drum",
            json={
                "components": ["methanol", "water"],
                "z": [0.5, 0.5],
                "temperature_k": 350.0,
                "pressure_pa": 101325.0,
            },
        )
        assert r.status_code == 200
        data = r.json()
        assert data["converged"] is True
        assert len(data["x"]) == 2

    def test_flash_drum_sensitivity(self) -> None:
        r = client.post(
            "/flash/drum/sensitivity",
            json={
                "components": ["methanol", "water"],
                "z": [0.5, 0.5],
                "temperatures_k": [340.0, 350.0, 360.0],
                "pressure_pa": 101325.0,
            },
        )
        assert r.status_code == 200
        data = r.json()
        assert len(data) == 3


# ---------------------------------------------------------------------------
# Transport
# ---------------------------------------------------------------------------
class TestTransport:
    def test_dittus_boelter(self) -> None:
        r = client.post(
            "/transport/heat-transfer/dittus-boelter",
            json={"Re": 50000, "Pr": 7.0, "D": 0.025, "k": 0.6},
        )
        assert r.status_code == 200
        assert r.json()["h"] > 0

    def test_churchill_bernstein(self) -> None:
        r = client.post(
            "/transport/heat-transfer/churchill-bernstein",
            json={"Re": 10000, "Pr": 0.7, "D": 0.05, "k": 0.026},
        )
        assert r.status_code == 200
        assert r.json()["h"] > 0

    def test_nusselt_condensation(self) -> None:
        r = client.post(
            "/transport/heat-transfer/nusselt-condensation",
            json={
                "rho_l": 958, "rho_v": 0.6, "mu_l": 2.82e-4,
                "k_l": 0.68, "h_fg": 2.257e6, "L": 1.0,
                "T_sat": 373.15, "T_wall": 363.15,
            },
        )
        assert r.status_code == 200
        assert r.json()["h"] > 0

    def test_sherwood(self) -> None:
        r = client.post(
            "/transport/mass-transfer/sherwood",
            json={"Re": 1000, "Sc": 1.0, "D_AB": 1e-5, "L": 0.1},
        )
        assert r.status_code == 200
        assert r.json()["kc"] > 0

    def test_penetration_theory(self) -> None:
        r = client.post(
            "/transport/mass-transfer/penetration-theory",
            json={"D_AB": 1e-9, "t_contact": 0.1},
        )
        assert r.status_code == 200
        assert r.json()["kc"] > 0

    def test_darcy_weisbach(self) -> None:
        r = client.post(
            "/transport/pressure-drop/darcy-weisbach",
            json={"f": 0.02, "L": 100, "D": 0.05, "rho": 1000, "U": 2.0},
        )
        assert r.status_code == 200
        assert r.json()["delta_P"] > 0

    def test_ergun(self) -> None:
        r = client.post(
            "/transport/pressure-drop/ergun",
            json={
                "U_s": 0.1, "mu": 1e-3, "rho": 1000,
                "D_p": 0.003, "L": 1.0, "epsilon": 0.4,
            },
        )
        assert r.status_code == 200
        assert r.json()["delta_P"] > 0


# ---------------------------------------------------------------------------
# Kinetics
# ---------------------------------------------------------------------------
class TestKinetics:
    def test_arrhenius_rate(self) -> None:
        r = client.post(
            "/kinetics/arrhenius-rate",
            json={"T": [300, 400, 500], "A": 1e13, "Ea": 75000},
        )
        assert r.status_code == 200
        k = r.json()["k"]
        assert len(k) == 3
        # Rate increases with temperature
        assert k[0] < k[1] < k[2]

    def test_arrhenius_fit(self) -> None:
        r = client.post(
            "/kinetics/arrhenius-fit",
            json={
                "T": [300, 350, 400, 450, 500],
                "k": [0.001, 0.01, 0.05, 0.2, 0.5],
            },
        )
        assert r.status_code == 200
        data = r.json()
        assert data["A"] > 0
        assert data["Ea"] > 0
        assert 0 < data["r_squared"] <= 1


# ---------------------------------------------------------------------------
# Separations
# ---------------------------------------------------------------------------
class TestSeparations:
    def test_mccabe_thiele(self) -> None:
        r = client.post(
            "/separations/mccabe-thiele",
            json={"alpha": 2.5, "x_D": 0.95, "x_B": 0.05, "x_F": 0.5, "q": 1.0, "R": 1.5},
        )
        assert r.status_code == 200
        data = r.json()
        assert data["n_stages"] > 0
        assert data["feed_stage"] > 0
        assert len(data["x_stages"]) > 0

    def test_kremser_absorber(self) -> None:
        r = client.post(
            "/separations/kremser/absorber",
            json={"y_in": 0.02, "y_out": 0.002, "x_in": 0.0, "m": 1.5, "L_over_G": 2.0},
        )
        assert r.status_code == 200
        data = r.json()
        assert data["N"] > 0
        assert 0 < data["recovery"] <= 1

    def test_kremser_stripper(self) -> None:
        r = client.post(
            "/separations/kremser/stripper",
            json={"x_in": 0.01, "x_out": 0.001, "y_in": 0.0, "m": 1.5, "L_over_G": 0.5},
        )
        assert r.status_code == 200
        assert r.json()["N"] > 0

    def test_shortcut_distillation(self) -> None:
        r = client.post(
            "/separations/distillation/shortcut",
            json={
                "light_key": "methanol",
                "heavy_key": "water",
                "recovery_lk": 0.95,
                "recovery_hk": 0.95,
                "feed_flow": 1000.0,
                "z_lk": 0.4,
                "z_hk": 0.6,
                "pressure_pa": 101325.0,
                "feed_temperature_k": 337.0,
            },
        )
        assert r.status_code == 200
        data = r.json()
        assert data["n_actual"] > data["n_min"]
        assert data["r_actual"] > data["r_min"]

    def test_co2_capture(self) -> None:
        r = client.post("/separations/co2-capture", json={})
        assert r.status_code == 200
        data = r.json()
        assert data["converged"] is True
        assert data["co2_removal_fraction"] == pytest.approx(0.9, abs=0.01)

    def test_asu(self) -> None:
        r = client.post("/separations/asu", json={})
        assert r.status_code == 200
        data = r.json()
        assert data["compression_power_kw"] > 0
        assert data["hp_column_stages"] > 0


# ---------------------------------------------------------------------------
# Properties
# ---------------------------------------------------------------------------
class TestProperties:
    def test_species_list(self) -> None:
        r = client.get("/properties/species")
        assert r.status_code == 200
        species = r.json()
        assert len(species) > 5
        names = [s["name"] for s in species]
        assert "water" in names
        assert "methanol" in names

    def test_species_by_name(self) -> None:
        r = client.get("/properties/species/water")
        assert r.status_code == 200
        data = r.json()
        assert data["name"] == "water"
        assert data["molecular_weight"] is not None

    def test_species_not_found(self) -> None:
        r = client.get("/properties/species/unobtainium")
        assert r.status_code == 404

    def test_antoine_water_boiling(self) -> None:
        r = client.post(
            "/properties/antoine",
            json={"component": "water", "temperature_k": 373.15},
        )
        assert r.status_code == 200
        p = r.json()["saturation_pressure_pa"]
        # Water boils at ~101325 Pa at 373.15 K
        assert abs(p - 101325) < 500

    def test_bubble_point(self) -> None:
        r = client.post(
            "/properties/bubble-point",
            json={
                "components": ["methanol", "water"],
                "x": [0.5, 0.5],
                "pressure_pa": 101325.0,
            },
        )
        assert r.status_code == 200
        T = r.json()["temperature_k"]
        # Should be between pure boiling points (337.7 and 373.15)
        assert 330 < T < 380

    def test_dew_point(self) -> None:
        r = client.post(
            "/properties/dew-point",
            json={
                "components": ["methanol", "water"],
                "y": [0.5, 0.5],
                "pressure_pa": 101325.0,
            },
        )
        assert r.status_code == 200
        assert r.json()["temperature_k"] > 0

    def test_relative_volatility(self) -> None:
        r = client.post(
            "/properties/relative-volatility",
            json={
                "component": "methanol",
                "reference": "water",
                "temperature_k": 350.0,
            },
        )
        assert r.status_code == 200
        alpha = r.json()["alpha"]
        # Methanol is more volatile than water
        assert alpha > 1.0
