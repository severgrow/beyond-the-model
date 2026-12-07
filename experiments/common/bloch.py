"""Exact linear response of entanglement for translation-invariant
non-interacting (Gaussian) fermion systems on a 3D lattice.

Why this exists
---------------
EXP-002/004 diagonalised whole lattices (minutes per system).  To SEARCH over
thousands of quantum materials we need something much faster.  For a
translation-invariant system with Bloch Hamiltonian h(k) (an n x n matrix for
each crystal momentum k), the response of the state to a wave-shaped
disturbance

        dH = sum_x  exp(i q.x)  V  (on every unit cell x;  V is n x n)

can be written exactly (first order in V) as

  d rho(x, x+e) = exp(i q.x) * D_e(q),
  D_e(q) = (1/N) sum_k exp(-i (k-q).e)  U_k [F o (U_k^+ V U_{k-q})] U_{k-q}^+ ,
  F_nm   = (f_n(k) - f_m(k-q)) / (E_n(k) - E_m(k-q))   (0 if f_n = f_m)

where U_k, E_k, f_k are band eigenvectors, energies and occupations (0/1).
This is ordinary second-order perturbation theory written in the band basis;
it costs O(N) per q instead of O(N^3).

Conventions
-----------
Real-space hopping blocks T_d: H(x+d, x) = T_d,  h(k) = sum_d T_d exp(-i k.d).
One-particle density matrix rho(xa, yb) = <projector onto occupied states>.
k-grid is offset by half a spacing (antiperiodic boundary conditions), so the
point k = 0 is never on the grid (avoids exactly-degenerate ground states at
band-touching points).  Entropies are in nats.
"""
from __future__ import annotations

import numpy as np


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------
class HopModel:
    """Model given by a dictionary of real-space hopping blocks {d: T_d}.
    Hermitian conjugates T_{-d} = T_d^+ are added automatically for d != 0."""

    def __init__(self, n, hops):
        self.n = n
        full = {}
        for d, T in hops.items():
            d = tuple(int(x) for x in d)
            T = np.asarray(T, dtype=complex)
            if d == (0, 0, 0):
                full[d] = full.get(d, 0) + 0.5 * (T + T.conj().T)
            else:
                md = tuple(-x for x in d)
                full[d] = full.get(d, 0) + T
                full[md] = full.get(md, 0) + T.conj().T
        self.hops = full

    def hk(self, K):
        out = np.zeros(K.shape[:-1] + (self.n, self.n), dtype=complex)
        for d, T in self.hops.items():
            ph = np.exp(-1j * (K @ np.array(d, float)))
            out += ph[..., None, None] * T
        return 0.5 * (out + np.conj(np.swapaxes(out, -1, -2)))


class FuncModel:
    """Model given directly by a function K -> h(K) (array (...,n,n))."""

    def __init__(self, n, func, name=""):
        self.n, self.func, self.name = n, func, name

    def hk(self, K):
        h = self.func(K)
        return 0.5 * (h + np.conj(np.swapaxes(h, -1, -2)))


# ---------------------------------------------------------------------------
# Ground state on an L x L x L grid
# ---------------------------------------------------------------------------
def kgrid(L, offset=0.5):
    k = 2 * np.pi * (np.arange(L) + offset) / L
    return np.stack(np.meshgrid(k, k, k, indexing="ij"), axis=-1)       # (L,L,L,3)


def solve(model, L, filling, window_frac=0.03, offset=0.5):
    """Diagonalise h(k) on the grid and fill the lowest states.  The chemical
    potential is put in the largest finite-size gap within +-window of the
    target filling, so the ground state is unique ('closed shell')."""
    K = kgrid(L, offset)
    E, U = np.linalg.eigh(model.hk(K))
    allE = np.sort(E.ravel())
    Ns = allE.size
    target = int(round(filling * Ns))
    w = int(window_frac * Ns)
    if w == 0:                                        # exact filling requested
        j = max(1, min(Ns - 1, target))
        # Never split a degenerate level (that would put dE ~ 1e-16 in F_nm): if the
        # requested filling lands inside a degenerate multiplet, move to the nearest
        # filling that does not. Band-touching models are unaffected (their gap at
        # the node is finite on the shifted grid); metals move by a few states.
        tol = 1e-11 * max(1.0, allE[-1] - allE[0])
        if allE[j] - allE[j - 1] <= tol:
            for dj in range(1, Ns):
                cand = [x for x in (j - dj, j + dj) if 1 <= x <= Ns - 1 and allE[x] - allE[x - 1] > tol]
                if cand:
                    j = cand[0]; break
        mu = 0.5 * (allE[j] + allE[j - 1])
        return {"K": K, "E": E - mu, "U": U, "f": (E < mu).astype(float), "L": L,
                "n": model.n, "mu": float(mu), "gap": float(allE[j] - allE[j - 1]),
                "filling": j / Ns, "bandwidth": float(allE[-1] - allE[0])}
    w = max(3, w)
    lo, hi = max(1, target - w), min(Ns - 1, target + w)
    gaps = allE[lo:hi + 1] - allE[lo - 1:hi]
    j = lo + int(np.argmax(gaps))
    mu = 0.5 * (allE[j] + allE[j - 1])
    gap = float(allE[j] - allE[j - 1])
    return {"K": K, "E": E - mu, "U": U, "f": (E < mu).astype(float), "L": L,
            "n": model.n, "mu": float(mu), "gap": gap, "filling": j / Ns,
            "bandwidth": float(allE[-1] - allE[0])}


def rho_block(st, e):
    """rho(x, x+e) = (1/N) sum_k exp(-i k.e) P(k)  (n x n)."""
    U, f, K = st["U"], st["f"], st["K"]
    P = np.einsum("...an,...n,...bn->...ab", U, f, U.conj())
    ph = np.exp(-1j * (K @ np.array(e, float)))
    n = P.shape[-1]
    return np.tensordot(ph.reshape(-1), P.reshape(-1, n, n), axes=(0, 0)) / ph.size


# ---------------------------------------------------------------------------
# Linear response to a plane-wave disturbance
# ---------------------------------------------------------------------------
def response_blocks(st, V, m, offsets):
    """D_e(q) for q = 2 pi m / L (m = integer 3-vector) and every e in offsets."""
    E, U, f, K, L = st["E"], st["U"], st["f"], st["K"], st["L"]
    sh = tuple(int(x) for x in m)
    Eq = np.roll(E, sh, axis=(0, 1, 2))
    Uq = np.roll(U, sh, axis=(0, 1, 2))
    fq = np.roll(f, sh, axis=(0, 1, 2))
    df = f[..., :, None] - fq[..., None, :]
    dE = E[..., :, None] - Eq[..., None, :]
    with np.errstate(divide="ignore", invalid="ignore"):
        F = np.where(df != 0, df / dE, 0.0)
    Vk = np.einsum("...an,ab,...bm->...nm", U.conj(), V, Uq)
    M = np.einsum("...an,...nm,...bm->...ab", U, F * Vk, Uq.conj())
    qv = 2 * np.pi * np.array(m, float) / L
    out = {}
    for e in offsets:
        ph = np.exp(-1j * ((K - qv) @ np.array(e, float)))
        out[tuple(e)] = np.tensordot(ph.reshape(-1), M.reshape(-1, M.shape[-2], M.shape[-1]),
                                     axes=(0, 0)) / ph.size
    return out


def _entropy_and_grad(rho):
    lam, W = np.linalg.eigh(0.5 * (rho + rho.conj().T))
    lam = np.clip(lam, 1e-13, 1 - 1e-13)
    S = float(np.sum(-lam * np.log(lam) - (1 - lam) * np.log1p(-lam)))
    G = (W * np.log((1 - lam) / lam)) @ W.conj().T          # dS = Tr[G drho]
    return S, G


def link_geometry(st, e):
    """Mutual information I0 of the link (cell x, cell x+e) and the gradient
    matrices needed for its first-order change."""
    n = st["n"]
    r0, re = rho_block(st, (0, 0, 0)), rho_block(st, e)
    AB = np.block([[r0, re], [re.conj().T, r0]])
    SA, GA = _entropy_and_grad(r0)
    SAB, GAB = _entropy_and_grad(AB)
    return {"I0": 2 * SA - SAB, "GA": GA, "GAB": GAB, "n": n}


def link_response(geo, D, e, m, L):
    """First-order change of the link mutual information for the source
    exp(i q.x) V (amplitude multiplying exp(i q.x))."""
    n = geo["n"]
    qv = 2 * np.pi * np.array(m, float) / L
    ph = np.exp(1j * qv @ np.array(e, float))
    e = tuple(e)
    me = tuple(-x for x in e)
    D0, De, Dme = D[(0, 0, 0)], D[e], D[me]
    blk = np.block([[D0, De], [ph * Dme, ph * D0]])
    dI = np.trace(geo["GA"] @ D0) + np.trace(geo["GA"] @ (ph * D0)) - np.trace(geo["GAB"] @ blk)
    return complex(dI)


# ---------------------------------------------------------------------------
# The observable used by the gravity score
# ---------------------------------------------------------------------------
UNIT = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}


def transverse_response(st, V, m_list, axis="x", geos=None):
    """For sources exp(+-i q.x) V with q along `axis`, return for each m the
    in-phase response of the relative entanglement-distance change of links
    TRANSVERSE to q:  A = sum_{e perp q} (-dI/I0)  (cos component), plus the
    out-of-phase part B and a consistency number (imaginary residue)."""
    trans = [a for a in "xyz" if a != axis]
    if geos is None:
        geos = {a: link_geometry(st, UNIT[a]) for a in trans}
    offs = [(0, 0, 0)] + [UNIT[a] for a in trans] + [tuple(-x for x in UNIT[a]) for a in trans]
    rows = []
    for m in m_list:
        mv = np.array(UNIT[axis]) * m
        Dp = response_blocks(st, V, mv, offs)
        Dm = response_blocks(st, V, -mv, offs)
        A = B = resid = 0.0
        for a in trans:
            e = UNIT[a]
            Rp = link_response(geos[a], Dp, e, mv, st["L"])
            Rm = link_response(geos[a], Dm, e, -mv, st["L"])
            I0 = geos[a]["I0"]
            a_c = 0.5 * (Rp + Rm)          # cos(q.x) coefficient
            b_c = 0.5j * (Rp - Rm)         # sin(q.x) coefficient
            A += -a_c.real / I0
            B += -b_c.real / I0
            resid = max(resid, abs(a_c.imag) + abs(b_c.imag))
        rows.append({"m": m, "q": 2 * np.pi * m / st["L"], "A": A, "B": B, "imag_resid": resid})
    return rows, geos


def density_response(st, V, Q, m_list, axis="x"):
    """In-phase response of <Q> per cell to the source exp(+-i q.x) V."""
    out = []
    for m in m_list:
        mv = np.array(UNIT[axis]) * m
        Dp = response_blocks(st, V, mv, [(0, 0, 0)])[(0, 0, 0)]
        Dm = response_blocks(st, V, -mv, [(0, 0, 0)])[(0, 0, 0)]
        # <Q> = Tr[rho(x,x) Q]  (rho(xa,xb) convention: Tr[Q^T rho] = Tr[rho Q] for Hermitian Q... use sum Q_ba rho_ab)
        val = 0.5 * (np.einsum("ab,ba->", Dp, Q) + np.einsum("ab,ba->", Dm, Q))
        out.append(float(val.real))
    return np.array(out)


# ---------------------------------------------------------------------------
# Brute-force real-space check (small systems only)
# ---------------------------------------------------------------------------
def realspace_hamiltonian(model, L):
    """Full real-space H on an L^3 torus with antiperiodic boundary conditions
    (matches the half-shifted k-grid).  Only for HopModel."""
    n = model.n
    N = L ** 3
    H = np.zeros((N * n, N * n), dtype=complex)
    coords = np.stack(np.unravel_index(np.arange(N), (L, L, L)), axis=1)
    for d, T in model.hops.items():
        tgt = coords + np.array(d)
        wraps = np.floor_divide(tgt, L)
        sign = (-1.0) ** wraps.sum(axis=1)
        tgt = np.mod(tgt, L)
        ti = np.ravel_multi_index(tgt.T, (L, L, L))
        for x in range(N):
            H[ti[x] * n:(ti[x] + 1) * n, x * n:(x + 1) * n] += sign[x] * T
    return 0.5 * (H + H.conj().T), coords
