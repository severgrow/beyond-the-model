"""EXP-005 F4 follow-up: are the weak-field 'passes' real, or the box being too small?

For every F1 member that passed with a mediated field (g = +-0.1), measure the medium's
long-wavelength charge susceptibility chi0 = -R_QQ(q_min) and the implied screening
(g > 0) or collapse (g < 0) wavenumber q_s = sqrt(|g| chi0): screening sets in, or the
medium becomes unstable, for wavelengths longer than 2 pi / q_s. Then re-measure at
L = 64 and 96 to see what happens once the box is big enough.

Run:  python experiments/exp005_gravity_search/run_f4_followup.py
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
import score as S                      # noqa: E402
import models as Mo                    # noqa: E402
from run_f4_backreaction import pieces, combine   # noqa: E402

G = (1.0, 0.1, -0.1, -1.0)


def follow(args):
    seed, g = args
    rng = np.random.default_rng([2026, seed])
    model, filling, meta = Mo.random_material(rng)
    Q = np.eye(model.n, dtype=complex)
    out = {"seed": seed, "g": g, "n_orb": meta["n"]}
    P = {}
    for L in (32, 48, 64, 96):
        # For a Poisson-mediated field the instability, if any, appears first at the LONGEST
        # wavelengths (U ~ 1/q^2), so q = 2 pi m / L with m = 1..4 is enough here.
        P[L] = pieces(model, filling, Q, Q, L, mstab=list(S.M_LIST))
        out[f"chi0_L{L}"] = float(-P[L]["RQQ_all"][0])
    chi0 = out["chi0_L96"]
    out["q_s"] = float(np.sqrt(abs(g) * max(chi0, 0)))
    out["box_needed"] = float(2 * np.pi / out["q_s"]) if out["q_s"] > 0 else float("inf")
    R = {L: combine(P[L], g, "mediated") for L in P}
    out["alpha"] = {L: R[L][0]["alpha"] for L in R}
    out["stable"] = {L: R[L][1] for L in R}
    out["newtonian_32_48"] = bool(R[32][1] and R[48][1] and S.newtonian(R[32][0], R[48][0]))
    out["newtonian_64_96"] = bool(R[64][1] and R[96][1] and S.newtonian(R[64][0], R[96][0]))
    return out


def main():
    d = json.loads((HERE / "results" / "f4_backreaction.json").read_text())
    todo = [(r["seed"], G[gi]) for r in d["f1_sample"]["members"] if "cases" in r
            for gi in range(4) if r["cases"][gi]["newtonian"]]
    print(f"{len(todo)} weak-field passes to follow up", flush=True)
    with Pool(4) as pool:
        res = pool.map(follow, todo, chunksize=1)
    for r in res:
        print(f"seed {r['seed']:4d} g={r['g']:+.1f} chi0={r['chi0_L96']:.3f} box needed~{r['box_needed']:6.1f} "
              f"alpha 32/48/64/96 = " + " ".join(f"{r['alpha'][L]:6.2f}" for L in (32, 48, 64, 96))
              + f" stable(4 longest wavelengths) 64/96={r['stable'][64]},{r['stable'][96]} pass(32,48)={r['newtonian_32_48']} pass(64,96)={r['newtonian_64_96']}",
              flush=True)
    summ = {"n": len(res), "pass_32_48": sum(r["newtonian_32_48"] for r in res),
            "pass_64_96": sum(r["newtonian_64_96"] for r in res),
            "box_needed_median": float(np.median([r["box_needed"] for r in res])),
            "unstable_at_96_attractive": sum((not r["stable"][96]) for r in res if r["g"] < 0),
            "n_attractive": sum(r["g"] < 0 for r in res)}
    print(json.dumps(summ, indent=1))
    (HERE / "results" / "f4_followup.json").write_text(json.dumps({"summary": summ, "cases": res}, indent=1, default=float))


if __name__ == "__main__":
    main()
