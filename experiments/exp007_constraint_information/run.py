"""EXP-007  Is "readable from far away" made by a field's 1/r shape, or by a constraint?

A source sits in a superposition of two places: a (centre of a sphere) and b (the point
of the periodic box farthest from a). Linear free fields respond with a static classical
shift delta (a coherent displacement) that differs between the two branches. A shell of
radius R around a sees the shift plus its own vacuum noise V_R. The distinguishability

        D(R) = delta^T V_R^{-1} delta

is the signal-to-noise ratio (squared) of the best measurement on the shell. Because the
ground state has no field-momentum cross-correlations and only the field is displaced, it
is also the quantum Fisher information of the displacement (up to a fixed factor 2 in our
convention). If V_R is singular along a direction in which delta has a component, D is
infinite: the shell can tell the branches apart perfectly.

Systems (pre-registered in PREREGISTRATION.md):
  G   lattice Maxwell (noncompact U(1)); Gauss's law div E = rho holds as an operator identity
  P   Proca (massive vector); same coupling, no Gauss constraint
  S   massless scalar (a tiny regulator mass m0, with mL << 1, makes the k = 0 mode finite)
  Sm  massive scalar

Run:  python experiments/exp007_constraint_information/run.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
NULL_TOL = 1e-10


def kvecs(L):
    k = 2 * np.pi * np.fft.fftfreq(L)
    return np.meshgrid(k, k, k, indexing="ij")


def lattice(L):
    K = kvecs(L)
    d = [1 - np.exp(-1j * kk) for kk in K]                  # divergence factors: div E = sum_mu d_mu E_mu
    lap = sum(np.abs(x) ** 2 for x in d)                    # minus the lattice Laplacian, |d|^2
    return K, d, lap


# ----------------------------------------------------------------------------- covariances
def scalar_cov(L, m):
    _, _, lap = lattice(L)
    w = np.sqrt(lap + m ** 2)
    with np.errstate(divide="ignore"):
        Ck = np.where(w > 0, 1 / (2 * w), 0.0)
    return np.real(np.fft.ifftn(Ck))                         # C(r) = <phi(x+r) phi(x)>


def vector_cov(L, m):
    """<E_mu(x+r) E_nu(x)> for Maxwell (m = 0) or Proca (m > 0):
    transverse part (w/2) P_T, longitudinal part (m^2 / 2w) P_L, with w^2 = m^2 + |d|^2."""
    _, d, lap = lattice(L)
    w = np.sqrt(lap + m ** 2)
    C = np.zeros((3, 3, L, L, L))
    safe = lap > 0
    for mu in range(3):
        for nu in range(3):
            PL = np.where(safe, np.conj(d[mu]) * d[nu] / np.where(safe, lap, 1), 0.0)
            PT = (1.0 if mu == nu else 0.0) - PL
            Mk = 0.5 * w * PT + np.where(w > 0, 0.5 * m ** 2 / np.where(w > 0, w, 1), 0.0) * PL
            if mu == nu:                                       # k = 0: no preferred direction
                Mk = np.where(safe, Mk, 0.5 * w)
            C[mu, nu] = np.real(np.fft.ifftn(Mk))
    return C


# ----------------------------------------------------------------------------- static fields
def potential(L, m, a, b):
    """phi solving (-lap + m^2) phi = delta_a - delta_b on the torus."""
    rho = np.zeros((L, L, L)); rho[a] += 1; rho[b] -= 1
    _, _, lap = lattice(L)
    den = lap + m ** 2
    rk = np.fft.fftn(rho)
    with np.errstate(divide="ignore", invalid="ignore"):
        phik = np.where(den > 0, rk / np.where(den > 0, den, 1), 0.0)
    return np.real(np.fft.ifftn(phik)), rho


def efield(phi):
    """E_mu(x) = -(phi(x + e_mu) - phi(x)) on link (x, mu)."""
    return np.stack([-(np.roll(phi, -1, axis=mu) - phi) for mu in range(3)])


# ----------------------------------------------------------------------------- geometry
def signed(L):
    x = np.arange(L); x = np.where(x > L // 2, x - L, x)
    return np.meshgrid(x, x, x, indexing="ij")


def shell_sites(L, R, w):
    X = signed(L); r = np.sqrt(sum(c.astype(float) ** 2 for c in X))
    idx = np.argwhere((r >= R) & (r < R + w))
    return idx


def shell_links(L, R, w):
    X = signed(L); out = []
    for mu in range(3):
        mid = [c.astype(float) for c in X]; mid[mu] = mid[mu] + 0.5
        r = np.sqrt(sum(c ** 2 for c in mid))
        for s in np.argwhere((r >= R) & (r < R + w)):
            out.append((mu, *s))
    return np.array(out)


def gauss_surface(L, rho_surf):
    """Links crossing the boundary of S = {sites with |x| < rho_surf}, with the sign that
    makes sum(sign * E) = outward flux = enclosed charge."""
    X = signed(L); r = np.sqrt(sum(c.astype(float) ** 2 for c in X)); inside = r < rho_surf
    out = []
    for mu in range(3):
        nxt = np.roll(inside, -1, axis=mu)                     # is x + e_mu inside?
        for s in np.argwhere(inside & ~nxt):
            out.append(((mu, *s), +1.0))
        for s in np.argwhere(~inside & nxt):
            out.append(((mu, *s), -1.0))
    return out


# ----------------------------------------------------------------------------- distinguishability
def distinguish(V, delta):
    lam, U = np.linalg.eigh(V)
    proj = U.T @ delta
    null = lam < NULL_TOL * lam.max()
    D_rest = float(np.sum(proj[~null] ** 2 / lam[~null]))
    null_comp = float(np.sqrt(np.sum(proj[null] ** 2)) / np.linalg.norm(delta)) if null.any() else 0.0
    return {"D_finite_part": D_rest, "n_null_modes": int(null.sum()), "delta_in_null_space": null_comp,
            "D_infinite": bool(null_comp > 1e-6), "min_eig_over_max": float(lam.min() / lam.max())}


def scalar_case(L, m, R, w, C=None, phi=None):
    a, b = (0, 0, 0), (L // 2, L // 2, L // 2)
    if C is None:
        C = scalar_cov(L, m)
    if phi is None:
        phi, _ = potential(L, m, a, b)
    idx = shell_sites(L, R, w)
    diff = (idx[:, None, :] - idx[None, :, :]) % L
    V = C[diff[..., 0], diff[..., 1], diff[..., 2]]
    delta = phi[idx[:, 0], idx[:, 1], idx[:, 2]]
    return {"n": len(idx), **distinguish(V, delta), "signal_rms": float(np.sqrt(np.mean(delta ** 2)))}


def vector_case(L, m, R, w, C=None, E=None, drop_flux=False):
    a, b = (0, 0, 0), (L // 2, L // 2, L // 2)
    if C is None:
        C = vector_cov(L, m)
    if E is None:
        phi, _ = potential(L, m, a, b); E = efield(phi)
    lk = shell_links(L, R, w)
    mu, xyz = lk[:, 0], lk[:, 1:]
    diff = (xyz[:, None, :] - xyz[None, :, :]) % L
    V = C[mu[:, None], mu[None, :], diff[..., 0], diff[..., 1], diff[..., 2]]
    delta = E[mu, xyz[:, 0], xyz[:, 1], xyz[:, 2]]
    out = {"n": len(lk), **distinguish(V, delta), "signal_rms": float(np.sqrt(np.mean(delta ** 2)))}
    if drop_flux:
        # Q4: remove the "electric centre": project out every direction that V says is noise-free
        # (for Maxwell these are exactly the fluxes through closed surfaces inside the shell).
        out["note"] = "D_finite_part is the information OUTSIDE the noise-free (centre) directions"
    return out


def checks(L=16, m=0.0):
    """Built-in tests: Gauss's law for the static field; zero vacuum noise of a closed-surface flux."""
    a, b = (0, 0, 0), (L // 2, L // 2, L // 2)
    phi, rho = potential(L, 0.0, a, b); E = efield(phi)
    div = sum(E[mu] - np.roll(E[mu], 1, axis=mu) for mu in range(3))
    C = vector_cov(L, m)
    surf = gauss_surface(L, 3.5)
    s = np.array([sg for _, sg in surf]); lk = np.array([l for l, _ in surf])
    flux = float(sum(sg * E[l[0], l[1], l[2], l[3]] for l, sg in surf))
    diff = (lk[:, None, 1:] - lk[None, :, 1:]) % L
    V = C[lk[:, 0][:, None], lk[:, 0][None, :], diff[..., 0], diff[..., 1], diff[..., 2]]
    var_flux = float(s @ V @ s)
    var_single = float(np.mean(np.diag(V)))
    Cs = scalar_cov(L, 0.5)
    return {"max_gauss_violation": float(np.abs(div - rho).max()), "flux_through_sphere": flux,
            "vacuum_variance_of_flux": var_flux, "vacuum_variance_single_link": var_single,
            "n_surface_links": len(surf), "scalar_cov_symmetric": bool(np.allclose(Cs, np.roll(np.flip(Cs), 1, axis=(0, 1, 2))))}


def fit_power(R, D):
    R, D = np.asarray(R, float), np.asarray(D, float)
    ok = (D > 0) & np.isfinite(D)
    if ok.sum() < 3:
        return None
    return float(np.polyfit(np.log(R[ok]), np.log(D[ok]), 1)[0])


def main():
    RES.mkdir(exist_ok=True)
    out = {"checks": {"maxwell_m0": checks(16, 0.0), "proca_m0.5": checks(16, 0.5)}}
    print("checks:", json.dumps(out["checks"], indent=1), flush=True)
    W = 2.0
    out["width"] = W
    cases = [("G", "vector", 0.0), ("P", "vector", 0.5), ("S", "scalar", 1e-3), ("Sm", "scalar", 0.5)]
    for L in (32, 48):
        Rs = [2, 3, 4, 5, 6, 7, 8] + ([10, 12] if L == 48 else [])
        for name, kind, m in cases:
            if kind == "vector":
                C = vector_cov(L, m); E = efield(potential(L, m, (0, 0, 0), (L // 2,) * 3)[0])
            else:
                C = scalar_cov(L, m); phi = potential(L, m, (0, 0, 0), (L // 2,) * 3)[0]
            rows = []
            for R in Rs:
                if kind == "vector" and R > 8:                   # link matrices get large; keep it tractable
                    continue
                r = vector_case(L, m, R, W, C, E) if kind == "vector" else scalar_case(L, m, R, W, C, phi)
                r["R"] = R; rows.append(r)
                print(f"L={L} {name:2s} m={m:<6g} R={R:2d} n={r['n']:5d} D_finite={r['D_finite_part']:.4e} "
                      f"null_modes={r['n_null_modes']:3d} delta_in_null={r['delta_in_null_space']:.2e} "
                      f"INFINITE={r['D_infinite']}", flush=True)
            out.setdefault(f"L{L}", {})[name] = {"m": m, "rows": rows,
                                                 "power_law_exponent_of_D_finite": fit_power([x["R"] for x in rows], [x["D_finite_part"] for x in rows])}
    # robustness of the massless scalar to its regulator mass
    for m0 in (1e-2, 1e-4):
        C = scalar_cov(48, m0); phi = potential(48, m0, (0, 0, 0), (24,) * 3)[0]
        rows = [{"R": R, **scalar_case(48, m0, R, W, C, phi)} for R in (2, 4, 6, 8, 10, 12)]
        out.setdefault("scalar_regulator_check", {})[str(m0)] = {"rows": rows, "exponent": fit_power([x["R"] for x in rows], [x["D_finite_part"] for x in rows])}
        print(f"regulator m0={m0}: D_finite =", " ".join(f"{x['D_finite_part']:.3e}" for x in rows), flush=True)
    (RES / "results.json").write_text(json.dumps(out, indent=1, default=float))
    for L in (32, 48):
        print(L, {k: v["power_law_exponent_of_D_finite"] for k, v in out[f"L{L}"].items()})


if __name__ == "__main__":
    main()
