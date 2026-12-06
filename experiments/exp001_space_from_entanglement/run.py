"""EXP-001  Can the shape and dimension of space be recovered from quantum
entanglement alone?

Protocol
--------
1. Build a quantum state of N fermions-on-sites (several different cases).
2. Compute the mutual information I(i:j) between every pair of sites.
3. SHUFFLE the site labels and throw away everything except the matrix I.
4. A "blind analyst" (functions in common/geometry_estimators.py) must decide
   who is next to whom, and what the dimension of the space is.
5. Un-shuffle only to score the analyst against the hidden truth.

Run:  python experiments/exp001_space_from_entanglement/run.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import gaussian_fermions as gf      # noqa: E402
from common import geometry_estimators as ge    # noqa: E402

SEED = 20261206
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)


# ----------------------------------------------------------------------------
def gap_rule_graph(I, n_min_deg=2, n_max_deg=20):
    """Parameter-free neighbour rule.  Sort all pair MIs from strongest to
    weakest and cut at the biggest multiplicative drop, searching only cuts
    that leave an average degree between n_min_deg and n_max_deg.
    Returns (adjacency, mean_degree, drop_factor)."""
    n = I.shape[0]
    iu = np.triu_indices(n, 1)
    vals = I[iu]
    top = min(len(vals), n_max_deg * n // 2 + 1)
    part = np.partition(vals, len(vals) - top)[len(vals) - top:]
    s = np.sort(part)[::-1]
    lo = n_min_deg * n // 2 - 1
    with np.errstate(divide="ignore"):
        ratios = s[lo:-1] / np.maximum(s[lo + 1:], 1e-300)
    j = int(np.argmax(ratios)) + lo
    thr = 0.5 * (s[j] + s[j + 1])
    A = sparse.csr_matrix((I > thr).astype(float))
    return A, float(A.sum() / n), float(ratios[j - lo])


def score_against_truth(A_blind, edges_true, n):
    T = sparse.coo_matrix((np.ones(len(edges_true)), (edges_true[:, 0], edges_true[:, 1])),
                          shape=(n, n))
    T = ((T + T.T) > 0).astype(float).tocsr()
    inter = A_blind.multiply(T).sum()
    precision = inter / max(A_blind.sum(), 1)
    recall = inter / T.sum()
    return float(precision), float(recall), T


def analyse(name, C, edges_true, rng, notes=""):
    """Blind analysis of one state.  `edges_true` is used ONLY for scoring."""
    t0 = time.time()
    n = C.shape[0]
    perm = rng.permutation(n)                      # the shuffle
    Cs = C[np.ix_(perm, perm)]
    I = gf.pairwise_mutual_information(Cs)
    del Cs
    inv = np.empty(n, int); inv[perm] = np.arange(n)
    true_shuffled = inv[edges_true] if edges_true is not None else None

    res = {"case": name, "n_sites": n, "notes": notes,
           "I_max": float(I.max()), "I_median_pair": float(np.median(I[np.triu_indices(n, 1)]))}

    iu = np.triu_indices(n, 1)
    top = np.sort(np.partition(I[iu], -12 * n)[-12 * n:])[::-1]
    res["top_MI_sorted_subsampled"] = [float(x) for x in top[:: max(1, len(top) // 400)]]
    res["top_MI_rank_step"] = max(1, len(top) // 400)
    del iu
    graphs = {}
    A, deg, drop = gap_rule_graph(I)
    graphs["gap_rule"] = A
    res["gap_rule_mean_degree"] = deg
    res["gap_rule_drop_factor"] = drop
    for k in (4, 8):
        graphs[f"knn{k}"] = ge.knn_graph(I, k)

    res["graphs"] = {}
    for gname, A in graphs.items():
        r, N, giant = ge.ball_growth(A, rng=np.random.default_rng(1))
        d_ball, _ = ge.ball_dimension(r, N, n * giant)
        t, P, ng = ge.spectral_dimension(A, rng=np.random.default_rng(2))
        d_spec, _ = ge.spectral_dimension_estimate(t, P, ng)
        entry = {"giant_component_fraction": giant, "diameter": int(r[-1]),
                 "growth_law": ge.growth_law(r, N, n * giant),
                 "ball_dimension": d_ball, "spectral_dimension": d_spec,
                 "ball_growth_N_of_r": [float(x) for x in N[:40]],
                 "return_prob": [float(x) for x in P[:200]]}
        if true_shuffled is not None:
            p, rc, _ = score_against_truth(A, true_shuffled, n)
            entry["edge_precision"] = p
            entry["edge_recall"] = rc
        res["graphs"][gname] = entry

    # calibration: the same estimators applied to the TRUE graph (not blind)
    if edges_true is not None:
        T = sparse.coo_matrix((np.ones(len(edges_true)), (edges_true[:, 0], edges_true[:, 1])),
                              shape=(n, n))
        T = ((T + T.T) > 0).astype(float).tocsr()
        r, N, giant = ge.ball_growth(T, rng=np.random.default_rng(1))
        d_ball, _ = ge.ball_dimension(r, N, n)
        t, P, ng = ge.spectral_dimension(T, rng=np.random.default_rng(2))
        d_spec, _ = ge.spectral_dimension_estimate(t, P, ng)
        res["truth_calibration"] = {"ball_dimension": d_ball, "spectral_dimension": d_spec,
                                    "diameter": int(r[-1])}
    res["seconds"] = round(time.time() - t0, 1)
    g = res["graphs"]["gap_rule"]
    print(f"{name:34s} N={n:5d} deg={res['gap_rule_mean_degree']:5.2f} "
          f"drop={res['gap_rule_drop_factor']:9.2e} "
          f"d_ball={g['ball_dimension']:5.2f} d_spec={g['spectral_dimension']:5.2f} "
          f"prec={g.get('edge_precision', float('nan')):.3f} rec={g.get('edge_recall', float('nan')):.3f} "
          f"diam={g['diameter']:4d} giant={g['giant_component_fraction']:.2f} "
          f"growth={g['growth_law']['verdict'].split(' ')[0]} [{res['seconds']}s]",
          flush=True)
    return res


def lattice_case(shape, mass, rng, state="ground"):
    edges, coords, sub = gf.lattice_edges(shape, periodic=True)
    n = len(sub)
    H = gf.hopping_hamiltonian(n, edges, onsite=mass * sub)
    if state == "ground":
        C, w, gap = gf.ground_state_correlations(H)
    elif state == "random_eigenstate":
        C = gf.random_eigenstate_correlations(H, rng)
        gap = float("nan")
    return C, edges, gap


def main():
    rng = np.random.default_rng(SEED)
    results = []

    # ---- A. ground states of LOCAL Hamiltonians in 1, 2, 3 dimensions --------
    for shape in [(4096,), (64, 64), (16, 16, 16)]:
        for mass in (1.0, 0.3):
            C, edges, gap = lattice_case(shape, mass, rng)
            d = len(shape)
            r = analyse(f"{d}D lattice ground state m={mass}", C, edges, rng,
                        notes=f"shape={shape}, staggered mass={mass}, gap={gap:.3f}")
            r["true_dimension"] = d
            results.append(r)

    # ---- B. finite-size trend in 3D ----------------------------------------
    for L in (8, 12):
        C, edges, gap = lattice_case((L, L, L), 1.0, rng)
        r = analyse(f"3D lattice ground state m=1.0 L={L}", C, edges, rng,
                    notes=f"finite-size check, gap={gap:.3f}")
        r["true_dimension"] = 3
        results.append(r)

    # ---- C. control: local Hamiltonian on a graph with NO geometry -----------
    edges, sub = gf.random_bipartite_regular_edges(2048, 6, rng)
    H = gf.hopping_hamiltonian(4096, edges, onsite=1.0 * sub)
    C, w, gap = gf.ground_state_correlations(H)
    r = analyse("random 6-regular graph ground state", C, edges, rng,
                notes=f"tree-like graph: no finite dimension expected, gap={gap:.3f}")
    r["true_dimension"] = None
    results.append(r)

    # ---- D. control: same 3D Hamiltonian, random highly-excited eigenstate ---
    C, edges, _ = lattice_case((16, 16, 16), 1.0, rng, state="random_eigenstate")
    r = analyse("3D lattice RANDOM EIGENSTATE", C, edges, rng,
                notes="same Hamiltonian as case A, random half of levels filled")
    r["true_dimension"] = 3
    results.append(r)

    # ---- E. control: Haar-random Gaussian state (no Hamiltonian at all) ------
    C = gf.random_gaussian_state_correlations(4096, rng)
    r = analyse("random Gaussian state", C, None, rng,
                notes="Haar-random Slater determinant: a 'typical' state")
    r["true_dimension"] = None
    results.append(r)

    # ---- F. thermal state of the 3D Hamiltonian (hot) ------------------------
    edges, coords, sub = gf.lattice_edges((16, 16, 16))
    H = gf.hopping_hamiltonian(4096, edges, onsite=1.0 * sub)
    w, v = np.linalg.eigh(H)
    for T in (1.0, 10.0):
        f = 1.0 / (np.exp(w / T) + 1.0)
        C = (v * f) @ v.T
        r = analyse(f"3D lattice THERMAL state T={T}", C, edges, rng,
                    notes=f"mixed state at temperature {T} (hopping units)")
        r["true_dimension"] = 3
        results.append(r)

    (OUT / "results.json").write_text(json.dumps(
        {"seed": SEED, "results": results}, indent=1))
    print("wrote", OUT / "results.json")


if __name__ == "__main__":
    main()
