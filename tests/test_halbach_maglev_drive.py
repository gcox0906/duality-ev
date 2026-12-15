"""Unit tests for Track 143/147 Halbach Inductrack & Superconducting Maglev Drive in duality-ev."""
from __future__ import annotations

from ev_core.halbach_maglev_drive import (
    evaluate_ev_maglev_highway,
    halbach_peak_field_t,
    inductrack_lift_drag,
)


def test_halbach_inductrack_and_sc_maglev_drive() -> None:
    b_gap = halbach_peak_field_t(b_rem_t=1.42, thickness_m=0.05, wavelength_m=0.20, gap_m=0.01)
    assert b_gap > 0.70

    id_res = inductrack_lift_drag(v_m_s=31.2928, v_c_m_s=0.60, f_max_n=25000.0)
    assert abs(id_res["l_over_d"] - (31.2928 / 0.60)) < 1e-9

    hw = evaluate_ev_maglev_highway()
    assert hw["range_ev_mi"] > 630.0
    assert hw["range_supercond_mi"] > 1040.0
    assert hw["sc_energy_saving_pct"] > 38.0
    assert hw["required_pad_area_m2"] < 0.07
    assert hw["mag_pressure_kpa"] > 220.0
