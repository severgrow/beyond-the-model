"""Blind geometry estimators.

Every function here receives ONLY a matrix of pairwise mutual information
(or a graph derived from it).  No coordinates, no lattice, no Hamiltonian.
All estimators are invariant under relabelling the sites, so shuffling the
site labels (which the experiment scripts do anyway) cannot leak geometry.
"""
from __future__ import annotations

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph


def knn_graph(I, k):
    """Undirected graph joining each site to its k strongest-MI partners.
    Returns a sparse 0/1 adjacency matrix (symmetrised: edge if either end
    lists the other)."""
    n = I.shape[0]
    idx = np.argpartition(-I, kth=k, axis=1)[:, :k]
    rows = np.repeat(np.arange(n), k)
    A = sparse.coo_matrix((np.ones(n * k), (rows, idx.ravel())), shape=(n, n))
    A = ((A + A.T) > 0).astype(float).tocsr()
    return A


def threshold_graph(I, frac_of_max):
    """Join pairs whose MI exceeds frac_of_max * (largest MI in the state)."""
    A = sparse.csr_matrix((I >= frac_of_max * I.max()).astype(float))
    A.setdiag(0)
    A.eliminate_zeros()
    return A


def ball_growth(A, n_sources=64, rng=None):
    """Mean number of sites within graph distance r of a site, N(r).
    Returns (r, N(r)) averaged over random source sites, and the fraction of
    the graph in the giant component."""
    n = A.shape[0]
    rng = rng or np.random.default_rng(0)
    ncomp, labels = csgraph.connected_components(A, directed=False)
    giant = np.argmax(np.bincount(labels))
    members = np.flatnonzero(labels == giant)
    src = rng.choice(members, size=min(n_sources, len(members)), replace=False)
    D = csgraph.shortest_path(A, method="D", unweighted=True, indices=src)
    D = D[:, members]
    rmax = int(np.nanmax(D[np.isfinite(D)]))
    r = np.arange(0, rmax + 1)
    N = np.array([(D <= ri).sum(axis=1).mean() for ri in r])
    return r, N, len(members) / n


def ball_dimension(r, N, n_total, lo_frac=0.02, hi_frac=0.25):
    """Dimension estimate d = slope of ln N(r) versus ln r, fitted only where
    the ball is big enough to be past the first shell but still small
    compared with the whole space (so it has not wrapped around)."""
    mask = (r >= 1) & (N >= max(lo_frac * n_total, 5)) & (N <= hi_frac * n_total)
    if mask.sum() < 2:
        mask = (r >= 1) & (N <= 0.5 * n_total)
    if mask.sum() < 2:
        return np.nan, mask
    slope = np.polyfit(np.log(r[mask]), np.log(N[mask]), 1)[0]
    return float(slope), mask


def spectral_dimension(A, t_max=None, n_probe=200, rng=None):
    """Spectral dimension from the return probability of a lazy random walk:
        P_return(t) ~ t^(-d_s / 2).
    Returns (t, P(t), d_s(t)) with d_s(t) = -2 dlnP/dlnt.
    Uses a stochastic trace estimator on the giant component."""
    rng = rng or np.random.default_rng(0)
    ncomp, labels = csgraph.connected_components(A, directed=False)
    giant = np.argmax(np.bincount(labels))
    members = np.flatnonzero(labels == giant)
    A = A[members][:, members]
    n = A.shape[0]
    deg = np.asarray(A.sum(axis=1)).ravel()
    Dinv = sparse.diags(1.0 / deg)
    W = 0.5 * (sparse.identity(n) + Dinv @ A)   # lazy walk (kills parity effects)
    W = W.T.tocsr()                              # evolve column distributions
    if t_max is None:
        t_max = 400
    probes = rng.choice(n, size=min(n_probe, n), replace=False)
    X = np.zeros((n, len(probes)))
    X[probes, np.arange(len(probes))] = 1.0
    P = np.zeros(t_max + 1)
    P[0] = 1.0
    for t in range(1, t_max + 1):
        X = W @ X
        P[t] = X[probes, np.arange(len(probes))].mean()
    t = np.arange(t_max + 1)
    return t, P, n


def spectral_dimension_estimate(t, P, n, window=(None, None)):
    """Fit d_s on the scaling window where the walker has left its starting
    neighbourhood but has not yet 'felt' the finite size of the space
    (P well above its long-time floor ~ 1/n)."""
    floor = 1.0 / n
    good = (t >= 4) & (P > 30 * floor)
    if window[0] is not None:
        good &= t >= window[0]
    if window[1] is not None:
        good &= t <= window[1]
    if good.sum() < 4:
        return np.nan, good
    slope = np.polyfit(np.log(t[good]), np.log(P[good]), 1)[0]
    return float(-2 * slope), good


def growth_law(r, N, n_total, hi_frac=0.25):
    """Is the ball growth a power law (finite-dimensional space) or an
    exponential (tree-like / 'infinite-dimensional' space)?

    Fits ln N = a + d ln r  (power law) and ln N = a + b r  (exponential) on
    the range 1 <= r, N <= hi_frac * n_total and returns the RMS residual of
    each fit.  The smaller residual wins.  Needs >= 3 points to be meaningful.
    """
    mask = (r >= 1) & (N <= hi_frac * n_total)
    if mask.sum() < 3:
        return {"n_points": int(mask.sum()), "rms_power": float("nan"),
                "rms_exp": float("nan"), "verdict": "too few points"}
    x, y = r[mask].astype(float), np.log(N[mask])
    res = {}
    for name, xx in (("power", np.log(x)), ("exp", x)):
        coef = np.polyfit(xx, y, 1)
        res[name] = float(np.sqrt(np.mean((np.polyval(coef, xx) - y) ** 2)))
        res[name + "_slope"] = float(coef[0])
    verdict = "power-law (finite dimension)" if res["power"] < res["exp"] else "exponential (no finite dimension)"
    return {"n_points": int(mask.sum()), "rms_power": res["power"], "rms_exp": res["exp"],
            "power_exponent": res["power_slope"], "exp_rate": res["exp_slope"], "verdict": verdict}
