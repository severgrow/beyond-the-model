"""Figure for EXP-002 (reads results/results.json)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common.plotstyle import setup, SERIES, TEXT, TEXT2, REF   # noqa: E402

plt = setup()
res = json.loads((HERE / "results" / "results.json").read_text())["results"]
pick = [r for r in res if r["L"] == 20 and r["V"] == 1.0]
labels = {1.0: "large energy gap (m = 1.0)", 0.3: "small energy gap (m = 0.3)", 0.0: "no gap (m = 0)"}

fig, ax = plt.subplots(figsize=(7.2, 4.6))
for r, col in zip(pick, SERIES):
    rr = np.array([p["r"] for p in r["profile"]])
    aa = np.array([p["mean_abs"] for p in r["profile"]])
    keep = rr >= 1.0
    ax.plot(rr[keep], aa[keep], "o-", ms=4, color=col, label=labels[r["mass"]])
    ax.annotate(labels[r["mass"]], (rr[keep][-1], aa[keep][-1]), textcoords="offset points",
                xytext=(6, -3), fontsize=9, color=TEXT)
ref = pick[-1]
r2 = [p for p in ref["profile"] if p["r"] >= 2.0][0]
x = np.array([2.0, 10.0])
ax.plot(x, r2["mean_abs"] * (2.0 / x) * (r2["r"] / 2.0), color=REF, ls="--", lw=1.5, zorder=0)
ax.annotate("what gravity would do (1/r)", (x[-1], r2["mean_abs"] * 2.0 / x[-1] * (r2["r"] / 2.0)),
            textcoords="offset points", xytext=(6, -3), fontsize=9, color=TEXT2)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(0.9, 30)
ax.set_xlabel("distance r from the disturbance (lattice spacings)")
ax.set_ylabel("average change in entanglement distance, |δd|")
ax.set_title("The dent in 'entanglement space' heals far faster than gravity's 1/r")
fig.tight_layout(); fig.savefig(HERE / "results" / "fig1_response.png"); plt.close(fig)
for r in pick:
    print(r["mass"], [round(p["mean_signed"] / max(p["mean_abs"], 1e-300), 2) for p in r["profile"]])
