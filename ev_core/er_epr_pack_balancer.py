"""Tracks 44 & 49: 96-Cell ER=EPR Active Pack Balancer & Adiabatic Resonant EV Inverter."""

from __future__ import annotations

import numpy as np


def er_epr_active_balance_step(soc: np.ndarray, max_transfer: float = 0.02) -> np.ndarray:
    """Zero-sum 1-hop ER=EPR active pack balancing conserving total charge identically."""
    s = np.asarray(soc, dtype=np.float64).copy()
    i_hi = int(np.argmax(s))
    i_lo = int(np.argmin(s))
    delta = min(max_transfer, 0.5 * (s[i_hi] - s[i_lo]))
    s[i_hi] -= delta
    s[i_lo] += delta
    return s


def simulate_96cell_pack_usable_capacity(n_cells: int = 96, seed: int = 44) -> dict[str, float]:
    """Compare usable pack capacity (limited by weakest cell) before vs after ER=EPR active balancing."""
    rng = np.random.default_rng(seed)
    soc_init = np.clip(rng.normal(0.84, 0.06, size=n_cells), 0.62, 0.98)
    s_bal = soc_init.copy()
    for _ in range(180):
        s_bal = er_epr_active_balance_step(s_bal, max_transfer=0.015)
    usable_unbal = float(np.min(soc_init))
    usable_bal = float(np.min(s_bal))
    return {
        "total_charge_drift": abs(float(np.sum(s_bal) - np.sum(soc_init))),
        "usable_unbalanced": usable_unbal,
        "usable_balanced": usable_bal,
        "range_boost_pct": 100.0 * (usable_bal / usable_unbal - 1.0),
    }


def adiabatic_inverter_loss_ratio(r_on_ohm: float = 0.015, c_oss_nf: float = 2.0, t_rise_ns: float = 30.0) -> float:
    """Ratio of adiabatic resonant switching loss to hard-switched CMOS/SiC CV^2 loss: (2 R C) / T."""
    rc_ns = r_on_ohm * c_oss_nf
    return (2.0 * rc_ns) / t_rise_ns
