"""EXP-007b follow-up (exploratory, added after Part 1 had run; not pre-registered).

Part 1 at L = 30 gave long-distance cell mutual information with I_EC / I_NC close to 3, and decay exponents
distorted by the periodic box. Here: cells displaced along one axis only, in larger boxes (L = 48, 60), for
cell sizes b = 2, 3, 4, to see (i) the decay exponent away from the box scale and (ii) whether the ratio
I_EC / I_NC depends on the cell size.

Run:  python experiments/exp007b_centre_geometry/followup.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as r7b  # noqa: E402

e7 = r7b.e7


def main():
    out = []
    for L in (48, 60):
        CE = e7.vector_cov(L, 0.0); CA = r7b.vector_A_cov(L)
        Cphi = e7.scalar_cov(L, 1e-3); Cpi = r7b.scalar_pi_cov(L, 1e-3)
        for b in (2, 3, 4):
            lA = r7b.cell_links((0, 0, 0), b, L); sA = r7b.cell_sites((0, 0, 0), b, L)
            rows = []
            for k in range(2, (L // b) // 2 + 1):
                lB = r7b.cell_links((k, 0, 0), b, L); sB = r7b.cell_sites((k, 0, 0), b, L)
                mw = r7b.maxwell_MI(lA, lB, CE, CA, L)
                sh = r7b.scalar_shift_full(sA, sB, Cphi, Cpi, L)
                d = k * b
                rows.append({"k": k, "dist_sites": d, "I_EC": mw["I_EC"], "I_EC_classical": mw["I_EC_classical"],
                             "I_NC": mw["I_NC"], "ratio": mw["I_EC"] / mw["I_NC"], **sh})
                print(f"L={L} b={b} dist={d:3d} I_EC={mw['I_EC']:.3e} I_NC={mw['I_NC']:.3e} ratio={mw['I_EC'] / mw['I_NC']:.3f} "
                      f"classical share={mw['I_EC_classical'] / mw['I_EC']:.3f} I_shift_NC={sh['I_scalar_shift_NC']:.3e}", flush=True)
            # local exponents in the middle of the range (avoid touching and the box scale)
            ds = np.array([x["dist_sites"] for x in rows], float)
            sel = (ds >= 2 * b + 1) & (ds <= L / 3)
            fit = {}
            for key in ("I_EC", "I_NC", "I_scalar_shift_NC"):
                y = np.array([x[key] for x in rows], float)
                fit[key] = float(np.polyfit(np.log(ds[sel]), np.log(y[sel]), 1)[0]) if sel.sum() >= 3 else None
            print(f"  L={L} b={b} exponents (dist in [{2 * b + 1}, {L / 3:.0f}]):", fit, flush=True)
            out.append({"L": L, "b": b, "rows": rows, "exponents": fit})
    (HERE / "results" / "followup.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
