"""Common unit conversions used by the compressor calculator."""


def c_to_k(celsius: float) -> float:
    """Convert degree Celsius to kelvin."""
    return celsius + 273.15


def k_to_c(kelvin: float) -> float:
    """Convert kelvin to degree Celsius."""
    return kelvin - 273.15


def mpa_to_pa(mpa: float) -> float:
    """Convert MPa to Pa."""
    return mpa * 1_000_000.0


def pa_to_mpa(pa: float) -> float:
    """Convert Pa to MPa."""
    return pa / 1_000_000.0


def mm_to_m(mm: float) -> float:
    """Convert millimetres to metres."""
    return mm / 1000.0


def m3_to_cm3(m3: float) -> float:
    """Convert cubic metres to cubic centimetres."""
    return m3 * 1_000_000.0


def cm3_to_m3(cm3: float) -> float:
    """Convert cubic centimetres to cubic metres."""
    return cm3 / 1_000_000.0


def jkg_to_kjkg(value_j_kg: float) -> float:
    """Convert J/kg to kJ/kg."""
    return value_j_kg / 1000.0


def kjkg_to_jkg(value_kj_kg: float) -> float:
    """Convert kJ/kg to J/kg."""
    return value_kj_kg * 1000.0


def w_to_kw(w: float) -> float:
    """Convert W to kW."""
    return w / 1000.0
