"""Discovery engine, core: families, measures, exponent extraction, relation search. See PROTOCOL.md."""
import itertools
from math import comb

import numpy as np


# ============================================================================ families
def kgrid(D, L):
    k = 2 * np.pi * np.fft.fftfreq(L)
    return np.meshgrid(*([k] * D), indexing="ij")


def boson_kernels(D, L, z, m, s):
    """Momentum-space kernels of the block mode q = sum_j w_j phi(x + j e0), p = sum_j w_j pi / sum w^2,
    with w the s-th finite difference. Returns (Gq_k, Gp_k)."""
    K = kgrid(D, L)
    lam = sum(2 - 2 * np.cos(k) for k in K)
    w = np.sqrt(m ** 2 + lam ** z)
    W2 = (2 - 2 * np.cos(K[0])) ** s
    with np.errstate(divide="ignore", invalid="ignore"):
        Gq = np.where(w > 0, W2 / (2 * np.where(w > 0, w, 1)), 0.0)
    Gp = W2 * w / 2 / comb(2 * s, s) ** 2
    # k = 0: a kernel vanishing as k -> 0 must be 0 there (already so). Only a degree-0 kernel (m = 0, 2s = z)
    # has a non-zero, possibly direction-dependent limit; use the mean of the nearest neighbours.
    for G in ((Gq,) if (m == 0 and 2 * s == z) else ()):
        vals = []
        for ax in range(D):
            for sgn in (1, -1):
                idx = [0] * D; idx[ax] = sgn
                vals.append(G[tuple(idx)])
        G[(0,) * D] = np.mean(vals)          # removes the O(1/L^D) constant offset of a dropped k = 0 term
    return Gq, Gp


def fermion_occupation(D, L, mu, hop=None):
    K = kgrid(D, L)
    hop = hop or [1.0] * D
    eps = sum(-2 * t * np.cos(k) for t, k in zip(hop, K))
    f = np.where(eps < mu - 1e-12, 1.0, np.where(eps > mu + 1e-12, 0.0, 0.5))
    return f, float(f.mean())


def real_space(Xk):
    return np.real(np.fft.ifftn(Xk))


def along(X, D, direction, rmax):
    """Values X(r) for r = 1..rmax along axis 0 or the main diagonal; returns (distance, values)."""
    r = np.arange(1, rmax + 1)
    if direction == "axis":
        idx = (r,) + (np.zeros_like(r),) * (D - 1)
        return r.astype(float), X[idx]
    idx = (r,) * D
    return r * np.sqrt(D), X[idx]


# ============================================================================ mutual information (stable series)
def _h1(nu):
    return np.log((nu + 0.5) / (nu - 0.5))


def _h2(nu):
    return -1.0 / (nu ** 2 - 0.25)


def _h(nu):
    a, b = nu + 0.5, nu - 0.5
    return a * np.log(a) - (b * np.log(b) if b > 0 else 0.0)


def boson_MI(a, b, c, d):
    """MI of two identical single bosonic modes, Gamma_q = [[a,c],[c,a]], Gamma_p = [[b,d],[d,b]], [q,p]=i."""
    nu = np.sqrt(a * b)
    x, y = c / a, d / b
    if max(abs(x), abs(y)) < 1e-3:
        f1 = nu * _h1(nu); f2 = nu * _h1(nu) + nu ** 2 * _h2(nu)
        return f1 * (x * x + y * y) / 2 - f2 * (x + y) ** 2 / 4
    return 2 * _h(nu) - _h(np.sqrt((a + c) * (b + d))) - _h(np.sqrt((a - c) * (b - d)))


def _H(l):
    return -(l * np.log(l) + (1 - l) * np.log(1 - l))


def fermion_MI(n, g):
    g = abs(g)
    if g < 1e-4:
        return g * g / (n * (1 - n))
    return 2 * _H(n) - _H(n + g) - _H(n - g)


# ============================================================================ exponent extraction
def envelope(v, win=6):
    """Root-mean-square over a sliding window (smooths oscillations such as Friedel oscillations)."""
    a = np.asarray(v, float) ** 2          # direct windowed mean: a running sum loses precision over decades
    return np.sqrt(np.lib.stride_tricks.sliding_window_view(a, win).mean(axis=1)), win


def extract(r, v, scale, r_lo, floor_rel=1e-15, win=6):
    """Classify the long-distance behaviour of |v(r)| on r >= r_lo. scale: the quantity's natural size
    (e.g. its value at zero distance). Returns dict with class and exponent."""
    sel = r >= r_lo
    r, v = r[sel], v[sel]
    if len(r) < 8:
        return {"class": "too_short"}
    if np.max(np.abs(v)) < 1e-13 * scale:
        return {"class": "strictly_local"}
    floor = floor_rel * scale
    env, _ = envelope(v, win)
    re = r[:len(env)] + 0.5 * (win - 1) * (r[1] - r[0])        # window centre
    good = env > floor * 1000
    if not good.all():
        cut = int(np.argmin(good))
        re, env = re[:cut], env[:cut]
        if len(re) < 8:
            return {"class": "below_noise"}
    lr, le = np.log(re), np.log(env)
    pts = np.unique(np.round(np.exp(np.linspace(0, np.log(len(re)), 10)) - 1).astype(int))
    slopes = np.diff(le[pts]) / np.diff(lr[pts])
    slopes = slopes[np.isfinite(slopes)]
    if len(slopes) < 4:
        return {"class": "too_short"}
    p_fit = float(np.polyfit(lr, le, 1)[0])
    third = max(1, len(slopes) // 3)
    first, last = np.mean(slopes[:third]), np.mean(slopes[-third:])
    q75, q25 = np.percentile(slopes, [75, 25])
    # model comparison: power law (linear in log r) versus exponential (linear in r)
    res_pow = np.std(le - np.polyval(np.polyfit(lr, le, 1), lr))
    kexp = np.polyfit(re, le, 1)
    res_exp = np.std(le - np.polyval(kexp, re))
    h = len(lr) // 2
    p_a = -float(np.polyfit(lr[:h], le[:h], 1)[0]); p_b = -float(np.polyfit(lr[h:], le[h:], 1)[0])
    out = {"p": p_b, "p_whole": -p_fit, "p_firsthalf": p_a, "drift": p_b - p_a, "p_first": -float(first), "p_last": -float(last), "iqr": float(q75 - q25),
           "r_range": [float(re[0]), float(re[-1])], "res_pow": float(res_pow), "res_exp": float(res_exp),
           "exp_rate": float(-kexp[0])}
    if (res_exp < 0.5 * res_pow and -kexp[0] > 0.05) or (p_b > 3 and p_b - p_a > 0.1 * p_b + 0.5):
        out["class"] = "fast"                      # faster than any power: the log-log slope keeps steepening
    elif p_b < 0.1:
        out["class"] = "strictly_local" if np.max(np.abs(v)) < 1e-8 * scale else "nondecaying"
    elif abs(p_b - p_a) < 0.05 * abs(p_b) + 0.1 and re[-1] / re[0] >= 4:
        out["class"] = "power"
    elif abs(p_b - p_a) < 0.05 * abs(p_b) + 0.1:
        out["class"] = "short_range"               # too little range (< factor 4) to call it a power law
    else:
        out["class"] = "unsteady"
    return out


# ============================================================================ relation search
def relation_search(points, var_names, max_coef=4, max_const=8, tol=0.15, half=True, min_frac=1.0):
    """points: list of (dict vars, p). Search 2p = sum a_i*2*var_i ... implemented as p = sum c_i var_i + e with
    c_i, e in steps of 1/2 (if half) inside the bounds. Returns accepted relations sorted by simplicity."""
    X = np.array([[pt[0][v] for v in var_names] for pt in points], float)
    y = np.array([pt[1] for pt in points], float)
    step = 0.5 if half else 1.0
    cvals = np.arange(-max_coef, max_coef + step / 2, step)
    evals = np.arange(-max_const, max_const + step / 2, step)
    acc = []
    for cs in itertools.product(cvals, repeat=len(var_names)):
        base = X @ np.array(cs)
        res = y[:, None] - base[:, None] - evals[None, :]
        inl = np.abs(res) < tol
        frac = inl.mean(axis=0)
        for j in np.where(frac >= min_frac)[0]:
            acc.append({"coef": dict(zip(var_names, map(float, cs))), "const": float(evals[j]),
                        "max_res": float(np.abs(res[inl[:, j], j]).max()), "inlier_frac": float(frac[j]),
                        "outliers": [i for i in range(len(y)) if not inl[i, j]],
                        "complexity": float(sum(abs(c) for c in cs) + abs(evals[j]) + 0.5 * sum((c % 1) != 0 for c in cs) + 0.5 * ((evals[j] % 1) != 0))})
    acc.sort(key=lambda a: (-a["inlier_frac"], a["complexity"], a["max_res"]))
    return acc


def loo_ok(points, var_names, rel, tol=0.15):
    """Leave-one-out: for each point, the simplest relation found WITHOUT it must predict it within tol and
    coincide with rel."""
    for i in range(len(points)):
        sub = points[:i] + points[i + 1:]
        if len(sub) < 3:
            return False
        r2 = relation_search(sub, var_names)
        if not r2:
            return False
        best = r2[0]
        pred = sum(best["coef"][v] * points[i][0][v] for v in var_names) + best["const"]
        if abs(pred - points[i][1]) > tol:
            return False
    return True


def fmt_rel(rel, target="p"):
    terms = [f"{c:+g}*{v}" for v, c in rel["coef"].items() if c != 0]
    return f"{target} = " + " ".join(terms) + f" {rel['const']:+g}"
