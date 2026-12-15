"""Verification tests for Track 137/142 O(1) 4D-Lorentz EV BMS EKF Covariance Guard."""

from __future__ import annotations

import numpy as np

from ev_core.lorentz_bms_covariance_guard import lorentz_guard_2x2_covariance


def test_lorentz_bms_guard_prevents_ekf_covariance_collapse():
    rng = np.random.default_rng(142)
    P_raw = np.array([[1e-2, 0.0], [0.0, 1e-2]], dtype=np.float64)
    P_safe = P_raw.copy()
    Q_proc = np.array([[1e-5, 0.0], [0.0, 2e-5]], dtype=np.float64)
    raw_fail = 0
    safe_fail = 0
    interventions = 0
    for k in range(200):
        shock = np.array([[-1.5e-2, 8e-3], [8e-3, -1.2e-2]]) if (k % 25 == 10) else 0.5 * (lambda e: e + e.T)(rng.normal(0, 2e-4, (2, 2)))
        P_raw = P_raw + Q_proc + shock
        P_safe = P_safe + Q_proc + shock
        if float(np.linalg.eigvalsh(P_raw)[0]) <= 0.0:
            raw_fail += 1
        P_safe, ok = lorentz_guard_2x2_covariance(P_safe, min_eig_floor=1e-4)
        if not ok:
            interventions += 1
        if float(np.linalg.eigvalsh(P_safe)[0]) <= 0.0:
            safe_fail += 1
    assert raw_fail >= 50
    assert safe_fail == 0
    assert interventions >= 5
