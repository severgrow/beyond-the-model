"""EXP-005 family F1: random local materials (blind sample, no tuning).

Screen N random materials at L = 24; anything with |alpha - 2| < 0.6 at the screen
is re-measured at L = 32 and 48 with the full pre-registered acceptance rule.

Run:  python experiments/exp005_gravity_search/run_f1_random.py [N]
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

SCREEN_L, SCREEN_TOL = 24, 0.6


def one(seed):
    rng = np.random.default_rng([2026, seed])
    model, filling, meta = Mo.random_material(rng)
    V = Mo.rand_herm(model.n, rng)
    rec = {"seed": seed, **meta, "filling_target": filling}
    try:
        st = b.solve(model, SCREEN_L, filling)
        rows, _ = b.transverse_response(st, V, S.M_LIST)
        res = S.evaluate(rows)
        rec.update(gap=st["gap"], filling=st["filling"], alpha24=res["alpha"], M1_24=res["M1"],
                   max_abs_A=res["max_abs_A"], same_sign=res["same_sign"], recheck=False, newtonian=False)
        if np.isfinite(res["alpha"]) and abs(res["alpha"] - 2) < SCREEN_TOL:
            R = {}
            for L in (32, 48):
                st = b.solve(model, L, filling)
                R[L] = S.evaluate(b.transverse_response(st, V, S.M_LIST)[0])
            rec.update(recheck=True, alpha32=R[32]["alpha"], alpha48=R[48]["alpha"],
                       newtonian=S.newtonian(R[32], R[48]))
    except Exception as e:                                   # record, never hide
        rec["error"] = repr(e)
    return rec


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    with Pool(4) as pool:
        recs = []
        for i, r in enumerate(pool.imap_unordered(one, range(N), chunksize=8)):
            recs.append(r)
            if (i + 1) % 250 == 0:
                print(f"{i + 1}/{N} done; rechecked {sum(x.get('recheck', False) for x in recs)}, "
                      f"passed {sum(x.get('newtonian', False) for x in recs)}", flush=True)
    recs.sort(key=lambda r: r["seed"])
    a = np.array([r.get("alpha24", np.nan) for r in recs], float)
    fin = a[np.isfinite(a)]
    summ = {"N": N, "finite_alpha": int(fin.size), "errors": sum("error" in r for r in recs),
            "below_amp_floor_or_nan": int(N - fin.size),
            "alpha_quantiles": {str(p): float(np.quantile(fin, p)) for p in (0.01, 0.1, 0.25, 0.5, 0.75, 0.9, 0.99)},
            "frac_alpha_le_0.5": float(np.mean(fin <= 0.5)), "max_alpha": float(fin.max()),
            "rechecked": sum(r.get("recheck", False) for r in recs),
            "passed": [r["seed"] for r in recs if r.get("newtonian")]}
    print(json.dumps(summ, indent=1))
    (HERE / "results" / "f1_random.json").write_text(json.dumps({"summary": summ, "materials": recs}, indent=1, default=float))


if __name__ == "__main__":
    main()
