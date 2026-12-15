"""Verification Suite for Duality EV Standalone Hardware/Firmware Stack."""

from __future__ import annotations

import math
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ev_core.electrolyte_and_binder import (
    arrhenius_li_conductivity_ratio,
    verify_elastic_binder_survival,
)
from ev_core.er_epr_pack_balancer import (
    adiabatic_inverter_loss_ratio,
    simulate_96cell_pack_usable_capacity,
)
from ev_core.solid_state_bms import (
    FARADAY,
    R_GAS,
    butler_volmer_current,
    design_zero_dendrite_ev_fast_charge,
    estimate_solid_state_ev_pack_metrics,
    sands_time_seconds,
    simulate_lithium_plating_interface,
)


def test_track110_solid_state_bms_dendrite_suppression_and_600mi_range():
    f_rt = FARADAY / (R_GAS * 298.15)
    assert abs(butler_volmer_current(0.05) - 2.0 * 2.5 * math.sinh(0.5 * f_rt * 0.05)) < 1e-12
    assert abs(sands_time_seconds(2.0) / sands_time_seconds(4.0) - 4.0) < 1e-12

    horizon_min, n_steps, target_charge = 14.0, 280, 42.0
    dt = horizon_min / n_steps
    t = np.linspace(0.0, horizon_min, n_steps)
    raw = np.where(t < 4.5, 7.5, 0.87)
    naive = raw * (target_charge / float(np.sum(raw) * dt))
    bms, _ = design_zero_dendrite_ev_fast_charge(target_charge, horizon_min=horizon_min, n_steps=n_steps)

    rn = simulate_lithium_plating_interface(naive, dt=dt, j_crit=3.5, seed=110)
    rb = simulate_lithium_plating_interface(bms, dt=dt, j_crit=3.5, seed=110)
    assert abs(rn["total_charge"] - rb["total_charge"]) < 1e-9
    assert rn["max_dendrite_spike"] / max(rb["max_dendrite_spike"], 1e-9) > 4.0
    assert rb["copper_loss"] < 0.70 * rn["copper_loss"]

    pack = estimate_solid_state_ev_pack_metrics()
    assert pack["range_solid_miles"] > 580.0
    assert pack["range_gain_pct"] > 80.0


def test_tracks44_49_er_epr_pack_balancing_and_adiabatic_inverter():
    bal = simulate_96cell_pack_usable_capacity(96, seed=44)
    assert bal["total_charge_drift"] < 1e-12
    assert bal["range_boost_pct"] > 15.0
    assert adiabatic_inverter_loss_ratio() < 0.05


def test_tracks107_109_superionic_electrolyte_and_300pct_silicon_binder():
    assert arrhenius_li_conductivity_ratio(0.45, 0.25) > 2000.0
    res = verify_elastic_binder_survival(3.0, max_reversible_strain=0.65)
    assert res["survives_without_fracture"] is True
    assert abs(float(res["linear_strain"]) - (3.0 ** (1.0 / 3.0) - 1.0)) < 1e-9
