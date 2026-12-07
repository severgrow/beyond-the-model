"""EXP-005 family F2: band touchings E ~ +-|k|^n at the Fermi level.

Run:  python experiments/exp005_gravity_search/run_f2_touchings.py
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

rng = np.random.default_rng(5)
VR = Mo.rand_herm(2, rng)
SOURCES = {"identity": np.eye(2, dtype=complex), "sigma_x": Mo.SX, "sigma_z": Mo.SZ, "random": VR}


def measure(model, V, L, m_list=S.M_LIST, axis="x"):
    # Exactly half filling: the Fermi level must sit AT the touching point.
    # (A first run let solve() search +-3% of filling for the largest gap, which
    #  moved the Fermi level into a band and turned every model into a metal.
    #  That run is kept as results/f2_touchings_INVALID_wrong_filling.json.)
    st = b.solve(model, L, 0.5, window_frac=0.0)
    assert abs(st["filling"] - 0.5) < 1e-12
    rows, _ = b.transverse_response(st, V, m_list, axis)
    res = S.evaluate(rows) if len(m_list) == 4 else None
    return st, rows, res


def main():
    out = {"sources": {k: v.tolist() if False else str(k) for k, v in SOURCES.items()}, "touchings": [], "fine_tuning": []}
    print("n tilt source      alpha(L=32) alpha(L=48) alpha(L=64)  Newtonian(32&48)")
    for n in range(1, 8):
        for tilt in (0.0, 0.5):
            model = Mo.touching(n, tilt=tilt)
            for sname, V in SOURCES.items():
                rec = {"n": n, "tilt": tilt, "source": sname}
                for L in (32, 48, 64):
                    st, rows, res = measure(model, V, L)
                    rec[f"L{L}"] = {"alpha": res["alpha"], "same_sign": res["same_sign"], "M1": res["M1"],
                                    "max_abs_A": res["max_abs_A"], "B1_over_A1": res["B1_over_A1"],
                                    "newtonian_at_size": res["newtonian_at_this_size"], "gap": st["gap"],
                                    "filling": st["filling"], "A": res["A"]}
                    rec[f"_res{L}"] = res
                rec["newtonian"] = S.newtonian(rec["_res32"], rec["_res48"])
                for L in (32, 48, 64):
                    del rec[f"_res{L}"]
                out["touchings"].append(rec)
                a = [rec[f"L{L}"]["alpha"] for L in (32, 48, 64)]
                print(f"{n} {tilt:3.1f}  {sname:9s}  " + "  ".join(f"{x:9.2f}" for x in a)
                      + f"   {rec['newtonian']}   |A|={rec['L48']['max_abs_A']:.1e} gap48={rec['L48']['gap']:.1e}", flush=True)
    # isotropy check for n = 5: q along y and z, and source random
    for axis in ("y", "z"):
        st, rows, res = measure(Mo.touching(5, tilt=0.5), VR, 48, axis=axis)
        out.setdefault("isotropy_n5", {})[axis] = {"alpha": res["alpha"], "M1": res["M1"]}
    st, rows, res = measure(Mo.touching(5, tilt=0.5), VR, 48, axis="x")
    out["isotropy_n5"]["x"] = {"alpha": res["alpha"], "M1": res["M1"]}
    print("isotropy n=5:", out["isotropy_n5"])
    # P2b: spoil the fine tuning with a lower-order term; scan the local exponent
    L = 64
    m_all = list(range(1, 13))
    for lower in (0.0, 1e-4, 1e-3, 1e-2):
        st, rows, _ = measure(Mo.touching(5, tilt=0.5, lower=lower), VR, L, m_all)
        q = np.array([r["q"] for r in rows]); A = np.array([r["A"] for r in rows])
        Mq = A / S.poisson_kernel(q)
        loc = []
        for i in range(len(q) - 3):
            beta = np.polyfit(np.log(q[i:i + 4]), np.log(np.abs(Mq[i:i + 4])), 1)[0]
            loc.append({"q_mid": float(np.exp(np.log(q[i:i + 4]).mean())), "alpha": float(2 - beta),
                        "same_sign": bool(np.all(np.sign(A[i:i + 4]) == np.sign(A[i])))})
        out["fine_tuning"].append({"lower": lower, "L": L, "q": q.tolist(), "A": A.tolist(), "local_alpha": loc})
        print(f"lower={lower:7.0e}: local alpha from long to short wavelength:",
              " ".join(f"{x['alpha']:.2f}" for x in loc))
    (HERE / "results" / "f2_touchings.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
