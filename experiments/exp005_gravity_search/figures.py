"""Figures for EXP-005 (reads results/*.json written by the run_* scripts)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common.plotstyle import setup, SERIES, TEXT2, REF   # noqa: E402

plt = setup()
RES = HERE / "results"
BAND = dict(color=SERIES[2], alpha=0.12, lw=0)


def fig_exponent_vs_n():
    d = json.loads((RES / "f2b_clean_touchings.json").read_text())
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    ax.axhspan(1.7, 2.3, **BAND)
    ns = np.array([1, 3, 5, 7])
    ax.plot(ns, ns - 3, color=REF, lw=1.2, ls="--", label="scaling prediction: alpha = n - 3")
    series = (("Gamma4", "disturbance on the band-splitting term", "o", SERIES[1], -0.1),
              ("random", "random disturbance", "s", SERIES[0], 0.0),
              ("identity", "plain potential (couples to particle number)", "D", SERIES[3], 0.1))
    for src, lab, mk, col, dx in series:
        pts = [(r["n"], r["L64"]["alpha"]) for r in d["touchings"] if r["source"] == src and r["tilt"] == 0.5]
        x, y = zip(*pts)
        ax.plot(np.array(x) + dx, y, mk, ms=8, color=col, mec="white", mew=1.2, label=lab)
    ax.text(7.35, 2.0, "Newtonian\n(1/r)", color=SERIES[2], va="center", ha="right", fontsize=9)
    ax.set_xticks(ns); ax.set_xlim(0.5, 7.5)
    ax.set_xlabel("n: energy near the touching point grows as (distance in k)^n")
    ax.set_ylabel("measured exponent alpha  (L = 64)")
    ax.set_title("A 1/r entanglement response appears at n = 5")
    ax.legend(fontsize=8.5, loc="upper left")
    fig.tight_layout(); fig.savefig(RES / "fig1_exponent_vs_touching_order.png"); plt.close(fig)


def fig_random_materials():
    d = json.loads((RES / "f1_random.json").read_text())
    a = np.array([m["alpha24"] for m in d["materials"] if "alpha24" in m], float)
    a = a[np.isfinite(a)]
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    ax.axvspan(1.7, 2.3, **BAND)
    ax.hist(np.clip(a, -4, 4), bins=np.linspace(-4, 4, 81), color=SERIES[0])
    ax.set_yscale("log")
    ax.set_xlabel("exponent alpha at the screening size (L = 24); clipped to [-4, 4]")
    ax.set_ylabel("number of materials")
    ax.set_title(f"{len(a)} random materials: none passes the Newtonian test")
    ax.text(2.35, ax.get_ylim()[1] * 0.3, f"{d['summary']['rechecked']} re-checked at L = 32, 48\n0 passed",
            color=TEXT2, fontsize=9)
    fig.tight_layout(); fig.savefig(RES / "fig2_random_materials.png"); plt.close(fig)


def fig_fine_tuning():
    d = json.loads((RES / "f2b_clean_touchings.json").read_text())
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ax.axhspan(1.7, 2.3, **BAND)
    cols = [TEXT2] + SERIES
    for c, ft in zip(cols, d["fine_tuning"]):
        q = [x["q_mid"] for x in ft["local_alpha"]]; al = [x["alpha"] for x in ft["local_alpha"]]
        ax.plot(q, np.clip(al, -4, 6), "o-", ms=4, color=c,
                label="exactly n = 5" if ft["lower"] == 0 else f"plus a linear term of size {ft['lower']:g}")
    ax.set_xscale("log")
    ax.set_xlabel("wavenumber q of the disturbance (long wavelength on the left)")
    ax.set_ylabel("local exponent alpha (clipped)")
    ax.set_title("The 1/r response needs fine tuning")
    ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(RES / "fig3_fine_tuning.png"); plt.close(fig)


def fig_optimiser():
    p = RES / "f3_evolve.json"
    if not p.exists():
        return
    d = json.loads(p.read_text())
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.axhspan(1.7, 2.3, **BAND)
    for i, run in enumerate(d["runs"]):
        g = [h["gen"] for h in run["history"]]
        a = [h.get("alpha32", np.nan) for h in run["history"]]
        ax.plot(g, a, color=SERIES[i % 4], label=f"run {run['seed']}: final alpha at L=32/48/64 = " + "/".join(f"{run['alpha'][k]:.2f}" for k in ("32", "48", "64")))
    ax.set_xlabel("generation"); ax.set_ylabel("alpha of the best material (L = 32)")
    ax.set_title("A blind optimiser never settled on a 1/r material")
    ax.legend(fontsize=8, loc="upper left")
    ax.text(0.99, 0.02, "all four winners are metals with no band touching", transform=ax.transAxes, ha="right", color=TEXT2, fontsize=9)
    fig.tight_layout(); fig.savefig(RES / "fig4_optimiser.png"); plt.close(fig)


if __name__ == "__main__":
    for f in (fig_exponent_vs_n, fig_random_materials, fig_fine_tuning, fig_optimiser):
        try:
            f(); print("ok", f.__name__)
        except FileNotFoundError as e:
            print("skipped", f.__name__, e)
