"""First-order compressor performance calculations."""


def theoretical_mass_flow(
    displacement_m3_rev: float,
    speed_rpm: float,
    suction_density_kg_m3: float,
    volumetric_efficiency: float = 1.0,
) -> float:
    """Calculate theoretical mass flow rate in kg/s."""
    if displacement_m3_rev <= 0:
        raise ValueError(
            f"displacement_m3_rev must be positive, got {displacement_m3_rev}."
        )
    if speed_rpm <= 0:
        raise ValueError(f"speed_rpm must be positive, got {speed_rpm}.")
    if suction_density_kg_m3 <= 0:
        raise ValueError(
            f"suction_density_kg_m3 must be positive, got {suction_density_kg_m3}."
        )
    if not 0 < volumetric_efficiency <= 1.2:
        raise ValueError(
            "volumetric_efficiency must be greater than 0 and less than or equal to 1.2."
        )

    return (
        displacement_m3_rev
        * speed_rpm
        / 60.0
        * suction_density_kg_m3
        * volumetric_efficiency
    )


def cooling_capacity(
    mass_flow_kg_s: float,
    evaporator_outlet_enthalpy_j_kg: float,
    evaporator_inlet_enthalpy_j_kg: float,
) -> float:
    """Estimate evaporator cooling capacity in W."""
    if mass_flow_kg_s < 0:
        raise ValueError(f"mass_flow_kg_s must not be negative, got {mass_flow_kg_s}.")

    return mass_flow_kg_s * (
        evaporator_outlet_enthalpy_j_kg - evaporator_inlet_enthalpy_j_kg
    )
