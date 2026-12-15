"""Track 137/142 Hardware Upgrade — Real-Time O(1) 4D-Lorentz EV BMS EKF Covariance Guard.

Guarantees strictly positive-definite 2x2 [SOC, V_polarization] EKF covariance matrices under
aggressive sensor glitches and quantization shocks in O(1) arithmetic (zero eigvalsh calls!),
using the exact Minkowski Lorentz interval t > 0, t^2 - x^2 - y^2 - z^2 > 0!
"""

from __future__ import annotations

import numpy as np


def lorentz_guard_2x2_covariance(P: np.ndarray, min_eig_floor: float = 1e-4) -> tuple[np.ndarray, bool]:
    """O(1) branch-free Lorentz-cone positive-definiteness guard and projector."""
    a = float(np.real(P[0, 0]))
    c = float(np.real(P[1, 1]))
    b = complex(P[0, 1])
    t = 0.5 * (a + c)
    x = 0.5 * (a - c)
    y = float(b.real)
    z = float(b.imag)
    r = float(np.sqrt(x * x + y * y + z * z))
    was_pd = bool(t > 0.0 and (t * t - (x * x + y * y + z * z)) > 0.0)
    t_safe = max(t, r + min_eig_floor)
    if np.iscomplexobj(P):
        out = np.array([[t_safe + x, b], [b.conjugate(), t_safe - x]], dtype=P.dtype)
    else:
        out = np.array([[t_safe + x, y], [y, t_safe - x]], dtype=P.dtype)
    return out, was_pd
