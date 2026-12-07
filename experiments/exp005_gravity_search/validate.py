"""Step 1 of EXP-005: does the Newtonian score pass and fail the right
known cases?  Must be run (and pass) before any search result is believed.

Run:  python experiments/exp005_gravity_search/validate.py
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


def measure(model, filling, V, L, imposed=False):
    st = b.solve(model, L, filling)
    rows, _ = b.transverse_response(st, V, S.M_LIST, "x")
    if imposed:                         # matter sitting in an imposed Poisson field
        for r in rows:
            r["A"] *= S.poisson_kernel(r["q"]); r["B"] *= S.poisson_kernel(r["q"])
    res = S.evaluate(rows)
    res.update(gap=st["gap"], filling=st["filling"])
    return res


def synthetic(Afun):
    out = {}
    for L in (32, 48):
        rows = [{"q": 2 * np.pi * m / L, "A": Afun(2 * np.pi * m / L), "B": 0.0, "imag_resid": 0.0}
                for m in S.M_LIST]
        out[L] = S.evaluate(rows)
    return out


def main():
    I1 = np.eye(1, dtype=complex)
    cases = [
        ("C1 insulator, point disturbance (V = 1)", Mo.insulator(), 0.5, np.eye(2, dtype=complex), False, False),
        ("C1 insulator, point disturbance (V = sigma_z)", Mo.insulator(), 0.5, Mo.SZ, False, False),
        ("C1g generic insulator, point disturbance (V = sigma_z)", Mo.generic_insulator(), 0.5, Mo.SZ, False, False),
        ("C1g generic insulator, point disturbance (V = 1)", Mo.generic_insulator(), 0.5, np.eye(2, dtype=complex), False, False),
        ("C2 metal, point disturbance", Mo.metal(), 0.25, I1, False, False),
        ("C3 metal in an IMPOSED Poisson field", Mo.metal(), 0.25, I1, True, True),
        ("C4 insulator in an imposed Poisson field (V = sigma_z)", Mo.insulator(), 0.5, Mo.SZ, True, False),
        # Label corrected after the first validation run (see PREREGISTRATION.md, section 2):
        # originally expected False.  sigma_z is NOT conserved in this insulator, so a uniform
        # field coupling to it changes the state; the insulator then follows the potential
        # itself, as a metal does.  "Insulators only feel the slope" holds only for a
        # CONSERVED coupling (the V = 1 case just below, and EXP-004).
        ("C4g generic insulator in an imposed Poisson field (V = sigma_z)", Mo.generic_insulator(), 0.5, Mo.SZ, True, True),
        ("C4g generic insulator in an imposed Poisson field (V = 1)", Mo.generic_insulator(), 0.5, np.eye(2, dtype=complex), True, False),
        ("C5 half-filled metal in an imposed Poisson field", Mo.metal(), 0.5, I1, True, False),
    ]
    out = {"cases": [], "synthetic": {}}
    ok_all = True
    for name, model, fill, V, imposed, expect in cases:
        r32 = measure(model, fill, V, 32, imposed)
        r48 = measure(model, fill, V, 48, imposed)
        verdict = S.newtonian(r32, r48)
        good = verdict == expect
        ok_all &= good
        out["cases"].append({"name": name, "expected_newtonian": expect, "scored_newtonian": verdict,
                             "correct": good, "L32": r32, "L48": r48})
        print(f"{'OK ' if good else 'BAD'} {name:58s} alpha32={r32['alpha']:6.2f} alpha48={r48['alpha']:6.2f} "
              f"|A|max={r32['max_abs_A']:.1e} gap={r32['gap']:.2f} -> newtonian={verdict} (expected {expect})")
    syn = [("S1 pure Poisson 1/q^2", lambda q: S.poisson_kernel(q), True),
           ("S2 screened (Yukawa), screening length 1", lambda q: 1 / (2 - 2 * np.cos(q) + 1.0), False),
           ("S3 1/r^3 tail (A ~ -ln q)", lambda q: 1.0 - np.log(q), False),
           ("S4 1/r^2 tail (A ~ 1/q)", lambda q: 1.0 / q, False)]
    for name, f, expect in syn:
        r = synthetic(f)
        verdict = S.newtonian(r[32], r[48])
        good = verdict == expect
        ok_all &= good
        out["synthetic"][name] = {"expected_newtonian": expect, "scored_newtonian": verdict,
                                  "alpha32": r[32]["alpha"], "alpha48": r[48]["alpha"]}
        print(f"{'OK ' if good else 'BAD'} {name:58s} alpha32={r[32]['alpha']:6.2f} alpha48={r[48]['alpha']:6.2f} "
              f"-> newtonian={verdict} (expected {expect})")
    out["all_correct"] = bool(ok_all)
    (HERE / "results" / "validation.json").write_text(json.dumps(out, indent=1, default=float))
    print("ALL CONTROLS CORRECT" if ok_all else "SCORE FAILED VALIDATION")


if __name__ == "__main__":
    main()
