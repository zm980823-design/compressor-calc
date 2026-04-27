"""Geometry calculations for rolling piston compressors."""

from __future__ import annotations

import math


def _require_positive(name: str, value: float) -> None:
    if value <= 0:
        raise ValueError(f"{name} must be positive, got {value}.")


def rolling_piston_displacement(
    cylinder_diameter_m: float,
    roller_diameter_m: float,
    eccentricity_m: float,
    cylinder_height_m: float,
    cylinders: int = 1,
) -> float:
    """Calculate theoretical rolling piston displacement in m^3/rev."""
    _require_positive("cylinder_diameter_m", cylinder_diameter_m)
    _require_positive("roller_diameter_m", roller_diameter_m)
    _require_positive("eccentricity_m", eccentricity_m)
    _require_positive("cylinder_height_m", cylinder_height_m)

    if cylinders <= 0:
        raise ValueError(f"cylinders must be a positive integer, got {cylinders}.")
    if int(cylinders) != cylinders:
        raise ValueError(f"cylinders must be an integer, got {cylinders}.")
    if cylinder_diameter_m <= roller_diameter_m:
        raise ValueError(
            "cylinder_diameter_m must be greater than roller_diameter_m."
        )

    return (
        math.pi
        * (cylinder_diameter_m - roller_diameter_m)
        * eccentricity_m
        * cylinder_height_m
        * int(cylinders)
    )
