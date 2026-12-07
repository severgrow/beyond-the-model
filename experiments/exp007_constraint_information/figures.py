"""Figure for EXP-007 (reads results/results.json)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common.plotstyle import setup, SERIES, TEXT2, REF   # noqa: E402

plt = setup()
d = json.loads((HERE / "results" / "results.json").read_text())
L = "L48"
fig, ax = plt.subplots(figsize=(7.4, 4.8))
lab = {"S": "massless scalar (1/r field, no constraint)", "Sm": "massive scalar (Yukawa)",
       "P": "massive vector / Proca (Yukawa)", "G": "Maxwell: part of the information OUTSIDE the boundary flux"}
col = {"S": SERIES[0], "Sm": SERIES[3], "P": SERIES[1], "G": SERIES[2]}
for k in ("S", "Sm", "P", "G"):
    rows = d[L][k]["rows"]
    R = [r["R"] for r in rows]; D = [r["D_finite_part"] for r in rows]
    ax.plot(R, D, "o-" if k != "G" else "o--", color=col[k], ms=5, label=lab[k])
ytop = 1.0
Rg = [r["R"] for r in d[L]["G"]["rows"]]
ax.plot(Rg, [ytop] * len(Rg), "^", color=SERIES[2], ms=9, label="Maxwell (Gauss's law): perfect, D = infinity")
R = np.array([2, 12.0]); ax.plot(R, 0.17 * R ** -2.0, color=REF, lw=1, ls=":")
ax.text(9.0, 0.17 * 9.0 ** -2 * 0.45, "slope 1/R^2", color=TEXT2, fontsize=9)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xticks([2, 3, 4, 6, 8, 12]); ax.set_xticklabels(["2", "3", "4", "6", "8", "12"])
ax.set_xlabel("radius R of the distant shell (lattice spacings)")
ax.set_ylabel("distinguishability D of the two branches")
ax.set_title("Only a constraint keeps the source readable from far away")
ax.legend(fontsize=8, loc="lower left")
fig.tight_layout(); fig.savefig(HERE / "results" / "fig1_distinguishability.png")
print("ok")
