"""EXP-005 family F3: blind optimisation of cubic 4-band materials towards alpha = 2.

The optimiser knows nothing about band touchings. It only sees the score. Afterwards
we look inside the winners (dispersion near the Fermi level) to test prediction P3.

(mu, lambda) evolution strategy with log-normal step-size self-adaptation.
Fitness is measured at L = 24 and 32 (cheap); winners are re-judged with the full
pre-registered rule at L = 32 and 48, and checked again at L = 64.

Run:  python experiments/exp005_gravity_search/run_f3_evolve.py [seeds] [generations]
"""
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from common import bloch as b          # noqa: E402
import score as S                      # noqa: E402
import models as Mo                    # noqa: E402

MU, LAM = 4, 16
NORM = np.sqrt(10.0)                   # overall energy scale is irrelevant to alpha; fix it


def normalise(th):
    return th * NORM / np.linalg.norm(th)


def measure(th, V, L):
    st = b.solve(Mo.cubic_material(th), L, 0.5, window_frac=0.0)
    return st, S.evaluate(b.transverse_response(st, V, S.M_LIST)[0])


def fitness(args):
    th, V = args
    try:
        (_, r24), (_, r32) = measure(th, V, 24), measure(th, V, 32)
    except Exception:
        return -10.0, {}
    a24, a32 = r24["alpha"], r32["alpha"]
    if not (np.isfinite(a24) and np.isfinite(a32)):
        return -10.0, {}
    f = -(abs(a24 - 2) + abs(a32 - 2)) / 2
    f -= 1.0 * (not (r24["same_sign"] and r32["same_sign"]))
    ratio = r32["M1"] / r24["M1"] if r24["M1"] else np.inf
    f -= 1.0 * (not (0.7 <= ratio <= 1.4))
    f -= 2.0 * (min(r24["max_abs_A"], r32["max_abs_A"]) < S.AMP_FLOOR)
    f -= 0.5 * max(0.0, abs(r32["B1_over_A1"]) - S.PHASE_TOL)
    return float(f), {"alpha24": a24, "alpha32": a32, "mass_ratio": float(ratio)}


def node_analysis(th):
    """Where is the smallest gap between bands 2 and 3, and how do they disperse there?"""
    model = Mo.cubic_material(th)
    L = 64
    K = b.kgrid(L, 0.0).reshape(-1, 3)
    E = np.linalg.eigvalsh(model.hk(K))
    ind_gap = float(E[:, 2].min() - E[:, 1].max())
    i0 = int(np.argmin(E[:, 2] - E[:, 1]))

    def dgap(k):
        e = np.linalg.eigvalsh(model.hk(np.asarray(k)[None]))[0]
        return e[2] - e[1]
    opt = minimize(dgap, K[i0], method="Nelder-Mead", options={"xatol": 1e-10, "fatol": 1e-14, "maxiter": 4000})
    k0 = opt.x
    dirs = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0], [1, 1, 1], [1, -1, 0], [2, 1, 0]], float)
    dirs /= np.linalg.norm(dirs, axis=1)[:, None]
    t = np.logspace(-2.5, -1, 12)
    slopes = []
    for u in dirs:
        g = np.array([dgap(k0 + ti * u) for ti in t])
        slopes.append(float(np.polyfit(np.log(t), np.log(np.abs(g) + 1e-300), 1)[0]))
    e0 = np.linalg.eigvalsh(model.hk(k0[None]))[0]
    return {"k0": k0.tolist(), "direct_gap_at_k0": float(opt.fun), "indirect_gap_grid64": ind_gap,
            "band_energies_at_k0": e0.tolist(), "splitting_exponent_by_direction": slopes,
            "splitting_exponent_median": float(np.median(slopes))}


def run_seed(seed, gens, pool):
    rng = np.random.default_rng([2026, 3, seed])
    V = Mo.rand_herm(4, rng)
    parents = [normalise(rng.standard_normal(Mo.N_PARAM)) for _ in range(MU)]
    sig = [0.3] * MU
    tau = 1 / np.sqrt(2 * Mo.N_PARAM)
    best = (-np.inf, None, None); hist = []
    for g in range(gens):
        kids, ksig = [], []
        for _ in range(LAM):
            i = rng.integers(MU)
            s = sig[i] * np.exp(tau * rng.standard_normal())
            kids.append(normalise(parents[i] + s * rng.standard_normal(Mo.N_PARAM))); ksig.append(s)
        res = pool.map(fitness, [(k, V) for k in kids])
        order = np.argsort([-r[0] for r in res])
        parents = [kids[i] for i in order[:MU]]; sig = [ksig[i] for i in order[:MU]]
        top = res[order[0]]
        if top[0] > best[0]:
            best = (top[0], kids[order[0]], top[1])
        hist.append({"gen": g, "best_f": top[0], "median_f": float(np.median([r[0] for r in res])), **top[1],
                     "sigma": float(np.mean(sig))})
        if g % 10 == 0 or g == gens - 1:
            print(f"seed {seed} gen {g:3d}: best f={top[0]:.3f} {top[1]} sigma={np.mean(sig):.3f}", flush=True)
    th = best[1]
    R = {L: measure(th, V, L)[1] for L in (32, 48, 64)}
    rec = {"seed": seed, "best_fitness": best[0], "best_info": best[2], "theta": th.tolist(), "V": [V.real.tolist(), V.imag.tolist()],
           "alpha": {L: R[L]["alpha"] for L in R}, "M1": {L: R[L]["M1"] for L in R},
           "newtonian_32_48": S.newtonian(R[32], R[48]), "newtonian_48_64": S.newtonian(R[48], R[64]),
           "nodes": node_analysis(th), "history": hist}
    print(f"seed {seed} WINNER: alpha={rec['alpha']} newtonian(32,48)={rec['newtonian_32_48']} "
          f"(48,64)={rec['newtonian_48_64']} node exp={rec['nodes']['splitting_exponent_median']:.2f} "
          f"gap at node={rec['nodes']['direct_gap_at_k0']:.1e} indirect={rec['nodes']['indirect_gap_grid64']:.1e}", flush=True)
    return rec


def main():
    seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    gens = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    out = {"mu": MU, "lambda": LAM, "generations": gens, "runs": []}
    with Pool(4) as pool:
        for s in range(seeds):
            out["runs"].append(run_seed(s, gens, pool))
            (HERE / "results" / "f3_evolve.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
