"""Known / expected long-distance exponents (the novelty filter). Each entry: prediction and its basis.
Returns None when nothing is entered (such cases go to the literature search if the data are clean)."""


def boson(q, D, z, s, m, direction):
    if m > 0:
        return "fast", "gapped: exponential clustering (standard)"
    poly_q = (D == 1 and z % 2 == 0 and s >= z // 2)       # kernel lambda0^(s - z/2) is a lattice polynomial
    if q in ("Gq", "MI") and poly_q:
        return "strictly_local", "D = 1, even z, s >= z/2: Gq and Gp kernels are polynomials (calibration amendment)"
    if q == "Gq":
        return D + 2 * s - z, "Fourier transform of k0^(2s) |k|^(-z): r^-(D+2s-z) (dimensional analysis)"
    if q == "Gp":
        if z % 2 == 0:
            return "strictly_local", "omega = lambda^(z/2) is a lattice polynomial for even z: finite-range kernel"
        return D + 2 * s + z, "Fourier transform of k0^(2s) |k|^z, z odd: r^-(D+2s+z) (dimensional analysis)"
    if q == "MI":
        return 2 * (D + 2 * s - z), "MI ~ (Gq/Gq0)^2 at long distance (Gaussian expansion); Cardy-type 4*Delta rule"
    return None, ""


def fermion(q, D, n, direction):
    nested = abs(n - 0.5) < 1e-9 and D >= 2
    if nested and D == 2 and direction == "axis":
        # calibration amendment: direct integration over the diamond |kx|+|ky|<pi gives
        # G(x,0) = (1 - (-1)^x) / (pi^2 x^2), i.e. exactly r^-2 on odd sites, 0 on even sites
        return {"G": 2, "MI": 4}.get(q), "half-filled square lattice: G(x,0) = 2/(pi^2 x^2), x odd (direct integration)"
    if nested:
        return None, "nested (flat) Fermi surface: no formula entered"
    if q == "G":
        return (D + 1) / 2, "stationary phase on a curved (D-1)-dim Fermi surface: r^-(D+1)/2 (standard)"
    if q == "MI":
        return D + 1, "MI ~ |G|^2 (Gaussian expansion)"
    return None, ""
