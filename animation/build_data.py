"""Export the real experiment data that drives the film (animation/data.js).

Every array in data.js comes either from a results file written by an experiment, or from re-running
that experiment's own code at the size shown on screen. Nothing is drawn by hand.

Run:  python animation/build_data.py        (about 2 minutes; needs numpy + scipy)
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import csgraph

HERE = Path(__file__).resolve().parent
EXP = HERE.parent / "experiments"
sys.path.insert(0, str(EXP))
from common import gaussian_fermions as gf   # noqa: E402


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); sys.modules[name] = mod; spec.loader.exec_module(mod)
    return mod


def rnd(a, k=4):
    return np.round(np.asarray(a, float), k).tolist()


out = {}

# ---- Scene 1: space redrawn from shuffled entanglement (EXP-001 method, 64 x 64 = 4,096 pieces) --------
e1 = load(EXP / "exp001_space_from_entanglement" / "run.py", "e1")
rng = np.random.default_rng(7)
L = 64
edges, coords, sub = gf.lattice_edges((L, L), periodic=False)
n = L * L
C, w, gap = gf.ground_state_correlations(gf.hopping_hamiltonian(n, edges, onsite=1.0 * sub))
perm = rng.permutation(n)                                   # the shuffle: piece k is true site perm[k]
I = gf.pairwise_mutual_information(C[np.ix_(perm, perm)])
A, deg, drop = e1.gap_rule_graph(I)                         # blind neighbour rule
Asym = ((A + A.T) > 0)
D = csgraph.shortest_path(Asym.astype(float), unweighted=True)
assert np.isfinite(D).all()
J = np.eye(n) - 1.0 / n
B = -0.5 * J @ (D ** 2) @ J
ev, evec = np.linalg.eigh(B)
ev, evec = ev[::-1], evec[:, ::-1]
X = evec[:, :2] * np.sqrt(ev[:2])                           # the redrawn map (classical MDS)
truth = coords[perm].astype(float)                          # used only to orient, colour and score
Xc, Tc = X - X.mean(0), truth - truth.mean(0)
U, S, Vt = np.linalg.svd(Xc.T @ Tc)
Xa = (S.sum() / (Xc ** 2).sum()) * Xc @ (U @ Vt)
rms = float(np.sqrt(((Xa - Tc) ** 2).sum(1).mean()))
inv = np.empty(n, int); inv[perm] = np.arange(n)
es = inv[edges]
rec = float(np.mean([Asym[i, j] for i, j in es]))
prec = float(len(es) * rec / (Asym.sum() / 2))
bi, bj = Asym.nonzero(); keep = bi < bj
out["s1"] = {"L": L, "n": n, "gap": float(gap), "edge_recall": rec, "edge_precision": prec, "mean_degree": deg,
             "rms_error_lattice_spacings": rms,
             "truth": truth.astype(int).ravel().tolist(),            # [x0, y0, x1, y1, ...] true site of piece k
             "map": rnd(Xa.ravel(), 3),                              # redrawn position, lattice units, centred
             "edges": np.stack([bi[keep], bj[keep]], 1).astype(int).ravel().tolist()}
print("s1:", {k: v for k, v in out["s1"].items() if k not in ("truth", "map", "edges")}, "edges", int(keep.sum()), flush=True)

# ---- Scene 2: the dent around a disturbance (EXP-002 results file) ---------------------------------------
R2 = json.loads((EXP / "exp002_does_entanglement_space_gravitate" / "results" / "results.json").read_text())["results"][0]
out["s2"] = {"case": {k: R2[k] for k in ("L", "mass", "V")},
             "r": rnd([p["r"] for p in R2["profile"]], 4), "resp": [float(p["mean_abs"]) for p in R2["profile"]],
             "falloff_r2_to_rmax": R2["falloff_factor_r2_to_rmax"], "one_over_r_would_give": R2["one_over_r_would_give"],
             "power_law_exponent": R2["power_law_exponent"]}

# ---- Scene 3: the search (EXP-005 results files) ---------------------------------------------------------
F1 = json.loads((EXP / "exp005_gravity_search" / "results" / "f1_random.json").read_text())
F2 = json.loads((EXP / "exp005_gravity_search" / "results" / "f2b_clean_touchings.json").read_text())
touch = {t["n"]: t["L64"]["alpha"] for t in F2["touchings"] if t["tilt"] == 0.0 and t["source"] == "Gamma4"}
out["s3"] = {"N": F1["summary"]["N"], "rechecked": F1["summary"]["rechecked"], "passed": len(F1["summary"]["passed"]),
             "alpha": rnd([m["alpha24"] for m in F1["materials"]], 3),
             "recheck": [int(m["recheck"]) for m in F1["materials"]],
             "touching_alpha_L64": {str(k): float(v) for k, v in touch.items()},
             "convergence_alpha": {k: float(v["alpha"]) for k, v in F2["convergence"].items()}}
out["s4"] = {"fine_tuning": [{"lower": f["lower"], "crossover_k": f["crossover_k"],
                              "q_mid": rnd([x["q_mid"] for x in f["local_alpha"]], 4),
                              "alpha": rnd([x["alpha"] for x in f["local_alpha"]], 3)} for f in F2["fine_tuning"]]}

# ---- Scene 5: the closed wall (EXP-007b geometry + results file) -----------------------------------------
e7 = load(EXP / "exp007_constraint_information" / "run.py", "e7")
P2 = json.loads((EXP / "exp007b_centre_geometry" / "results" / "part2.json").read_text())
surf = [s for s in P2["surfaces"] if s["rho"] == 8.5][0]
Lb = P2["L"]
gs = e7.gauss_surface(Lb, 8.5)
lk = np.array([l for l, _ in gs]); sg = np.array([s for _, s in gs])
Xs = e7.signed(Lb)
mids = np.array([[Xs[c][tuple(l[1:])] + (0.5 if c == l[0] else 0.0) for c in range(3)] for l in lk], float)
theta = np.arccos(np.clip(mids[:, 2] / np.linalg.norm(mids, axis=1), -1, 1))
order = np.argsort(theta)                                   # same rule as the experiment: cap around the +z pole
assert len(lk) == surf["n_links"] == 1350
out["s5"] = {"n_links": int(len(lk)), "rho": 8.5,
             "mid": rnd(mids[order].ravel(), 1),            # tile centres, in the order they leave the wall
             "axis": lk[order, 0].astype(int).tolist(), "sign": sg[order].astype(int).tolist(),
             "hole": [r["hole"] for r in surf["patches"]],
             "bits_contig": [float(r["chi_contig"]) for r in surf["patches"]],
             "bits_random": [float(r["chi_random_mean"]) for r in surf["patches"]],
             "flux_signal": surf["flux_signal"]}

# ---- Scene 7: the scorecard (README / findings page) -----------------------------------------------------
out["s7"] = {"held": 11, "partly": 6, "failed": 3}

(HERE / "data.js").write_text("window.FILM_DATA = " + json.dumps(out, separators=(",", ":")) + ";\n")
print("wrote data.js", (HERE / "data.js").stat().st_size, "bytes")
print("s2", out["s2"]["falloff_r2_to_rmax"], "s3", out["s3"]["touching_alpha_L64"], out["s3"]["convergence_alpha"])
print("s5", out["s5"]["hole"][:4], out["s5"]["bits_contig"][:4])
