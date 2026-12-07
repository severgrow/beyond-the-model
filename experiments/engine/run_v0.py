"""Discovery engine v0 (calibration run). Families A (Lifshitz scalars) and F (free-fermion metals).
Run:  python experiments/engine/run_v0.py"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core as C  # noqa: E402
import known as K  # noqa: E402

SIZES = {1: (4096, 16384), 2: (1024, 2048), 3: (192, 256)}


def boson_runs():
    out = []
    for D in (1, 2, 3):
        for z in (1, 2, 3, 4):
            smin = next(s for s in (1, 2, 3, 4) if D + 2 * s - z > 0)
            for s in sorted({smin, smin + 1}):
                for m in (0.0, 0.3):
                    rec = {"family": "A", "D": D, "z": z, "s": s, "m": m, "meas": {}}
                    for L in SIZES[D]:
                        Gqk, Gpk = C.boson_kernels(D, L, z, m, s)
                        Gq, Gp = C.real_space(Gqk), C.real_space(Gpk)
                        a, b = Gq.flat[0], Gp.flat[0]
                        if np.sqrt(a * b) < 0.5 - 1e-9:
                            rec["meas"].setdefault("ERROR", []).append(f"nu<1/2 at L={L}")
                        for direction in (("axis",) if D == 1 else ("axis", "diag")):
                            rmax = L // 8
                            r, vq = C.along(Gq, D, direction, rmax)
                            _, vp = C.along(Gp, D, direction, rmax)
                            mi = np.array([C.boson_MI(a, b, c, d) for c, d in zip(vq, vp)])
                            rlo = max(3 * (s + 1), 6)
                            for q, v, sc in (("Gq", vq, a), ("Gp", vp, b), ("MI", mi, 1.0)):
                                fl = 1e-15 if q != "MI" else 1e-28
                                ex = C.extract(r, v, sc, rlo, floor_rel=fl)
                                rec["meas"].setdefault(f"{q}|{direction}", {})[str(L)] = ex
                    out.append(rec)
                    print(f"A D={D} z={z} s={s} m={m}: " + " ".join(
                        f"{k}:{_short(v)}" for k, v in rec["meas"].items() if k != "ERROR"), flush=True)
    return out


def fermion_runs():
    out = []
    for D in (1, 2, 3):
        for target in (0.1, 0.25, 0.4, 0.5):
            rec = {"family": "F", "D": D, "n_target": target, "meas": {}}
            for L in SIZES[D]:
                K_ = C.kgrid(D, L); eps = sum(-2 * np.cos(k) for k in K_)
                e = np.sort(eps.ravel())
                if target == 0.5:
                    mu = 0.0
                else:
                    j = int(target * e.size); mu = 0.5 * (e[j - 1] + e[j])
                f, n = C.fermion_occupation(D, L, mu)
                G = C.real_space(f)
                rec["n"] = n
                for direction in (("axis",) if D == 1 else ("axis", "diag")):
                    r, g = C.along(G, D, direction, L // 8)
                    mi = np.array([C.fermion_MI(n, x) for x in g])
                    win = max(8, int(np.ceil(6 / min(n, 1 - n) ** (1 / D))))
                    for q, v, sc, fl in (("G", g, n, 1e-15), ("MI", mi, 1.0, 1e-28)):
                        rec["meas"].setdefault(f"{q}|{direction}", {})[str(L)] = C.extract(r, v, sc, 6, fl, win)
            out.append(rec)
            print(f"F D={D} n={rec['n']:.3f}: " + " ".join(f"{k}:{_short(v)}" for k, v in rec["meas"].items()), flush=True)
    return out


def _short(v):
    s = []
    for L, ex in v.items():
        s.append(f"{ex['p']:.3f}" if ex.get("class") == "power" else ex.get("class", "?")[:5] + (f"({ex['p']:.2f})" if "p" in ex else ""))
    return "/".join(s)


def judge(rec, key):
    """Clean power law? Returns (class, p)."""
    d = rec["meas"][key]; Ls = sorted(d, key=int)
    e1, e2 = d[Ls[0]], d[Ls[1]]
    if e1.get("class") == e2.get("class") == "power":
        if abs(e1["p"] - e2["p"]) < 0.05 * abs(e2["p"]) + 0.05:
            return "power", e2["p"]
        return "size_dependent", e2["p"]
    if e2.get("class") in ("strictly_local", "fast") and e1.get("class") == e2.get("class"):
        return e2["class"], None
    if "power" in (e1.get("class"), e2.get("class")):
        return "size_unverified", e2.get("p")          # power law in one box only: not clean
    return e2.get("class", "?"), e2.get("p")


def main():
    res = HERE / "results"; res.mkdir(exist_ok=True)
    recs = boson_runs() + fermion_runs()
    table = []
    for rec in recs:
        for key in rec["meas"]:
            if key == "ERROR":
                continue
            q, direction = key.split("|")
            cls, p = judge(rec, key)
            if rec["family"] == "A":
                kp, why = K.boson(q, rec["D"], rec["z"], rec["s"], rec["m"], direction)
                params = {"D": rec["D"], "z": rec["z"], "s": rec["s"], "m": rec["m"]}
            else:
                kp, why = K.fermion(q, rec["D"], rec["n"], direction)
                params = {"D": rec["D"], "n": round(rec["n"], 4)}
            clean = cls in ("power", "fast", "strictly_local")
            if not clean:
                verdict = "UNCLEAN"
            elif isinstance(kp, str):
                verdict = "KNOWN" if cls == kp else "ANOMALY"
            elif kp is None:
                verdict = "NO_FORMULA" if cls == "power" else "UNCLEAN"
            else:
                verdict = ("KNOWN" if abs(p - kp) < 0.15 else "ANOMALY") if cls == "power" else ("UNCLEAN" if cls != "power" else "")
            table.append({"family": rec["family"], **params, "quantity": q, "direction": direction,
                          "class": cls, "p": p, "known": kp, "verdict": verdict, "basis": why})
    # an anomaly in one direction while the other direction matches the known law: likely an angular node
    idx = {}
    for t in table:
        idx[(t["family"], t.get("D"), t.get("z"), t.get("s"), t.get("m"), t.get("n"), t["quantity"], t["direction"])] = t
    for t in table:
        if t["verdict"] in ("ANOMALY", "UNCLEAN"):
            other = "diag" if t["direction"] == "axis" else "axis"
            o = idx.get((t["family"], t.get("D"), t.get("z"), t.get("s"), t.get("m"), t.get("n"), t["quantity"], other))
            if o and o["verdict"] == "KNOWN" and not isinstance(o["known"], str):
                t["verdict"] += "_DIRECTIONAL"
    # relation search over clean massless boson exponents, per quantity and direction
    rels = {}
    for q in ("Gq", "Gp", "MI"):
        for direction in ("axis", "diag"):
            pts = [({"D": t["D"], "z": t["z"], "s": t["s"]}, t["p"]) for t in table
                   if t["family"] == "A" and t["m"] == 0 and t["quantity"] == q and t["direction"] == direction and t["class"] == "power"]
            if len(pts) >= 4:
                found = C.relation_search(pts, ["D", "z", "s"], min_frac=0.75)
                best = found[0] if found else None
                rels[f"A:{q}|{direction}"] = {"n_points": len(pts), "best": best and C.fmt_rel(best),
                                               "inlier_frac": best and best["inlier_frac"],
                                               "outliers": best and [pts[i] for i in best["outliers"]]}
    for q in ("G", "MI"):
        for direction in ("axis", "diag"):
            pts = [({"D": t["D"]}, t["p"]) for t in table if t["family"] == "F" and abs(t["n"] - 0.5) > 1e-6
                   and t["quantity"] == q and t["direction"] == direction and t["class"] == "power"]
            if len(pts) >= 4:
                found = C.relation_search(pts, ["D"], min_frac=0.75)
                best = found[0] if found else None
                rels[f"F:{q}|{direction}"] = {"n_points": len(pts), "best": best and C.fmt_rel(best),
                                               "inlier_frac": best and best["inlier_frac"],
                                               "outliers": best and [pts[i] for i in best["outliers"]]}
    summary = {}
    for t in table:
        summary[t["verdict"]] = summary.get(t["verdict"], 0) + 1
    (res / "v0.json").write_text(json.dumps({"records": recs, "table": table, "relations": rels, "summary": summary}, indent=1, default=float))
    print("\nRELATIONS"); [print(" ", k, v) for k, v in rels.items()]
    print("SUMMARY", summary)
    print("ANOMALIES / NO_FORMULA / UNCLEAN:")
    for t in table:
        if t["verdict"] in ("ANOMALY", "NO_FORMULA", "UNCLEAN"):
            print("  ", {k: t[k] for k in t if k != "basis"})


if __name__ == "__main__":
    main()
