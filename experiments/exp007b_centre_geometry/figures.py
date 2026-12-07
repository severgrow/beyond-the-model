"""Figures for EXP-007b (reads results/part2.json and results/followup.json)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common.plotstyle import setup, SERIES, TEXT2, REF   # noqa: E402

plt = setup()
p2 = json.loads((HERE / "results" / "part2.json").read_text())
fu = json.loads((HERE / "results" / "followup.json").read_text())

# ---- Figure 1: the cliff. Knowledge (bits) held by a closed wall with a hole of n missing links.
fig, ax = plt.subplots(figsize=(7.6, 4.8))
s = [x for x in p2["surfaces"] if x["rho"] == 8.5][0]
rows = s["patches"]
h = np.array([r["hole"] for r in rows]); cc = np.array([r["chi_contig"] for r in rows]); cr = np.array([r["chi_random_mean"] for r in rows])
x = np.where(h == 0, 0.5, h)                                     # put "no hole" at 0.5 on the log axis
ax.plot(x[1:], cc[1:], "o-", color=SERIES[0], ms=5, label="Maxwell, one connected hole")
ax.plot(x[1:], cr[1:], "s-", color=SERIES[1], ms=4, label="Maxwell, the same number of links missing at random")
ax.plot([0.5], [1.0], "^", color=SERIES[0], ms=11)
ax.annotate("complete wall: exactly 1 bit", (0.5, 1.0), (0.75, 0.86), fontsize=9, color=TEXT2,
            arrowprops=dict(arrowstyle="-", color=REF, lw=0.8))
sc = s["scalar_shell"]
ns = sc["n_sites"]; hs = np.array([r["hole"] for r in sc["rows"]]); chs = np.array([r["chi"] for r in sc["rows"]])
ax.plot(np.where(hs == 0, 0.5, hs * s["n_links"] / ns), chs, "d-", color=SERIES[2], ms=4,
        label="massless scalar shell (same 1/r field, no constraint)")
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(5e-5, 1.6)
ax.set_xticks([0.5, 1, 10, 100, 1000]); ax.set_xticklabels(["none", "1", "10", "100", "1000"])
ax.set_xlabel(f"links missing from a closed wall of {s['n_links']} links (radius {s['rho']})")
ax.set_ylabel("what the wall knows about the charge (bits)")
ax.set_title("Remove one link of 1350 and the wall's perfect knowledge collapses")
ax.legend(fontsize=8, loc="lower left", bbox_to_anchor=(0.0, 0.25))
fig.tight_layout(); fig.savefig(HERE / "results" / "fig1_cliff.png"); plt.close(fig)

# ---- Figure 2: a single small cell far away (local view) versus the whole wall (global view).
fig, ax = plt.subplots(figsize=(7.4, 4.6))
cells = [r for r in p2["single_cell"] if r["direction"] == "axis"]
r = np.array([c["r"] for c in cells])
ax.plot(r, [c["D_scalar"] for c in cells], "o-", color=SERIES[2], ms=5, label="massless scalar: one 3x3x3 cell")
ax.plot(r, [c["D_EC"] for c in cells], "o-", color=SERIES[0], ms=5, label="Maxwell (with boundary flux): one 3x3x3 cell")
ax.plot(r, [c["D_proca"] for c in cells], "o-", color=SERIES[1], ms=5, label="massive vector (Proca): one cell")
ax.text(5.2, 2.2e-9, "Maxwell without the boundary flux: exactly 0 at every distance", fontsize=9, color=TEXT2)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(1e-9, 0.1)
ax.set_xticks([3, 4, 6, 8, 12]); ax.set_xticklabels(["3", "4", "6", "8", "12"])
ax.set_xlabel("distance of the cell from the charge (lattice spacings)")
ax.set_ylabel("distinguishability D of the two branches")
ax.set_title("Seen from one small piece, Maxwell is LESS readable than the scalar")
ax.legend(fontsize=8, loc="lower left", bbox_to_anchor=(0.0, 0.1))
fig.tight_layout(); fig.savefig(HERE / "results" / "fig2_single_cell.png"); plt.close(fig)

# ---- Figure 3: vacuum mutual information between cells, with and without the centre.
fig, ax = plt.subplots(figsize=(7.4, 4.6))
blk = [x for x in fu if x["L"] == 60 and x["b"] == 3][0]["rows"]
d = np.array([x["dist_sites"] for x in blk])
ax.plot(d, [x["I_EC"] for x in blk], "o-", color=SERIES[0], ms=5, label="Maxwell, with the boundary flux (electric centre)")
ax.plot(d, [x["I_NC"] for x in blk], "o-", color=SERIES[1], ms=5, label="Maxwell, without it")
ax.plot(d, [x["I_scalar_shift_NC"] for x in blk], "o-", color=SERIES[2], ms=5, label="massless scalar")
dd = np.array([7, 20.0]); ax.plot(dd, 3e-1 * dd ** -8.0 * 6 ** 8 * 2.98e-4 / 3e-1 * 1.0, color=REF, lw=1, ls=":")
ax.text(13.5, 1.0e-6, "slope 1/r^8", color=TEXT2, fontsize=9)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xticks([6, 9, 12, 18, 30]); ax.set_xticklabels(["6", "9", "12", "18", "30"])
ax.xaxis.set_minor_formatter(plt.NullFormatter())
ax.set_xlabel("distance between two 3x3x3 cells (lattice spacings; box L = 60)")
ax.set_ylabel("mutual information (nats)")
ax.set_title("In empty space the boundary flux changes the amount, not the law")
ax.legend(fontsize=8, loc="lower left")
fig.tight_layout(); fig.savefig(HERE / "results" / "fig3_vacuum.png"); plt.close(fig)
print("ok")
