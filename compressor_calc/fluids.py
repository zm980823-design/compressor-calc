"""Fluid property queries backed by CoolProp."""

from __future__ import annotations

from typing import Any

try:
    from CoolProp.CoolProp import PhaseSI, PropsSI
except ImportError:  # pragma: no cover - exercised only when dependency is absent.
    PhaseSI = None
    PropsSI = None


WATER_CN = "\u6c34"
STEAM_CN = "\u6c34\u84b8\u6c14"

FLUID_ALIASES = {
    "R32": "R32",
    "R410A": "R410A",
    "R290": "Propane",
    "PROPANE": "Propane",
    "WATER": "Water",
    WATER_CN: "Water",
    STEAM_CN: "Water",
}


def resolve_fluid_name(fluid: str) -> str:
    """Resolve a user-facing fluid name to the CoolProp fluid name."""
    if not isinstance(fluid, str) or not fluid.strip():
        raise ValueError("fluid must be a non-empty string.")

    key = fluid.strip()
    lookup_key = key.upper() if key.isascii() else key
    try:
        return FLUID_ALIASES[lookup_key]
    except KeyError as exc:
        supported = ", ".join(["R32", "R410A", "R290", "Water", WATER_CN, STEAM_CN])
        raise ValueError(
            f"unsupported fluid '{fluid}'. Supported fluids: {supported}."
        ) from exc


def _base_error_response(
    fluid: str, pressure_pa: float, temperature_k: float, message: str
) -> dict[str, Any]:
    """Build a consistent error payload for GUI or CLI callers."""
    return {
        "fluid": fluid,
        "pressure_pa": pressure_pa,
        "temperature_k": temperature_k,
        "error": message,
    }


def get_state_properties(
    fluid: str, pressure_pa: float, temperature_k: float
) -> dict[str, Any]:
    """Return common thermodynamic and transport properties for a P-T state."""
    try:
        if pressure_pa <= 0:
            raise ValueError(f"pressure_pa must be positive, got {pressure_pa}.")
        if temperature_k <= 0:
            raise ValueError(f"temperature_k must be positive, got {temperature_k}.")
        if PropsSI is None or PhaseSI is None:
            raise RuntimeError(
                "CoolProp is not installed. Install dependencies with "
                "'python -m pip install -r requirements.txt'."
            )

        coolprop_fluid = resolve_fluid_name(fluid)
        density = PropsSI("D", "P", pressure_pa, "T", temperature_k, coolprop_fluid)
        enthalpy = PropsSI("H", "P", pressure_pa, "T", temperature_k, coolprop_fluid)
        entropy = PropsSI("S", "P", pressure_pa, "T", temperature_k, coolprop_fluid)
        cp = PropsSI("Cpmass", "P", pressure_pa, "T", temperature_k, coolprop_fluid)
        cv = PropsSI("Cvmass", "P", pressure_pa, "T", temperature_k, coolprop_fluid)
        viscosity = PropsSI("V", "P", pressure_pa, "T", temperature_k, coolprop_fluid)
        conductivity = PropsSI("L", "P", pressure_pa, "T", temperature_k, coolprop_fluid)
        phase = PhaseSI("P", pressure_pa, "T", temperature_k, coolprop_fluid)

        return {
            "fluid": coolprop_fluid,
            "pressure_pa": pressure_pa,
            "temperature_k": temperature_k,
            "density_kg_m3": density,
            "enthalpy_j_kg": enthalpy,
            "entropy_j_kg_k": entropy,
            "cp_j_kg_k": cp,
            "cv_j_kg_k": cv,
            "viscosity_pa_s": viscosity,
            "conductivity_w_m_k": conductivity,
            "phase": phase,
        }
    except Exception as exc:
        return _base_error_response(fluid, pressure_pa, temperature_k, str(exc))
