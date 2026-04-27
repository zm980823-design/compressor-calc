"""Tests for compressor geometry calculations."""

import math

import pytest

from compressor_calc.geometry import rolling_piston_displacement


def test_rolling_piston_displacement_example() -> None:
    """The example geometry should match the first-version formula."""
    displacement = rolling_piston_displacement(
        cylinder_diameter_m=0.040,
        roller_diameter_m=0.032,
        eccentricity_m=0.004,
        cylinder_height_m=0.025,
    )

    expected = math.pi * (0.040 - 0.032) * 0.004 * 0.025
    assert displacement == pytest.approx(expected)
    assert displacement * 1_000_000.0 == pytest.approx(2.5132741229)


def test_rolling_piston_displacement_rejects_invalid_diameters() -> None:
    """The cylinder diameter must be greater than the roller diameter."""
    with pytest.raises(ValueError, match="greater than"):
        rolling_piston_displacement(
            cylinder_diameter_m=0.032,
            roller_diameter_m=0.040,
            eccentricity_m=0.004,
            cylinder_height_m=0.025,
        )
