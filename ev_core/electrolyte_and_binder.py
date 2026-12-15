"""Tracks 107 & 109: Solid-State Electrolyte Arrhenius Screener & 300% Silicon-Anode Binder Verifier."""

from __future__ import annotations

import math


KB_EV_PER_K = 8.617333262e-5


def arrhenius_li_conductivity_ratio(ea_baseline_ev: float = 0.45, ea_superionic_ev: float = 0.25, temp_k: float = 298.15) -> float:
    """Exact Arrhenius Li+ ionic conductivity speedup exp((Ea_base - Ea_opt) / (k_B T))."""
    return math.exp((ea_baseline_ev - ea_superionic_ev) / (KB_EV_PER_K * temp_k))


def silicon_anode_linear_strain(volume_expansion_factor: float = 3.0) -> float:
    """Exact isotropic linear strain (V/V_0)^(1/3) - 1 under silicon lithiation volume expansion."""
    return (volume_expansion_factor ** (1.0 / 3.0)) - 1.0


def verify_elastic_binder_survival(
    volume_expansion_factor: float = 3.0,
    max_reversible_strain: float = 0.65,
) -> dict[str, float | bool]:
    """Verify whether an elastic self-healing polymer binder survives silicon lithiation without fracture."""
    strain = silicon_anode_linear_strain(volume_expansion_factor)
    return {
        "linear_strain": strain,
        "safety_margin": max_reversible_strain - strain,
        "survives_without_fracture": strain < max_reversible_strain,
    }
