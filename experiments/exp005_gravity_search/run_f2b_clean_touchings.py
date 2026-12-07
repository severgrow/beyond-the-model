"""EXP-005 family F2, second version: odd-n touchings with a SINGLE node (4 bands).

Why: the 2-band touchings in run_f2_touchings.py have extra linear nodes (see the
KNOWN FLAW note in models.touching). Their tilt != 0 variants, and the isotropy
and fine-tuning checks built on them, are therefore invalid. This script redoes
those checks on models.touching4, whose only node is k = 0.

Run:  python experiments/exp005_gravity_search/run_f2b_clean_touchings.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from common import bloch as b          # noqa: E402
import score as S                      # noqa: E402
import models as Mo                    # noqa: E402

rng = np.random.default_rng(7)
VR4 = Mo.rand_herm(4, rng)
SOURCES = {"identity": Mo.I4, "Gamma4": Mo.G4, "Gamma1": Mo.G1, "random": VR4}


def measure(model, V, L, m_list=S.M_LIST, axis="x"):
    st = b.solve(model, L, 0.5, window_frac=0.0)          # Fermi level exactly at the node
    assert abs(st["filling"] - 0.5) < 1e-12
    rows, _ = b.transverse_response(st, V, m_list, axis)
    return st, rows, (S.evaluate(rows) if len(m_list) == 4 else None)


def summary(res, st):
    return {"alpha": res["alpha"], "same_sign": res["same_sign"], "M1": res["M1"], "max_abs_A": res["max_abs_A"],
            "B1_over_A1": res["B1_over_A1"], "newtonian_at_size": res["newtonian_at_this_size"],
            "gap": st["gap"], "A": res["A"]}


def main():
    out = {"touchings": [], "isotropy": {}, "fine_tuning": [], "convergence": {}}
    print("n tilt source     alpha(32) alpha(48) alpha(64)  M1(32)    M1(48)    M1(64)   Newtonian")
    for n in (1, 3, 5, 7):
        for tilt in (0.0, 0.5):
            model = Mo.touching4(n, tilt=tilt)
            for sname, V in SOURCES.items():
                rec = {"n": n, "tilt": tilt, "source": sname}; R = {}
                for L in (32, 48, 64):
                    st, rows, res = measure(model, V, L)
                    rec[f"L{L}"] = summary(res, st); R[L] = res
                rec["newtonian"] = S.newtonian(R[32], R[48])
                out["touchings"].append(rec)
                print(f"{n} {tilt:3.1f}  {sname:9s} " + " ".join(f"{rec[f'L{L}']['alpha']:9.2f}" for L in (32, 48, 64))
                      + "  " + " ".join(f"{rec[f'L{L}']['M1']:9.2e}" for L in (32, 48, 64)) + f"  {rec['newtonian']}", flush=True)
    # isotropy: n = 5, tilted (no particle-hole symmetry), random source, three axes
    for axis in ("x", "y", "z"):
        st, rows, res = measure(Mo.touching4(5, tilt=0.5), VR4, 48, axis=axis)
        out["isotropy"][axis] = {"alpha": res["alpha"], "M1": res["M1"]}
    print("isotropy n=5 tilt=0.5 random source, L=48:", {k: (round(v['alpha'], 3), f"{v['M1']:.3e}") for k, v in out["isotropy"].items()})
    # convergence in system size for the headline case
    for L in (32, 48, 64, 96):
        st, rows, res = measure(Mo.touching4(5, tilt=0.5), VR4, L)
        out["convergence"][L] = {"alpha": res["alpha"], "M1": res["M1"], "A": res["A"]}
        print(f"convergence n=5 tilt=0.5 L={L}: alpha={res['alpha']:.3f} M1={res['M1']:.4e}", flush=True)
    # P2b: spoil the fine tuning with a lower-order (linear) term; local exponent vs wavelength
    L = 64; m_all = list(range(1, 13))
    for lower in (0.0, 1e-4, 1e-3, 1e-2, 1e-1):
        st, rows, _ = measure(Mo.touching4(5, tilt=0.5, lower=lower), VR4, L, m_all)
        q = np.array([r["q"] for r in rows]); A = np.array([r["A"] for r in rows])
        Mq = A / S.poisson_kernel(q)
        loc = []
        for i in range(len(q) - 3):
            beta = np.polyfit(np.log(q[i:i + 4]), np.log(np.abs(Mq[i:i + 4])), 1)[0]
            loc.append({"q_mid": float(np.exp(np.log(q[i:i + 4]).mean())), "alpha": float(2 - beta),
                        "same_sign": bool(np.all(np.sign(A[i:i + 4]) == np.sign(A[i])))})
        out["fine_tuning"].append({"lower": lower, "L": L, "q": q.tolist(), "A": A.tolist(), "local_alpha": loc,
                                   "crossover_k": float(lower ** 0.25) if lower > 0 else 0.0})
        print(f"lower={lower:7.0e} (crossover k~{lower ** 0.25 if lower else 0:.2f}): local alpha long->short:",
              " ".join(f"{x['alpha']:.2f}" for x in loc), flush=True)
    (HERE / "results" / "f2b_clean_touchings.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
