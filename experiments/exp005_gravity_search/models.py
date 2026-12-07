"""Families of quantum materials searched in EXP-005.

All are non-interacting (Gaussian) fermions on a cubic lattice with
finite-range hopping, so every system here is LOCAL.  Nothing in the
families refers to gravity.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common.bloch import HopModel, FuncModel      # noqa: E402

SX = np.array([[0, 1], [1, 0]], complex)
SY = np.array([[0, -1j], [1j, 0]], complex)
SZ = np.array([[1, 0], [0, -1]], complex)
I2 = np.eye(2, dtype=complex)


def rand_herm(n, rng, scale=1.0):
    X = rng.standard_normal((n, n)) + 1j * rng.standard_normal((n, n))
    return scale * 0.5 * (X + X.conj().T)


# ---------------------------------------------------------------------------
# Controls (from EXP-002 / EXP-004)
# ---------------------------------------------------------------------------
def eps_cubic(K):
    return -2.0 * np.cos(K).sum(-1)


def insulator():
    return FuncModel(2, lambda K: eps_cubic(K)[..., None, None] * SZ + 1.0 * SX, "two-orbital insulator")


def generic_insulator():
    """A two-orbital insulator with no special symmetry (so it does respond)."""
    def f(K):
        e = eps_cubic(K)
        return (e[..., None, None] * SZ + 1.2 * SX + 0.4 * np.sin(K[..., 0])[..., None, None] * SY
                + (0.3 * np.cos(K).sum(-1) + 0.2 * np.cos(K[..., 0] + K[..., 1]))[..., None, None] * I2
                + 0.5 * SZ)
    return FuncModel(2, f, "generic insulator")


def metal():
    return FuncModel(1, lambda K: eps_cubic(K)[..., None, None] * np.ones((1, 1)), "cubic metal")


# ---------------------------------------------------------------------------
# Family F1: random local materials
# ---------------------------------------------------------------------------
HALF = [d for d in np.ndindex(5, 5, 5)]
HALF = [tuple(x - 2 for x in d) for d in HALF]
HALF = [d for d in HALF if d > (0, 0, 0)]          # one of each +-d pair


def random_material(rng):
    n = int(rng.choice([1, 2, 3, 4]))
    real = bool(rng.random() < 0.5)                  # time-reversal symmetric?
    p = rng.uniform(0.05, 0.5)
    decay = rng.uniform(0.3, 2.0)
    hops = {(0, 0, 0): rand_herm(n, rng, rng.uniform(0, 2))}
    for d in HALF:
        nn = sum(abs(x) for x in d) == 1
        if nn or rng.random() < p:
            T = rng.standard_normal((n, n)) + (0 if real else 1j) * rng.standard_normal((n, n))
            hops[d] = T * np.exp(-decay * (np.linalg.norm(d) - 1))
    if real:
        hops = {d: T.real.astype(complex) for d, T in hops.items()}
    filling = float(rng.uniform(0.05, 0.95))
    return HopModel(n, hops), filling, {"n": n, "real": real, "p": p, "decay": decay}


# ---------------------------------------------------------------------------
# Family F2: band touchings with dispersion |k|^n at the Fermi level
# ---------------------------------------------------------------------------
def _W(K):
    return (1 - np.cos(K)).sum(-1)            # ~ k^2 / 2 near k = 0


def touching(n, tilt=0.0, lower=0.0):
    """Two bands meeting at k = 0 with E = +-|k|^n (up to anisotropy).
    odd n:  d = W^p (sin kx, sin ky, sin kz) + mass term gapping the doublers
    even n: d = W^p q(k), q a quadratic vector field with only a point zero.
    tilt:   adds tilt * W^(p+1) * identity  (breaks particle-hole symmetry,
            higher order than |k|^n so the touching exponent is unchanged)
    lower:  adds lower * (sin kx, sin ky, sin kz)  (a LOWER-order term that
            spoils the fine tuning; Weyl-like below k ~ lower^(1/(n-1)))."""
    # KNOWN FLAW (found 2026-12-07, after the first F2 runs): the "mass term" does
    # not gap every doubler. For odd n, d = 0 also at k = (0, 0, -pi/2); for even
    # n there are extra zeros where all w_i are equal (cos k_i ~ 0.41). These are
    # linear (Weyl-like) nodes. At tilt = 0 they sit at the Fermi level and add only
    # a subleading regular response; at tilt != 0 they are shifted off the Fermi
    # level and become metallic pockets, so every tilt != 0 result from this
    # function is invalid. A 2-band lattice model cannot avoid this (Nielsen-
    # Ninomiya: an isolated node of nonzero charge needs a partner). See
    # touching4() for a 4-band version whose ONLY node is k = 0.
    if n % 2 == 1:
        p = (n - 1) // 2

        def f(K):
            W = _W(K)
            s = np.sin(K)
            d = (W ** p)[..., None] * s
            d[..., 2] += (W ** (p + 1))
            d = d + lower * s
            h = d[..., 0, None, None] * SX + d[..., 1, None, None] * SY + d[..., 2, None, None] * SZ
            return h + (tilt * W ** (p + 1))[..., None, None] * I2
    else:
        p = (n - 2) // 2

        def f(K):
            W = _W(K)
            w = 2 * (1 - np.cos(K))
            s = np.sin(K)
            q = np.stack([w[..., 0] - w[..., 1], w[..., 1] - w[..., 2], 2 * s[..., 0] * s[..., 1]], -1)
            d = (W ** p)[..., None] * q
            d[..., 2] += (W ** p) * w.prod(-1)
            d = d + lower * s
            h = d[..., 0, None, None] * SX + d[..., 1, None, None] * SY + d[..., 2, None, None] * SZ
            return h + (tilt * W ** (p + 2))[..., None, None] * I2
    return FuncModel(2, f, f"touching n={n} tilt={tilt} lower={lower}")


def touching4(n, tilt=0.0, lower=0.0):
    """Clean odd-n touching, 4 bands (each doubly degenerate):
        h = W^p (sin k . Gamma_123) + W^(p+1) Gamma_4 + tilt * W^(p+1) * 1,  p = (n-1)/2,
    plus lower * (sin k . Gamma_123). |d|^2 = W^2p |sin k|^2 + W^(2p+2) vanishes ONLY
    at k = 0, and for |tilt| < 1 the lower bands stay below 0 and the upper above,
    so at half filling the Fermi level sits exactly at the single node."""
    assert n % 2 == 1
    p = (n - 1) // 2

    def f(K):
        W = _W(K)
        s = np.sin(K)
        c = (W ** p)[..., None] * s + lower * s
        h = (c[..., 0, None, None] * G1 + c[..., 1, None, None] * G2 + c[..., 2, None, None] * G3
             + (W ** (p + 1))[..., None, None] * G4)
        return h + (tilt * W ** (p + 1))[..., None, None] * I4
    return FuncModel(4, f, f"touching4 n={n} tilt={tilt} lower={lower}")


# ---------------------------------------------------------------------------
# Family F3: cubic-symmetric 4-band materials for blind optimisation
# ---------------------------------------------------------------------------
G1 = np.kron(SX, SX); G2 = np.kron(SY, SX); G3 = np.kron(SZ, SX)
G4 = np.kron(I2, SZ); G5 = np.kron(I2, SY); I4 = np.eye(4, dtype=complex)


def _scalars(K):
    c = np.cos(K); c2 = np.cos(2 * K)
    cx, cy, cz = c[..., 0], c[..., 1], c[..., 2]
    ax, ay, az = c2[..., 0], c2[..., 1], c2[..., 2]
    return np.stack([np.ones_like(cx), cx + cy + cz, cx * cy + cy * cz + cz * cx, cx * cy * cz,
                     ax + ay + az, ax * (cy + cz) + ay * (cz + cx) + az * (cx + cy),
                     ax * ay + ay * az + az * ax, ax * cy * cz + ay * cz * cx + az * cx * cy,
                     ax * ay * cz + ay * az * cx + az * ax * cy, ax * ay * az], -1)


def _vectors(K):
    """Ten odd vector-valued lattice functions of range <= 2 (component axis -2)."""
    s, c, s2, c2 = np.sin(K), np.cos(K), np.sin(2 * K), np.cos(2 * K)
    out = []
    for comp in range(3):
        j, l = [a for a in range(3) if a != comp]
        si, s2i = s[..., comp], s2[..., comp]
        cj, cl, c2j, c2l = c[..., j], c[..., l], c2[..., j], c2[..., l]
        out.append(np.stack([si, si * (cj + cl), si * cj * cl, s2i, s2i * (cj + cl), s2i * cj * cl,
                             si * (c2j + c2l), si * c2[..., comp], s2i * (c2j + c2l),
                             si * (c2j * cl + cj * c2l)], -1))
    return np.stack(out, -2)        # (..., 3, 10)


N_PARAM = 40


def cubic_material(theta):
    """theta (40,) -> 4-band model h = d0 + d.Gamma_{1,2,3} + m Gamma_4 + g Gamma_5."""
    theta = np.asarray(theta, float)
    a_d, a_0, a_m, a_g = theta[:10], theta[10:20], theta[20:30], theta[30:40]

    def f(K):
        S = _scalars(K)
        Vv = _vectors(K)
        d = Vv @ a_d
        d0, m, g = S @ a_0, S @ a_m, S @ a_g
        h = (d[..., 0, None, None] * G1 + d[..., 1, None, None] * G2 + d[..., 2, None, None] * G3
             + m[..., None, None] * G4 + g[..., None, None] * G5 + d0[..., None, None] * I4)
        return h
    return FuncModel(4, f, "cubic 4-band")
