"""EXP-007 robustness: does the massless-scalar distinguishability depend on shell width?
(The scalar's AVERAGE flux equals the source; only fluctuations differ from Maxwell.)

Run:  python experiments/exp007_constraint_information/widthscan.py
"""
import json
from pathlib import Path

import run as E

out = {}
L, m = 48, 1e-3
C = E.scalar_cov(L, m); phi = E.potential(L, m, (0, 0, 0), (L // 2,) * 3)[0]
for w in (1.0, 2.0, 3.0, 4.0):
    rows = [{"R": R, **E.scalar_case(L, m, R, w, C, phi)} for R in (2, 3, 4, 6, 8, 10, 12)]
    out[str(w)] = {"rows": rows, "exponent": E.fit_power([r["R"] for r in rows], [r["D_finite_part"] for r in rows])}
    print(f"w={w}: exponent {out[str(w)]['exponent']:.2f}; D:", " ".join(f"{r['D_finite_part']:.2e}" for r in rows), flush=True)
(Path(__file__).resolve().parent / "results" / "widthscan.json").write_text(json.dumps(out, indent=1, default=float))
