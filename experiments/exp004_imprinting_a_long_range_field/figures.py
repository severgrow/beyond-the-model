"""Figure for EXP-004 (reads results/results.json)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common.plotstyle import setup, SERIES, TEXT, TEXT2, REF   # noqa: E402

plt = setup()
R = {c["label"]: c for c in json.loads((HERE / "results" / "results.json").read_text())["results"]}
c = R["gapless, quarter filled"]
run = c["runs"][0]
r = np.array(run["profile_r"]); dd = np.array(run["profile_mean_signed"])
phi = np.array(c["phi_profile"])[:, 2]
keep = r >= 2.0
k = float(np.sum(dd[keep] * phi[keep]) / np.sum(phi[keep] ** 2))      # best-fit multiple
corr = float(np.corrcoef(dd[keep], phi[keep])[0, 1])
summary = {"case": c["label"], "best_fit_multiple_of_phi": k, "shell_correlation_r_ge_2": corr,
           "ratio_per_shell": (dd[keep] / phi[keep]).tolist(), "r": r[keep].tolist()}
for lab, cc in R.items():
    a, b = cc["runs"]
    summary[lab] = {"amplitude_ratio_q1_over_q0.2": a["rms_response_far"] / b["rms_response_far"],
                    "R2_vs_phi": a["R2_response_vs_phi"], "R2_vs_step": a["R2_response_vs_step"]}
(HERE / "results" / "summary.json").write_text(json.dumps(summary, indent=1))
print(json.dumps(summary, indent=1))

fig, ax = plt.subplots(figsize=(7.2, 4.4))
ax.axhline(0, color=REF, lw=1)
ax.plot(r[keep], k * phi[keep] * 1e3, color=SERIES[1], label=f"imposed long-range potential (x {k:.2f})")
ax.plot(r[keep], dd[keep] * 1e3, "o", ms=7, color=SERIES[0], mec="white", mew=1.5,
        label="measured change in entanglement distance")
ax.set_xlabel("distance r from the source (lattice spacings)")
ax.set_ylabel("change in entanglement distance (x 0.001)")
ax.set_title("Entanglement distances follow an imposed long-range field")
ax.legend(loc="upper right", fontsize=9)
ax.text(0.98, 0.60, "gapless matter away from half filling;\naverage over all links at each distance",
        transform=ax.transAxes, ha="right", color=TEXT2, fontsize=9)
fig.tight_layout(); fig.savefig(HERE / "results" / "fig1_follows_potential.png"); plt.close(fig)
