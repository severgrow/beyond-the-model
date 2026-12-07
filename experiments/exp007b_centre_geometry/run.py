"""EXP-007b  Where does Gauss's law store charge information, and can pairwise entanglement geometry see it?

Pre-registered in PREREGISTRATION.md (committed before this file existed).

Part 1  vacuum mutual information between 3x3x3 cells: Maxwell with electric centre (EC), Maxwell
        without centre (NC), massless scalar.
Part 2  a static charge at a (origin) versus b (far corner):
        (a) a single distant cell                (D for EC, NC, scalar)
        (b) a closed lattice surface around a    (chi = 1 bit for EC?)
        (c) secret-sharing curve: a fraction f of the surface, contiguous or random

Conventions. Maxwell links (mu, x): E on link from x to x+e_mu. [A_l, E_m] = i delta_lm.
Ground state: <E E>(k) = (w/2) P_T, <A A>(k) = (1/2w) P_T (Coulomb gauge; only loops of A are used,
so the gauge does not matter), <{A, E}> = 0. The k = 0 modes are left out (zero total flux sector).

Run:  python experiments/exp007b_centre_geometry/run.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import null_space

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("exp007_run", HERE.parent / "exp007_constraint_information" / "run.py")
e7 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(e7)   # reuses EXP-007 covariances, fields, geometry

TOL = 1e-10


# ----------------------------------------------------------------------------- covariances
def vector_A_cov(L):
    """<A_mu(x+r) A_nu(x)> in Coulomb gauge (massless)."""
    _, d, lap = e7.lattice(L)
    w = np.sqrt(lap); safe = lap > 0
    C = np.zeros((3, 3, L, L, L))
    for mu in range(3):
        for nu in range(3):
            PL = np.where(safe, np.conj(d[mu]) * d[nu] / np.where(safe, lap, 1), 0.0)
            PT = (1.0 if mu == nu else 0.0) - PL
            Mk = np.where(safe, 0.5 / np.where(safe, w, 1) * PT, 0.0)
            C[mu, nu] = np.real(np.fft.ifftn(Mk))
    return C


def scalar_pi_cov(L, m):
    _, _, lap = e7.lattice(L)
    return np.real(np.fft.ifftn(0.5 * np.sqrt(lap + m ** 2)))


def link_block(C, lk1, lk2, L):
    mu1, x1 = lk1[:, 0], lk1[:, 1:]; mu2, x2 = lk2[:, 0], lk2[:, 1:]
    return C[(mu1[:, None], mu2[None, :]) + tuple((x1[:, None, c] - x2[None, :, c]) % L for c in range(3))]


def site_block(C, s1, s2, L):
    return C[tuple((s1[:, None, c] - s2[None, :, c]) % L for c in range(3))]


# ----------------------------------------------------------------------------- graph pieces
def incidence(lk, L):
    """Vertex-by-link incidence matrix of the graph formed by the links (endpoints as vertices)."""
    verts = {}
    rows, cols, vals = [], [], []
    for j, (mu, x, y, z) in enumerate(lk):
        s = (x % L, y % L, z % L); e = list(s); e[mu] = (e[mu] + 1) % L; e = tuple(e)
        for v, sg in ((s, -1.0), (e, +1.0)):
            i = verts.setdefault(v, len(verts)); rows.append(i); cols.append(j); vals.append(sg)
    B = np.zeros((len(verts), len(lk))); B[rows, cols] = vals
    return B


def cycle_cut(lk, L):
    """Orthonormal bases of the cycle space Z (loops) and its complement C (cut space) of a link set."""
    B = incidence(lk, L)
    Z = null_space(B)                                   # B z = 0  <=>  z is a closed loop
    Cc = null_space(Z.T) if Z.shape[1] else np.eye(len(lk))
    return Z, Cc


# ----------------------------------------------------------------------------- entropies
def h_nu(nu):
    nu = np.maximum(nu, 0.5 + 1e-15)
    a, b = nu + 0.5, nu - 0.5
    return float(np.sum(a * np.log(a) - np.where(b > 1e-14, b * np.log(np.where(b > 1e-14, b, 1)), 0.0)))


def quantum_S(Gq, Gp):
    if Gq.shape[0] == 0:
        return 0.0, 0.5
    ev = np.linalg.eigvals(Gq @ Gp).real
    nu = np.sqrt(np.maximum(ev, 0))
    return h_nu(nu), float(nu.min())


def support(G, tol=TOL):
    """Orthonormal basis of the non-deterministic directions of a covariance matrix."""
    lam, U = np.linalg.eigh(G)
    keep = lam > tol * max(lam.max(), 1e-300)
    return U[:, keep], lam[keep]


def maxwell_pieces(lk, CE, CA, L):
    """Pieces needed for EC and NC entropies of a link set."""
    GE = link_block(CE, lk, lk, L); GA = link_block(CA, lk, lk, L)
    Z, Cc = cycle_cut(lk, L)
    Gq = Z.T @ GA @ Z
    Gp = Z.T @ GE @ Z
    # centre: E projected on the cut space; drop deterministic (Gauss-law) directions
    Gcc = Cc.T @ GE @ Cc
    Us, lam = support(Gcc)
    Q = Cc @ Us                                          # orthonormal basis (in link space) of the random centre
    Gzz = Q.T @ GE @ Q; Gpz = Z.T @ GE @ Q
    Gp_cond = Gp - Gpz @ np.linalg.solve(Gzz, Gpz.T) if Q.shape[1] else Gp
    S_nc, numin_nc = quantum_S(Gq, Gp)
    S_qc, numin_ec = quantum_S(Gq, Gp_cond)
    return {"Q": Q, "Gzz": Gzz, "S_nc": S_nc, "S_q_cond": S_qc, "nu_min": min(numin_nc, numin_ec),
            "n_links": len(lk), "n_loops": Z.shape[1], "n_centre": Cc.shape[1], "n_centre_random": Q.shape[1]}


def maxwell_MI(lkA, lkB, CE, CA, L):
    pa, pb, pab = (maxwell_pieces(x, CE, CA, L) for x in (lkA, lkB, np.vstack([lkA, lkB])))
    I_nc = pa["S_nc"] + pb["S_nc"] - pab["S_nc"]
    out = {"I_NC": I_nc, "nu_min": min(pa["nu_min"], pb["nu_min"], pab["nu_min"]),
           "loops_add_up": pab["n_loops"] == pa["n_loops"] + pb["n_loops"],
           "centre_adds_up": pab["n_centre_random"] == pa["n_centre_random"] + pb["n_centre_random"]}
    if out["loops_add_up"] and out["centre_adds_up"]:
        # classical (centre) part: Gaussian MI in the direct-sum coordinates (disjoint links)
        nA = len(lkA)
        QA, QB = pa["Q"], pb["Q"]
        Qj = np.zeros((len(lkA) + len(lkB), QA.shape[1] + QB.shape[1]))
        Qj[:nA, :QA.shape[1]] = QA; Qj[nA:, QA.shape[1]:] = QB
        GE = link_block(CE, np.vstack([lkA, lkB]), np.vstack([lkA, lkB]), L)
        Gj = Qj.T @ GE @ Qj
        sA = np.linalg.slogdet(pa["Gzz"])[1]; sB = np.linalg.slogdet(pb["Gzz"])[1]
        sj, sgn = np.linalg.slogdet(Gj)[1], np.linalg.slogdet(Gj)[0]
        lam_min = np.linalg.eigvalsh(Gj).min() / np.linalg.eigvalsh(Gj).max()
        if lam_min < TOL:
            I_cl = float("inf")
        else:
            I_cl = 0.5 * (sA + sB - sj)
        I_q = pa["S_q_cond"] + pb["S_q_cond"] - pab["S_q_cond"]
        out.update({"I_EC": I_cl + I_q, "I_EC_classical": I_cl, "I_EC_quantum": I_q})
    else:
        # the union has a new loop or a new deterministic flux: a centre variable of A equals (minus) one of B
        out.update({"I_EC": float("inf"), "I_EC_classical": float("inf"), "I_EC_quantum": None})
    return out


def scalar_MI(sA, sB, Cphi, Cpi, L):
    """Pre-registered version: algebra of all phi and pi on the sites (regulator mass m0)."""
    def S(s):
        return quantum_S(site_block(Cphi, s, s, L), site_block(Cpi, s, s, L))
    a, b, ab = S(sA), S(sB), S(np.vstack([sA, sB]))
    return {"I_scalar": a[0] + b[0] - ab[0], "nu_min": min(a[1], b[1], ab[1])}


def gaussian_MI_two_algebras(GA_q, GA_p, GB_q, GB_p, Xq, Xp):
    """MI between two commuting Gaussian algebras with canonical pairs (q, p), cross-covariances Xq (A-q with
    B-q) and Xp (A-p with B-p), no q-p cross terms."""
    Gq = np.block([[GA_q, Xq], [Xq.T, GB_q]]); Gp = np.block([[GA_p, Xp], [Xp.T, GB_p]])
    return quantum_S(GA_q, GA_p)[0] + quantum_S(GB_q, GB_p)[0] - quantum_S(Gq, Gp)[0]


def scalar_shift_full(sA, sB, Cphi, Cpi, L):
    """Mutual information between the shift-symmetric algebras of two cells (the joint algebra is generated by
    both, NOT by the union's own differences), with and without the classical centre (total pi of each cell)."""
    def basis(n):
        return null_space(np.ones((1, n))), np.ones((n, 1)) / np.sqrt(n)
    DA, oA = basis(len(sA)); DB, oB = basis(len(sB))
    Pq = site_block(Cphi, sA, sA, L), site_block(Cphi, sB, sB, L), site_block(Cphi, sA, sB, L)
    Pp = site_block(Cpi, sA, sA, L), site_block(Cpi, sB, sB, L), site_block(Cpi, sA, sB, L)
    qA, qB, qX = DA.T @ Pq[0] @ DA, DB.T @ Pq[1] @ DB, DA.T @ Pq[2] @ DB
    pA, pB, pX = DA.T @ Pp[0] @ DA, DB.T @ Pp[1] @ DB, DA.T @ Pp[2] @ DB
    I_nc = gaussian_MI_two_algebras(qA, pA, qB, pB, qX, pX)
    # with centre: z = (zA, zB); condition the p-block on z, add the classical MI of z
    Mz = np.block([[oA.T @ Pp[0] @ oA, oA.T @ Pp[2] @ oB], [oB.T @ Pp[2].T @ oA, oB.T @ Pp[1] @ oB]])
    Cpz = np.block([[DA.T @ Pp[0] @ oA, DA.T @ Pp[2] @ oB], [DB.T @ Pp[2].T @ oA, DB.T @ Pp[1] @ oB]])
    Pfull = np.block([[pA, pX], [pX.T, pB]]) - Cpz @ np.linalg.solve(Mz, Cpz.T)
    pA_c = pA - Cpz[:pA.shape[0], :1] @ Cpz[:pA.shape[0], :1].T / Mz[0, 0]
    pB_c = pB - Cpz[pA.shape[0]:, 1:] @ Cpz[pA.shape[0]:, 1:].T / Mz[1, 1]
    nA = qA.shape[0]
    Gq = np.block([[qA, qX], [qX.T, qB]])
    I_q = quantum_S(qA, pA_c)[0] + quantum_S(qB, pB_c)[0] - quantum_S(Gq, Pfull)[0]
    I_cl = 0.5 * np.log(Mz[0, 0] * Mz[1, 1] / np.linalg.det(Mz))
    return {"I_scalar_shift_NC": float(I_nc), "I_scalar_shift_EC": float(I_q + I_cl), "I_scalar_shift_classical": float(I_cl)}


def shares_vertex(lkA, lkB, L):
    def verts(lk):
        out = set()
        for mu, x, y, z in lk:
            s = (x % L, y % L, z % L); e = list(s); e[mu] = (e[mu] + 1) % L
            out.add(s); out.add(tuple(e))
        return out
    return bool(verts(lkA) & verts(lkB))


# ----------------------------------------------------------------------------- regions
def cell_links(c, b, L):
    out = []
    for x in range(b):
        for y in range(b):
            for z in range(b):
                for mu in range(3):
                    out.append((mu, (c[0] * b + x) % L, (c[1] * b + y) % L, (c[2] * b + z) % L))
    return np.array(out, dtype=np.int64)


def cell_sites(c, b, L):
    return np.array([((c[0] * b + x) % L, (c[1] * b + y) % L, (c[2] * b + z) % L)
                     for x in range(b) for y in range(b) for z in range(b)], dtype=np.int64)


# ----------------------------------------------------------------------------- information measures
def D_of(V, delta):
    return e7.distinguish(V, delta)


def chi_bits(D):
    """Mutual information (bits) between a fair coin and a 1D Gaussian observation whose two means differ
    by sqrt(D) standard deviations (exact for commuting variables)."""
    if not np.isfinite(D) or D > 1e4:
        return 1.0
    s = np.sqrt(max(D, 0.0))
    x = np.linspace(-12, s + 12, 40001)
    p0 = np.exp(-x ** 2 / 2) / np.sqrt(2 * np.pi); p1 = np.exp(-(x - s) ** 2 / 2) / np.sqrt(2 * np.pi)
    m = 0.5 * (p0 + p1)
    f = np.where(m > 0, m * np.log2(np.where(m > 0, m, 1)), 0.0)
    h_mix = -np.trapezoid(f, x)
    h_one = 0.5 * np.log2(2 * np.pi * np.e)
    return float(min(1.0, max(0.0, h_mix - h_one)))


# ----------------------------------------------------------------------------- Part 1
def part1(L=30, b=3, rmax=None):
    print(f"Part 1: vacuum cell mutual information, L={L}, cells {b}^3", flush=True)
    CE = e7.vector_cov(L, 0.0); CA = vector_A_cov(L)
    m0 = 1e-3; Cphi = e7.scalar_cov(L, m0); Cpi = scalar_pi_cov(L, m0)
    nc = L // b
    rmax = rmax or nc // 2
    lA = cell_links((0, 0, 0), b, L); sA = cell_sites((0, 0, 0), b, L)
    rows = []
    disp = sorted({tuple(sorted((abs(i), abs(j), abs(k)), reverse=True))
                   for i in range(0, rmax + 1) for j in range(0, rmax + 1) for k in range(0, rmax + 1)} - {(0, 0, 0)})
    for dvec in disp:
        lB = cell_links(dvec, b, L); sB = cell_sites(dvec, b, L)
        mw = maxwell_MI(lA, lB, CE, CA, L); sc = scalar_MI(sA, sB, Cphi, Cpi, L)
        sh = scalar_shift_full(sA, sB, Cphi, Cpi, L)
        r = float(np.sqrt(sum(x * x for x in dvec)))
        touch = shares_vertex(lA, lB, L)
        if touch:          # the union holds new loops: S_A + S_B - S_AB is not a mutual information for NC
            mw["I_NC_union_formula"] = mw["I_NC"]; mw["I_NC"] = None
        row = {"cells": list(dvec), "r_cells": r, "shares_vertex": touch, **mw, **sc, **sh}
        rows.append(row)
        print(f"  d={dvec} r={r:5.2f} I_EC={row['I_EC']:.3e} (cl {row['I_EC_classical']:.3e}) "
              f"I_NC={row['I_NC'] if row['I_NC'] is None else format(row['I_NC'], '.3e')} I_scalar(m0)={row['I_scalar']:.3e} "
              f"I_shift EC/NC={row['I_scalar_shift_EC']:.3e}/{row['I_scalar_shift_NC']:.3e} nu_min={min(row['nu_min'], sc['nu_min']):.4f}", flush=True)
    # Gauge check: replace the Coulomb-gauge A covariance by a different gauge; loops must not change.
    # (Add a pure-gauge piece <A A> += grad f grad f with random f: loops are blind to it.)
    rng = np.random.default_rng(1)
    pa = maxwell_pieces(lA, CE, CA, L)
    Z, _ = cycle_cut(lA, L)
    Binc = incidence(lA, L); g = Binc.T @ rng.normal(size=(Binc.shape[0], 5))
    gauge_leak = float(np.abs(Z.T @ g).max())
    info = {"cell_counts": {k: pa[k] for k in ("n_links", "n_loops", "n_centre", "n_centre_random")},
            "gauge_check_max_loop_component_of_pure_gauge": gauge_leak}
    print("  cell structure:", info, flush=True)
    return {"L": L, "b": b, "rows": rows, **info}


# ----------------------------------------------------------------------------- Part 2
def part2(L=32):
    print(f"Part 2: where the charge information lives, L={L}", flush=True)
    a, bpt = (0, 0, 0), (L // 2,) * 3
    out = {"L": L}
    CE = e7.vector_cov(L, 0.0)
    E = e7.efield(e7.potential(L, 0.0, a, bpt)[0])
    Cphi = e7.scalar_cov(L, 1e-3); phi = e7.potential(L, 1e-3, a, bpt)[0]
    CP = e7.vector_cov(L, 0.5); EP = e7.efield(e7.potential(L, 0.5, a, bpt)[0])

    # (a) single distant 3x3x3 cell, centred on the x axis and on the diagonal
    rows = []
    for direction in ("axis", "diagonal"):
        for r in (3, 4, 5, 6, 8, 10, 12):
            if direction == "axis":
                c0 = (r - 1, -1, -1)
            else:
                k = int(round(r / np.sqrt(3))); c0 = (k - 1, k - 1, k - 1)
                if k < 2:
                    continue
            lk = np.array([(mu, (c0[0] + x) % L, (c0[1] + y) % L, (c0[2] + z) % L)
                           for x in range(3) for y in range(3) for z in range(3) for mu in range(3)])
            st = np.array([((c0[0] + x) % L, (c0[1] + y) % L, (c0[2] + z) % L)
                           for x in range(3) for y in range(3) for z in range(3)])
            V = link_block(CE, lk, lk, L); dl = E[lk[:, 0], lk[:, 1], lk[:, 2], lk[:, 3]]
            Z, _ = cycle_cut(lk, L)
            d_ec = D_of(V, dl)["D_finite_part"]
            loop_signal = float(np.abs(Z.T @ dl).max())
            d_nc = D_of(Z.T @ V @ Z, Z.T @ dl)["D_finite_part"]
            Vs = site_block(Cphi, st, st, L); ds = phi[st[:, 0], st[:, 1], st[:, 2]]
            d_sc = D_of(Vs, ds)["D_finite_part"]
            VP = link_block(CP, lk, lk, L); dP = EP[lk[:, 0], lk[:, 1], lk[:, 2], lk[:, 3]]
            d_p = D_of(VP, dP)["D_finite_part"]
            rc = float(np.linalg.norm(np.array(c0) + 1))
            rows.append({"direction": direction, "r": rc, "D_EC": d_ec, "D_NC": d_nc, "max_loop_signal": loop_signal,
                         "D_scalar": d_sc, "D_proca": d_p, "chi_EC_bits_lower": chi_bits(d_ec), "chi_scalar_bits": chi_bits(d_sc)})
            print(f"  cell {direction:8s} r={rc:5.2f} D_EC={d_ec:.3e} D_NC={d_nc:.1e} (loop signal {loop_signal:.1e}) "
                  f"D_scalar={d_sc:.3e} D_proca={d_p:.3e}", flush=True)
    out["single_cell"] = rows

    # (b)+(c) closed surfaces and patches
    rng = np.random.default_rng(2026)
    surf_out = []
    for rho in (4.5, 6.5, 8.5):
        surf = e7.gauss_surface(L, rho)
        lk = np.array([l for l, _ in surf]); sg = np.array([s for _, s in surf])
        V = link_block(CE, lk, lk, L); dl = E[lk[:, 0], lk[:, 1], lk[:, 2], lk[:, 3]]
        flux = float(sg @ dl); flux_var = float(sg @ V @ sg)
        full = D_of(V, dl)
        # polar angle of each link midpoint (seen from a); the hole is a cap around the +z pole
        X = e7.signed(L)
        mids = np.array([[X[c][tuple(l[1:])] + (0.5 if c == l[0] else 0.0) for c in range(3)] for l in lk], float)
        theta = np.arccos(np.clip(mids[:, 2] / np.linalg.norm(mids, axis=1), -1, 1))
        order = np.argsort(theta)                           # links nearest the pole go first into the hole
        n = len(lk)
        hole_sizes = sorted(set([0, 1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64] + [int(n * q) for q in (0.05, 0.1, 0.2, 0.3, 0.5, 0.7)]))
        rows = []
        for h in hole_sizes:
            if h >= n:
                continue
            keep = np.sort(order[h:])
            dc = D_of(V[np.ix_(keep, keep)], dl[keep])
            Dc = float("inf") if dc["D_infinite"] else dc["D_finite_part"]
            # random subsets of the same size
            Dr = []
            for _ in range(5):
                kr = np.sort(rng.choice(n, n - h, replace=False))
                dr = D_of(V[np.ix_(kr, kr)], dl[kr]); Dr.append(float("inf") if dr["D_infinite"] else dr["D_finite_part"])
            Dr_mean_chi = float(np.mean([chi_bits(x) for x in Dr]))
            rows.append({"hole": h, "f": (n - h) / n, "D_contig": Dc, "chi_contig": chi_bits(Dc),
                         "D_random": Dr, "chi_random_mean": Dr_mean_chi,
                         "hole_flux_var": float(sg[order[:h]] @ V[np.ix_(order[:h], order[:h])] @ sg[order[:h]]) if h else 0.0})
            print(f"  surface rho={rho} n={n} hole={h:4d} f={(n - h) / n:.3f} D_contig={Dc:.4e} chi={chi_bits(Dc):.4f} "
                  f"| random chi={Dr_mean_chi:.4f} (D median {np.median(Dr):.3e})", flush=True)
        # scalar shell control: thin shell of sites, same cap-ordering
        st = e7.shell_sites(L, rho, 1.0).astype(np.int64)
        Vs = site_block(Cphi, st, st, L); ds = phi[st[:, 0], st[:, 1], st[:, 2]]
        Xs = np.array([[X[c][tuple(s)] for c in range(3)] for s in st], float)
        th = np.arccos(np.clip(Xs[:, 2] / np.maximum(np.linalg.norm(Xs, axis=1), 1e-12), -1, 1))
        ords = np.argsort(th); ns = len(st)
        srows = []
        for q in (0.0, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7):
            h = int(q * ns); keep = np.sort(ords[h:])
            Dsc = D_of(Vs[np.ix_(keep, keep)], ds[keep])["D_finite_part"]
            srows.append({"hole": h, "f": (ns - h) / ns, "D": Dsc, "chi": chi_bits(Dsc)})
        print(f"  scalar shell rho={rho} n={ns}: " + " ".join(f"f={x['f']:.2f}:D={x['D']:.3e}" for x in srows), flush=True)
        surf_out.append({"rho": rho, "n_links": n, "flux_signal": flux, "vacuum_flux_variance": flux_var,
                         "full": full, "chi_full": chi_bits(float("inf") if full["D_infinite"] else full["D_finite_part"]),
                         "patches": rows, "scalar_shell": {"n_sites": ns, "rows": srows}})
        print(f"  surface rho={rho}: flux={flux:.12f} vacuum flux var={flux_var:.2e} D_infinite={full['D_infinite']}", flush=True)
    out["surfaces"] = surf_out
    return out


def main():
    RES.mkdir(exist_ok=True)
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "2"):
        p2 = part2(32)
        (RES / "part2.json").write_text(json.dumps(p2, indent=1, default=float))
    if which in ("all", "1"):
        p1 = part1(30, 3)
        (RES / "part1.json").write_text(json.dumps(p1, indent=1, default=float))


if __name__ == "__main__":
    main()
