"""Tests for theoretical performance calculations."""

import pytest

from compressor_calc.performance import cooling_capacity, theoretical_mass_flow


def test_theoretical_mass_flow() -> None:
    """Mass flow should follow V_disp * rpm / 60 * rho * eta_v."""
    mass_flow = theoretical_mass_flow(
        displacement_m3_rev=2.5132741229e-6,
        speed_rpm=3600.0,
        suction_density_kg_m3=30.0,
        volumetric_efficiency=0.9,
    )

    assert mass_flow == pytest.approx(0.004071504079098)


def test_cooling_capacity() -> None:
    """Cooling capacity should be mass flow times enthalpy difference."""
    capacity = cooling_capacity(
        mass_flow_kg_s=0.01,
        evaporator_outlet_enthalpy_j_kg=410_000.0,
        evaporator_inlet_enthalpy_j_kg=250_000.0,
    )

    assert capacity == pytest.approx(1600.0)
