"""EXP-004  Can a long-range (1/r) field imprint itself on entanglement
distances?

EXP-002 showed that a point disturbance leaves only a short-range dent in
'entanglement space'.  Hypothesis H-002b says a gravity-like response needs a
long-range field tied to its source by a constraint.  Before building such a
constraint into the quantum state, we ask the cheapest version of the
question: if we simply IMPOSE on the matter an external potential phi that
obeys the lattice Poisson equation for a point source (so phi ~ 1/r), does
the entanglement distance of each link follow it?

Predictions recorded BEFORE this script was run
-----------------------------------------------
Committed in HYPOTHESES.md / NEXT_STEPS.md (commit c922765):
  P1  matter with an energy gap : response follows the SLOPE of phi  (~ r^-2)
  P2  gapless matter            : response follows phi itself        (~ r^-1)
Refinement written here after that commit but before the first run:
  P2' at exactly half filling, a symmetry between particles and holes may
      cancel the leading response to phi, so P2 may FAIL there.  A gapless
      case away from half filling (about quarter filling) is therefore
      included; P2 is expected to hold for it.

Run:  python experiments/exp004_imprinting_a_long_range_field/run.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import gaussian_fermions as gf      # noqa: E402

OUT = HERE / "results"
OUT.mkdir(exist_ok=True)


def poisson_potential(L):
    """Solution of the lattice Poisson equation on an L^3 torus for a unit
    point source at the origin (with the uniform part removed).  Close to the
    source it behaves like 1/(4 pi r)."""
    k = 2 * np.pi * np.fft.fftfreq(L)
    kx, ky, kz = np.meshgrid(k, k, k, indexing="ij")
    lap = 2 * (3 - np.cos(kx) - np.cos(ky) - np.cos(kz))
    lap[0, 0, 0] = 1.0
    phik = 1.0 / lap
    phik[0, 0, 0] = 0.0
    return np.real(np.fft.ifftn(phik)) * 1.0  # source strength 1


def bond_mi(C, edges):
    a = np.diag(C)[edges[:, 0]]
    b = np.diag(C)[edges[:, 1]]
    c = C[edges[:, 0], edges[:, 1]]
    mean = 0.5 * (a + b)
    rad = np.sqrt((0.5 * (a - b)) ** 2 + c ** 2)
    return gf._h(a) + gf._h(b) - gf._h(mean + rad) - gf._h(mean - rad)


def r2(x, y):
    """Fraction of the variance of y explained by a straight-line fit on x."""
    X = np.column_stack([np.ones(len(y))] + ([x] if x.ndim == 1 else list(x.T)))
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ beta
    return float(1 - res.var() / y.var())


def profile(r, y, L):
    bins = np.arange(0.0, L / 2 + 0.5, 1.0)
    which = np.digitize(r, bins) - 1
    rows = []
    for b in range(len(bins) - 1):
        sel = which == b
        if sel.any():
            rows.append((float(r[sel].mean()), float(np.abs(y[sel]).mean()), float(y[sel].mean())))
    return np.array(rows)


def slope(prof, L):
    sel = (prof[:, 0] >= 2.0) & (prof[:, 0] <= L / 2 - 1) & (prof[:, 1] > 0)
    return float(np.polyfit(np.log(prof[sel, 0]), np.log(prof[sel, 1]), 1)[0])


def run_case(L, mass, antiperiodic, filling, strengths, label):
    t0 = time.time()
    edges, coords, sub = gf.lattice_edges((L, L, L), periodic=True)
    n = L ** 3
    H = gf.hopping_hamiltonian(n, edges, onsite=mass * sub)
    if antiperiodic:
        wrap = np.abs(coords[edges[:, 0]] - coords[edges[:, 1]]).max(axis=1) > 1
        for i, j in edges[wrap]:
            H[i, j] *= -1
            H[j, i] *= -1
    phi = poisson_potential(L).ravel()

    w, v = np.linalg.eigh(H)
    target = int(round(filling * n))
    if filling != 0.5:      # choose a closed shell near the target filling
        lo, hi = target - 150, target + 150
        gaps = w[lo:hi] - w[lo - 1:hi - 1]
        target = lo + int(np.argmax(gaps))
    gap0 = float(w[target] - w[target - 1])
    C0 = v[:, :target] @ v[:, :target].T
    I0 = bond_mi(C0, edges)
    del C0, v

    # geometry of each link relative to the source
    i, j = edges[:, 0], edges[:, 1]
    ca, cb = coords[i].astype(float), coords[j].astype(float)
    diff = cb - ca
    diff -= L * np.round(diff / L)
    mid = ca + 0.5 * diff
    mid -= L * np.round(mid / L)
    r = np.linalg.norm(mid, axis=1)
    phi_mid = 0.5 * (phi[i] + phi[j])
    # potential step across the link, oriented from sublattice A (+1) to B (-1)
    step = np.where(sub[i] > 0, phi[j] - phi[i], phi[i] - phi[j])
    far = r >= 2.0

    out = {"label": label, "L": L, "mass": mass, "antiperiodic": antiperiodic,
           "n_particles": target, "filling": target / n, "gap": gap0, "runs": []}
    p_phi, p_step = profile(r, phi_mid - phi_mid[far].mean(), L), profile(r, step, L)
    out["slope_of_phi_profile"] = slope(p_phi, L)
    out["slope_of_step_profile"] = slope(p_step, L)
    for q in strengths:
        Hq = H.copy()
        Hq[np.diag_indices(n)] += q * phi
        wq, vq = np.linalg.eigh(Hq)
        C1 = vq[:, :target] @ vq[:, :target].T
        I1 = bond_mi(C1, edges)
        del C1, vq, Hq
        dd = -(np.log(I1) - np.log(I0))
        prof = profile(r, dd, L)
        run = {"q": q, "gap_with_field": float(wq[target] - wq[target - 1]),
               "slope_of_response_profile": slope(prof, L),
               "R2_response_vs_phi": r2(phi_mid[far], dd[far]),
               "R2_response_vs_step": r2(step[far], dd[far]),
               "R2_response_vs_phi_squared": r2(phi_mid[far] ** 2, dd[far]),
               "R2_response_vs_phi_and_step": r2(np.column_stack([phi_mid[far], step[far]]), dd[far]),
               "profile_r": prof[:, 0].tolist(), "profile_mean_abs": prof[:, 1].tolist(),
               "profile_mean_signed": prof[:, 2].tolist(),
               "rms_response_far": float(np.sqrt((dd[far] ** 2).mean()))}
        out["runs"].append(run)
        print(f"{label:28s} q={q:4.2f} gap={gap0:.4f} filling={target / n:.4f} "
              f"slope(response)={run['slope_of_response_profile']:6.2f} "
              f"[phi: {out['slope_of_phi_profile']:5.2f}, step: {out['slope_of_step_profile']:5.2f}] "
              f"R2 vs phi={run['R2_response_vs_phi']:.3f} vs step={run['R2_response_vs_step']:.3f} "
              f"vs phi^2={run['R2_response_vs_phi_squared']:.3f}  [{time.time() - t0:.0f}s]", flush=True)
    out["phi_profile"] = p_phi.tolist()
    out["step_profile"] = p_step.tolist()
    return out


def main():
    L = 20
    S = (1.0, 0.2)
    results = [
        run_case(L, 1.0, False, 0.5, S, "gapped (m=1.0), half filled"),
        run_case(L, 0.0, True, 0.5, S, "gapless, half filled"),
        run_case(L, 0.0, True, 0.25, S, "gapless, quarter filled"),
    ]
    (OUT / "results.json").write_text(json.dumps({"results": results}, indent=1))
    print("wrote", OUT / "results.json")


if __name__ == "__main__":
    main()
