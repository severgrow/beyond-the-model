"""The 'Newtonian score': does a system's entanglement-defined geometry
respond to a disturbance the way Newtonian gravity would?

Definition (see PREREGISTRATION.md for the reasoning)
------------------------------------------------------
Disturb the system with a static wave  cos(q x) V  and measure the in-phase
change A(q) of the entanglement length of links TRANSVERSE to q (summed over
the two transverse directions, as a relative change -dI/I0).

For Newtonian gravity, the corresponding metric response obeys Poisson's
equation, so A(q) ~ 1/q^2 at small q:  a 1/r tail in real space, and a
non-zero 'mass' (ADM mass) that cannot be removed by relabelling points.
Using transverse links makes the measured quantity the gauge-invariant
combination (trace minus longitudinal part) of the metric response, which is
the linearised spatial Ricci scalar divided by q^2 (MATHEMATICAL_FRAMEWORKS.md).

We define the 'mass function'  M(q) = A(q) * (2 - 2 cos q)  (A multiplied by
the inverse lattice Poisson kernel) and its log-slope beta = dlnM/dlnq over
the four smallest wavevectors q = 2 pi m / L, m = 1..4.  Then

        alpha = 2 - beta        (alpha = 2  <=>  exactly Newtonian)

alpha ~ 0: short-range response (analytic, local); alpha < 0: response that
vanishes at long wavelength; alpha ~ 2: Newtonian.
"""
from __future__ import annotations

import numpy as np

M_LIST = (1, 2, 3, 4)
ALPHA_TOL = 0.3            # |alpha - 2| <= 0.3
PHASE_TOL = 0.2            # |B| <= 0.2 |A| at m = 1
MASS_RATIO = (0.7, 1.4)    # M(L=48, m=1) / M(L=32, m=1)
AMP_FLOOR = 1e-8           # below this the system has no linear response


def poisson_kernel(q):
    return 1.0 / (2.0 - 2.0 * np.cos(q))


def alpha_from(q, A):
    q, A = np.asarray(q, float), np.asarray(A, float)
    out = {"max_abs_A": float(np.max(np.abs(A)))}
    if out["max_abs_A"] < AMP_FLOOR:
        out.update(alpha=np.nan, same_sign=False, M1=0.0, verdict="no linear response")
        return out
    M = A / poisson_kernel(q)
    same = bool(np.all(np.sign(A) == np.sign(A[0])))
    if np.any(M == 0):
        beta = np.nan
    else:
        beta = float(np.polyfit(np.log(q), np.log(np.abs(M)), 1)[0])
    out.update(alpha=2.0 - beta, same_sign=same, M1=float(M[0]))
    return out




def evaluate(rows):
    """rows: output of bloch.transverse_response for m = 1..4."""
    q = [r["q"] for r in rows]
    A = [r["A"] for r in rows]
    res = alpha_from(q, A)
    res["A"] = A
    res["q"] = q
    res["B1_over_A1"] = float(abs(rows[0]["B"]) / max(abs(rows[0]["A"]), 1e-300))
    res["imag_resid"] = float(max(r["imag_resid"] for r in rows))
    res["newtonian_at_this_size"] = bool(
        np.isfinite(res["alpha"]) and abs(res["alpha"] - 2) <= ALPHA_TOL and res["same_sign"]
        and res["B1_over_A1"] <= PHASE_TOL)
    return res


def newtonian(res32, res48):
    """Pre-registered acceptance rule: Newtonian at L = 32 AND L = 48, and the
    'mass' M(q_min) stable between the two sizes."""
    if not (res32["newtonian_at_this_size"] and res48["newtonian_at_this_size"]):
        return False
    r = res48["M1"] / res32["M1"] if res32["M1"] != 0 else np.inf
    return bool(MASS_RATIO[0] <= r <= MASS_RATIO[1])
