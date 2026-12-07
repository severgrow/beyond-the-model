"""EXP-005 family F4: let the medium push back (linear back-reaction, RPA).

Two ways a long-range field could arise once the medium is allowed to respond to itself:

(a) MEDIATED field (Gauss law). An external mass cos(qx) sources a field phi with
    lattice Poisson kernel U(q) = g / (2 - 2cos q); the medium couples to phi through
    a charge Q, and its own induced charge also sources phi:
        phi = U / (1 - U * R_QQ),   A = R_link(Q) * phi.
    g > 0: like charges repel (Coulomb-like). g < 0: attraction (gravity-like).
    Stable only if 1 - U R_QQ > 0 at every q (R_QQ <= 0 for a stable medium).

(b) CONTACT interaction U = g (short range). An external local source V; the medium
    interacts with itself through Q:
        phi_ind = g R_QV / (1 - g R_QQ),   A = R_link(V) + R_link(Q) * phi_ind.
    This asks whether the F2 Newtonian touching survives weak short-range interactions.

Run:  python experiments/exp005_gravity_search/run_f4_backreaction.py
"""
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from common import bloch as b          # noqa: E402
import score as S                      # noqa: E402
import models as Mo                    # noqa: E402

I1 = np.ones((1, 1), dtype=complex); I2 = np.eye(2, dtype=complex)


def pieces(model, filling, V, Q, L, exact=False, mstab=None):
    st = b.solve(model, L, filling, window_frac=0.0 if exact else 0.03)
    if mstab is None:
        mstab = list(range(1, L // 2 + 1))                          # every q along x, for stability
    rV, geos = b.transverse_response(st, V, S.M_LIST)
    rQ, _ = b.transverse_response(st, Q, S.M_LIST, geos=geos)
    RQQ_all = b.density_response(st, Q, Q, mstab)
    RQV = b.density_response(st, V, Q, S.M_LIST)
    return {"q": np.array([r["q"] for r in rV]), "AV": np.array([r["A"] for r in rV]), "BV": np.array([r["B"] for r in rV]),
            "AQ": np.array([r["A"] for r in rQ]), "BQ": np.array([r["B"] for r in rQ]),
            "RQQ_all": RQQ_all, "q_all": 2 * np.pi * np.array(mstab) / L, "RQV": RQV, "gap": st["gap"]}


def combine(P, g, mode):
    q = P["q"]; RQQ = P["RQQ_all"][:len(q)]
    if mode == "mediated":
        U_all = g * S.poisson_kernel(P["q_all"]); U = U_all[:len(q)]
        denom_all = 1 - U_all * P["RQQ_all"]
        phi = U / (1 - U * RQQ)
        A, B = P["AQ"] * phi, P["BQ"] * phi
    else:
        denom_all = 1 - g * P["RQQ_all"]
        phi = g * P["RQV"] / (1 - g * RQQ)
        A, B = P["AV"] + P["AQ"] * phi, P["BV"] + P["BQ"] * phi
    rows = [{"m": m, "q": float(q[i]), "A": float(A[i]), "B": float(B[i]), "imag_resid": 0.0}
            for i, m in enumerate(S.M_LIST)]
    return S.evaluate(rows), bool(np.all(denom_all > 0)), float(denom_all.min())


def study(name, model, filling, V, Q, gs, mode, sizes=(32, 48), exact=False):
    P = {L: pieces(model, filling, V, Q, L, exact) for L in sizes}
    out = {"name": name, "mode": mode, "chi_sign_ok": bool(all(np.all(P[L]["RQQ_all"] <= 1e-12) for L in sizes)), "cases": []}
    for g in gs:
        R = {L: combine(P[L], g, mode) for L in sizes}
        stable = all(R[L][1] for L in sizes)
        newt = stable and S.newtonian(R[sizes[0]][0], R[sizes[1]][0])
        out["cases"].append({"g": g, "stable": stable, "min_denominator": {L: R[L][2] for L in sizes},
                             "alpha": {L: R[L][0]["alpha"] for L in sizes}, "newtonian": bool(newt)})
    return out


def f1_member(seed):
    rng = np.random.default_rng([2026, seed])               # SAME materials as F1
    model, filling, meta = Mo.random_material(rng)
    Q = np.eye(model.n, dtype=complex)
    try:
        r = study(f"F1 seed {seed}", model, filling, Q, Q, (1.0, 0.1, -0.1, -1.0), "mediated")
    except Exception as e:
        return {"seed": seed, "error": repr(e)}
    r["seed"] = seed
    return r


def main():
    VR4 = Mo.rand_herm(4, np.random.default_rng(7))
    G = (1.0, 0.1, -0.1, -1.0)
    named = [
        ("metal, Q = density", Mo.metal(), 0.25, I1, I1, G, "mediated", False),
        ("generic insulator, Q = 1 (conserved)", Mo.generic_insulator(), 0.5, I2, I2, G, "mediated", True),
        ("generic insulator, Q = sigma_z (not conserved)", Mo.generic_insulator(), 0.5, Mo.SZ, Mo.SZ, G, "mediated", True),
        ("n=5 touching (4-band), Q = 1", Mo.touching4(5, tilt=0.5), 0.5, Mo.I4, Mo.I4, G, "mediated", True),
        ("n=5 touching (4-band), Q = Gamma4", Mo.touching4(5, tilt=0.5), 0.5, Mo.G4, Mo.G4, G, "mediated", True),
        ("n=5 touching, contact U, Q = 1, external V random", Mo.touching4(5, tilt=0.5), 0.5, VR4, Mo.I4,
         (1.0, 0.1, 0.01, 0.0, -0.01, -0.1, -1.0), "contact", True),
        ("n=5 touching, contact U, Q = Gamma4, external V random", Mo.touching4(5, tilt=0.5), 0.5, VR4, Mo.G4,
         (1.0, 0.1, 0.01, 0.0, -0.01, -0.1, -1.0), "contact", True),
    ]
    out = {"named": [], "f1_sample": None}
    for name, model, fill, V, Q, gs, mode, exact in named:
        r = study(name, model, fill, V, Q, gs, mode, exact=exact)
        out["named"].append(r)
        print(f"{name}  [chi sign ok: {r['chi_sign_ok']}]", flush=True)
        for c in r["cases"]:
            print(f"   g={c['g']:+6.2f} stable={c['stable']!s:5} alpha32={c['alpha'][32]:7.2f} alpha48={c['alpha'][48]:7.2f} "
                  f"min(1-U*chi)={min(c['min_denominator'].values()):+.2e} NEWTONIAN={c['newtonian']}", flush=True)
    N = 200
    with Pool(4) as pool:
        recs = pool.map(f1_member, range(N), chunksize=4)
    summ = {}
    for gi, g in enumerate(G):
        cs = [r["cases"][gi] for r in recs if "cases" in r]
        st = [c for c in cs if c["stable"]]
        a = np.array([c["alpha"][48] for c in st], float); a = a[np.isfinite(a)]
        summ[str(g)] = {"n": len(cs), "stable": len(st), "newtonian": sum(c["newtonian"] for c in cs),
                        "alpha48_median_stable": float(np.median(a)) if a.size else None,
                        "alpha48_q10_q90_stable": [float(np.quantile(a, 0.1)), float(np.quantile(a, 0.9))] if a.size else None}
    out["f1_sample"] = {"N": N, "errors": sum("error" in r for r in recs), "by_g": summ, "members": recs}
    print("F1 sample, mediated field, Q = density:", json.dumps(summ, indent=1))
    (HERE / "results" / "f4_backreaction.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
