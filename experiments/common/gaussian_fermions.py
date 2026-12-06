"""Tools for free-fermion (Gaussian) quantum states on arbitrary graphs.

Why this exists
---------------
For non-interacting fermions, the full quantum state is encoded in the
"correlation matrix"  C[i, j] = <c_i^dagger c_j>  (Peschel 2003,
cond-mat/0212631).  The entanglement entropy of any set of sites A follows
from the eigenvalues nu of the block C[A, A]:

    S(A) = - sum_k [ nu_k ln nu_k + (1 - nu_k) ln (1 - nu_k) ]

This lets us study entanglement in systems of thousands of sites exactly,
where a brute-force quantum simulation would need 2^N numbers.

All entropies are in nats (natural logarithm).
"""
from __future__ import annotations

import numpy as np


# ----------------------------------------------------------------------------
# Graphs / Hamiltonians
# ----------------------------------------------------------------------------
def lattice_edges(shape, periodic=True):
    """Nearest-neighbour edges of a hyper-cubic lattice with given shape.

    Returns (edges, coords, sublattice) where sublattice = (-1)^(sum of coords).
    """
    shape = tuple(shape)
    n = int(np.prod(shape))
    idx = np.arange(n).reshape(shape)
    coords = np.stack(np.unravel_index(np.arange(n), shape), axis=1)
    edges = []
    for ax, L in enumerate(shape):
        if L == 1:
            continue
        a = idx
        b = np.roll(idx, -1, axis=ax)
        if not periodic:
            sl = [slice(None)] * len(shape)
            sl[ax] = slice(0, L - 1)
            a, b = a[tuple(sl)], b[tuple(sl)]
        elif L == 2:  # avoid double edge
            sl = [slice(None)] * len(shape)
            sl[ax] = slice(0, 1)
            a, b = a[tuple(sl)], b[tuple(sl)]
        edges.append(np.stack([a.ravel(), b.ravel()], axis=1))
    edges = np.concatenate(edges, axis=0)
    sub = 1 - 2 * (coords.sum(axis=1) % 2)
    return edges, coords, sub


def random_bipartite_regular_edges(n_half, degree, rng):
    """Random bipartite graph: `degree` random perfect matchings between two
    halves A = {0..n_half-1}, B = {n_half..2 n_half-1}.  Locally tree-like:
    it has NO finite-dimensional geometry (control case)."""
    edges = set()
    for _ in range(degree):
        while True:
            perm = rng.permutation(n_half)
            new = {(i, n_half + int(perm[i])) for i in range(n_half)}
            if not (new & edges):
                edges |= new
                break
    edges = np.array(sorted(edges))
    sub = np.concatenate([np.ones(n_half, int), -np.ones(n_half, int)])
    return edges, sub


def hopping_hamiltonian(n, edges, t=1.0, onsite=None):
    """H = -t sum_<ij> (c_i^dag c_j + h.c.) + sum_i onsite_i n_i  (real symmetric)."""
    H = np.zeros((n, n))
    np.add.at(H, (edges[:, 0], edges[:, 1]), -t)
    np.add.at(H, (edges[:, 1], edges[:, 0]), -t)
    if onsite is not None:
        H[np.diag_indices(n)] += onsite
    return H


# ----------------------------------------------------------------------------
# States
# ----------------------------------------------------------------------------
def ground_state_correlations(H, n_particles=None):
    """Correlation matrix of the ground state (lowest n_particles levels filled;
    default: half filling)."""
    n = H.shape[0]
    if n_particles is None:
        n_particles = n // 2
    w, v = np.linalg.eigh(H)
    occ = v[:, :n_particles]
    gap = w[n_particles] - w[n_particles - 1]
    return occ @ occ.T, w, gap


def random_eigenstate_correlations(H, rng, n_particles=None):
    """A random highly-excited energy eigenstate: fill a RANDOM half of the
    single-particle levels of the same Hamiltonian."""
    n = H.shape[0]
    if n_particles is None:
        n_particles = n // 2
    _, v = np.linalg.eigh(H)
    pick = rng.choice(n, size=n_particles, replace=False)
    occ = v[:, pick]
    return occ @ occ.T


def random_gaussian_state_correlations(n, rng, n_particles=None):
    """A random Slater determinant (Haar-random orbitals): a 'typical' Gaussian
    state with no reference to any Hamiltonian or geometry."""
    if n_particles is None:
        n_particles = n // 2
    q, _ = np.linalg.qr(rng.standard_normal((n, n_particles)))
    return q @ q.T


# ----------------------------------------------------------------------------
# Entanglement
# ----------------------------------------------------------------------------
def _h(x):
    """Binary entropy term -x ln x - (1-x) ln(1-x), safe at the ends."""
    x = np.clip(x, 1e-300, 1 - 1e-16)
    return -x * np.log(x) - (1 - x) * np.log1p(-x)


def entropy_of_subset(C, sites):
    nu = np.linalg.eigvalsh(C[np.ix_(sites, sites)])
    return float(_h(nu).sum())


def pairwise_mutual_information(C, small=1e-3):
    """Mutual information I(i:j) = S(i) + S(j) - S(ij) for ALL pairs of sites.

    For pair (i, j) the reduced state is fixed by a = C_ii, b = C_jj, c = C_ij.
    The exact formula subtracts nearly equal numbers when c is tiny, so for
    |c| < `small` we use the leading-order expansion, which is numerically
    stable down to machine underflow:

        I ~= |c|^2 * [g(b) - g(a)] / (a - b),   g(x) = ln((1-x)/x)
        (-> |c|^2 / (a (1 - a)) when a = b)
    """
    d = np.real(np.diag(C)).copy()
    a = d[:, None]
    b = d[None, :]
    c2 = np.abs(C) ** 2
    # exact branch
    mean = 0.5 * (a + b)
    rad = np.sqrt((0.5 * (a - b)) ** 2 + c2)
    lam_p = np.clip(mean + rad, 0.0, 1.0)
    lam_m = np.clip(mean - rad, 0.0, 1.0)
    I_exact = _h(a) + _h(b) - _h(lam_p) - _h(lam_m)
    # perturbative branch
    g = lambda x: np.log1p(-x) - np.log(x)
    dc = np.clip(d, 1e-300, 1 - 1e-16)
    ga, gb = g(dc)[:, None], g(dc)[None, :]
    diff = a - b
    with np.errstate(divide="ignore", invalid="ignore"):
        slope = np.where(np.abs(diff) > 1e-9, (gb - ga) / diff,
                         1.0 / (dc[:, None] * (1 - dc[:, None])))
    I_pert = c2 * slope
    I = np.where(np.sqrt(c2) < small, I_pert, I_exact)
    I = np.maximum(I, 0.0)
    np.fill_diagonal(I, 0.0)
    return I
