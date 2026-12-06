"""Figures for EXP-001 (reads results/results.json; also runs the small
'redraw the map' demonstration and stores its scores)."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import csgraph

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from common import gaussian_fermions as gf      # noqa: E402
from common.plotstyle import setup, SERIES, TEXT, TEXT2, REF   # noqa: E402
from run import gap_rule_graph                   # noqa: E402

plt = setup()
OUT = HERE / "results"
R = {r["case"]: r for r in json.loads((OUT / "results.json").read_text())["results"]}

# ---- Fig 1: is there a 'nearest neighbour' shell at all? ---------------------
fig, ax = plt.subplots(figsize=(7.2, 4.4))
for (case, label), col in zip([("3D lattice ground state m=1.0", "ground state of a local Hamiltonian"),
                               ("3D lattice RANDOM EIGENSTATE", "random excited eigenstate (same Hamiltonian)"),
                               ("random Gaussian state", "random state")], SERIES):
    y = np.array(R[case]["top_MI_sorted_subsampled"])
    x = (np.arange(len(y)) * R[case]["top_MI_rank_step"] + 1) / R[case]["n_sites"]
    ax.plot(x, y, color=col, label=label)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("pairs ranked by mutual information (rank / number of sites)")
ax.set_ylabel("mutual information (nats)")
ax.set_title("Only the low-energy state has a sharp 'who is my neighbour' signal")
ax.axvline(3, color=REF, lw=1, ls=":")
ax.text(2.6, 0.03, "3 pairs per site =\nthe 6 neighbours of\na cubic lattice", color=TEXT2, fontsize=9, va="center", ha="right")
ax.legend(loc="lower left", fontsize=9)
fig.tight_layout(); fig.savefig(OUT / "fig1_mi_rank.png"); plt.close(fig)

# ---- Fig 2: ball growth ----------------------------------------------------
fig, ax = plt.subplots(figsize=(7.2, 4.4))
cases = [("1D lattice ground state m=1.0", "1D chain"), ("2D lattice ground state m=1.0", "2D grid"),
         ("3D lattice ground state m=1.0", "3D grid"), ("random 6-regular graph ground state", "random network (no geometry)")]
for (case, label), col in zip(cases, SERIES):
    N = np.array(R[case]["graphs"]["gap_rule"]["ball_growth_N_of_r"])
    r = np.arange(len(N))
    keep = (r >= 1) & (N < 0.9 * R[case]["n_sites"])
    ax.plot(r[keep], N[keep], "o-", ms=4, color=col, label=label)
    off, ha = ((-8, 2), "right") if "random" in label else ((6, -3), "left")
    ax.annotate(label, (r[keep][-1], N[keep][-1]), textcoords="offset points", xytext=off, ha=ha, fontsize=9, color=TEXT)
rr = np.array([1, 30.0])
for d, x0 in ((1, 3), (2, 5), (3, 7)):
    ax.plot(rr, x0 * rr ** d / 3, color=REF, lw=1, ls="--", zorder=0)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(0.9, 120); ax.set_ylim(1, 6000)
ax.set_xlabel("steps r outward through the entanglement network")
ax.set_ylabel("sites reached, N(r)")
ax.set_title("Counting what you can reach reveals the dimension (slope = d)")
ax.text(0.98, 0.04, "dashed: pure r, r², r³ growth", transform=ax.transAxes, color=TEXT2, fontsize=9, va="bottom", ha="right")
fig.tight_layout(); fig.savefig(OUT / "fig2_ball_growth.png"); plt.close(fig)

# ---- Fig 3: redraw the map of a 2D sheet from shuffled entanglement ----------
rng = np.random.default_rng(7)
L = 32
edges, coords, sub = gf.lattice_edges((L, L), periodic=False)
n = L * L
C, w, gap = gf.ground_state_correlations(gf.hopping_hamiltonian(n, edges, onsite=1.0 * sub))
perm = rng.permutation(n)
I = gf.pairwise_mutual_information(C[np.ix_(perm, perm)])
A, deg, drop = gap_rule_graph(I)
D = csgraph.shortest_path(A, unweighted=True)
J = np.eye(n) - 1.0 / n
B = -0.5 * J @ (D ** 2) @ J
ev, evec = np.linalg.eigh(B)
ev, evec = ev[::-1], evec[:, ::-1]
X = evec[:, :2] * np.sqrt(ev[:2])
truth = coords[perm].astype(float)                 # used only to colour / score
Xc, Tc = X - X.mean(0), truth - truth.mean(0)
U, S, Vt = np.linalg.svd(Xc.T @ Tc)
Rot = U @ Vt
scale = S.sum() / (Xc ** 2).sum()
Xa = scale * Xc @ Rot
rms = float(np.sqrt(((Xa - Tc) ** 2).sum(1).mean()))
frac = (ev[:6] / ev[ev > 0].sum()).tolist()
inv = np.empty(n, int); inv[perm] = np.arange(n)
es = inv[edges]
Asym = ((A + A.T) > 0)
rec = float(np.mean([Asym[i, j] for i, j in es]))
prec = float(len(es) * rec / (Asym.sum() / 2))
(OUT / "map_demo.json").write_text(json.dumps({
    "lattice": "32x32 open boundaries, staggered mass 1.0", "gap": float(gap),
    "gap_rule_mean_degree": deg, "edge_recall": rec, "edge_precision": prec,
    "mds_top6_eigenvalue_fractions": frac,
    "rms_position_error_in_lattice_spacings_after_procrustes": rms}, indent=1))
print("map demo:", json.loads((OUT / "map_demo.json").read_text()))

fig, ax = plt.subplots(figsize=(5.6, 5.6))
for i, j in es:
    ax.plot([Xa[i, 0], Xa[j, 0]], [Xa[i, 1], Xa[j, 1]], color="#d0d0d0", lw=0.5, zorder=1)
sc = ax.scatter(Xa[:, 0], Xa[:, 1], c=truth[:, 0], cmap="Blues", vmin=-8, vmax=L - 1, s=9, zorder=2)
ax.set_aspect("equal"); ax.grid(False); ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values():
    s.set_visible(False)
ax.set_title("A 32x32 sheet redrawn from shuffled entanglement data")
cb = fig.colorbar(sc, ax=ax, fraction=0.04, pad=0.02, boundaries=np.linspace(0, L - 1, 200), ticks=[0, 10, 20, 31])
cb.set_label("hidden true column of each site (used only for colouring)", color=TEXT2, fontsize=9)
cb.outline.set_visible(False)
fig.text(0.5, 0.02, f"positions computed from mutual information only; average error {rms:.2f} lattice spacings",
         ha="center", color=TEXT2, fontsize=9)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(OUT / "fig3_redrawn_map.png"); plt.close(fig)
