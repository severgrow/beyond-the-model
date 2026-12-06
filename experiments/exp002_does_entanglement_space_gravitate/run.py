"""EXP-002  Does 'entanglement space' respond to a disturbance the way
gravity would?

Idea
----
EXP-001 showed that the geometry of space can be read off from ground-state
entanglement.  In general relativity, geometry is not a fixed stage: a lump of
energy changes distances around it, and far from the lump the change falls off
slowly, like 1/r in three dimensions (it obeys Laplace's equation - this is
Newton's law in geometric clothing).

Here we poke the quantum state with a localised disturbance (an 'impurity':
an energy penalty V on one site) and measure how the entanglement-defined
distance of every nearest-neighbour bond changes, as a function of the bond's
distance r from the impurity.

    entanglement distance of a bond:  d = -ln I(bond)   (I = mutual information)
    response:                         delta_d(r) = d_with_impurity - d_without

Expectations (written in this file before the first run)
--------------------------------------------------------
  gravity-like    : delta_d ~ 1/r            (log-log slope -1, harmonic)
  gapped matter   : delta_d ~ exp(-r/ell)    (screened; no long-range field)
  gapless matter  : power law steeper than 1/r, oscillating in sign
The standard theoretical expectation is that plain free fermions are NOT
gravity-like.  The point of running it is to turn that expectation into a
measured number and to build the instrument for the harder cases.

Run:  python experiments/exp002_does_entanglement_space_gravitate/run.py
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


def bond_mi(C, edges):
    """Mutual information of each nearest-neighbour bond (exact 2-site formula)."""
    a = np.diag(C)[edges[:, 0]]
    b = np.diag(C)[edges[:, 1]]
    c = C[edges[:, 0], edges[:, 1]]
    mean = 0.5 * (a + b)
    rad = np.sqrt((0.5 * (a - b)) ** 2 + c ** 2)
    return gf._h(a) + gf._h(b) - gf._h(mean + rad) - gf._h(mean - rad)


def build(L, mass, antiperiodic):
    edges, coords, sub = gf.lattice_edges((L, L, L), periodic=True)
    n = L ** 3
    H = gf.hopping_hamiltonian(n, edges, onsite=mass * sub)
    if antiperiodic:   # flip the sign of hops that wrap around the box
        wrap = np.abs(coords[edges[:, 0]] - coords[edges[:, 1]]).max(axis=1) > 1
        for i, j in edges[wrap]:
            H[i, j] *= -1
            H[j, i] *= -1
    return H, edges, coords


def run_case(L, mass, V, antiperiodic=False):
    t0 = time.time()
    H, edges, coords = build(L, mass, antiperiodic)
    n = L ** 3
    C0, w0, gap0 = gf.ground_state_correlations(H)
    I0 = bond_mi(C0, edges)
    del C0
    site0 = 0
    H[site0, site0] += V
    C1, w1, gap1 = gf.ground_state_correlations(H)
    I1 = bond_mi(C1, edges)
    dens_shift = float(C1[site0, site0])
    del C1
    delta_d = -(np.log(I1) - np.log(I0))            # change of entanglement distance

    # distance of each bond's midpoint from the impurity (minimum image)
    ca, cb = coords[edges[:, 0]].astype(float), coords[edges[:, 1]].astype(float)
    diff = cb - ca
    diff -= L * np.round(diff / L)
    mid = ca + 0.5 * diff
    mid -= L * np.round(mid / L)
    r = np.linalg.norm(mid, axis=1)

    bins = np.arange(0.0, L / 2 + 0.5, 1.0)
    which = np.digitize(r, bins) - 1
    prof = []
    for b in range(len(bins) - 1):
        sel = which == b
        if sel.sum() == 0:
            continue
        prof.append({"r": float(r[sel].mean()), "n_bonds": int(sel.sum()),
                     "mean_abs": float(np.abs(delta_d[sel]).mean()),
                     "mean_signed": float(delta_d[sel].mean()),
                     "rms": float(np.sqrt((delta_d[sel] ** 2).mean()))})
    rr = np.array([p["r"] for p in prof])
    aa = np.array([p["mean_abs"] for p in prof])
    fit = (rr >= 2.0) & (rr <= L / 2 - 1) & (aa > 1e-13)
    out = {"L": L, "mass": mass, "V": V, "antiperiodic": antiperiodic,
           "gap_without": float(gap0), "gap_with": float(gap1),
           "impurity_site_density": dens_shift, "profile": prof,
           "fit_range": [2.0, L / 2 - 1], "n_fit_points": int(fit.sum())}
    if fit.sum() >= 4:
        x, y = rr[fit], np.log(aa[fit])
        cp = np.polyfit(np.log(x), y, 1)
        ce = np.polyfit(x, y, 1)
        out["power_law_exponent"] = float(cp[0])
        out["power_law_rms_resid"] = float(np.sqrt(np.mean((np.polyval(cp, np.log(x)) - y) ** 2)))
        out["exp_decay_length"] = float(-1.0 / ce[0])
        out["exp_rms_resid"] = float(np.sqrt(np.mean((np.polyval(ce, x) - y) ** 2)))
        # how badly does a pure 1/r law (slope fixed at -1) fit?
        c1 = np.mean(y + np.log(x))
        out["one_over_r_rms_resid"] = float(np.sqrt(np.mean((c1 - np.log(x) - y) ** 2)))
        out["falloff_factor_r2_to_rmax"] = float(aa[fit][0] / aa[fit][-1])
        out["one_over_r_would_give"] = float(rr[fit][-1] / rr[fit][0])
    out["seconds"] = round(time.time() - t0, 1)
    print(f"L={L} m={mass:4.2f} V={V:4.2f} apbc={antiperiodic!s:5} gap={gap0:.4f} "
          f"power-exp={out.get('power_law_exponent', float('nan')):6.2f} "
          f"(rms {out.get('power_law_rms_resid', float('nan')):.2f}) "
          f"exp-length={out.get('exp_decay_length', float('nan')):5.2f} "
          f"(rms {out.get('exp_rms_resid', float('nan')):.2f}) "
          f"1/r-rms={out.get('one_over_r_rms_resid', float('nan')):.2f} "
          f"falloff={out.get('falloff_factor_r2_to_rmax', float('nan')):.2e} "
          f"[{out['seconds']}s]", flush=True)
    return out


def main():
    L = 20
    results = []
    for mass in (1.0, 0.3):
        for V in (1.0, 0.1):
            results.append(run_case(L, mass, V))
    # near-gapless: antiperiodic box so the Fermi level is not degenerate
    for V in (1.0, 0.1):
        results.append(run_case(L, 0.0, V, antiperiodic=True))
    # size check for the gapped case
    results.append(run_case(14, 1.0, 1.0))
    (OUT / "results.json").write_text(json.dumps({"results": results}, indent=1))
    print("wrote", OUT / "results.json")


if __name__ == "__main__":
    main()
