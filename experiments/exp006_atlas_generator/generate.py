"""EXP-006  Assumption Atlas as a generator.

The atlas (EXP-003) lists 14 contradictions, each a set of assumptions that cannot all
hold. An ESCAPE ROUTE is a set of assumptions whose abandonment dissolves all 14 at once
(a hitting set); it is MINIMAL if no smaller subset also works. This script

  1. enumerates every minimal escape route of size <= k_min + 1;
  2. maps 25 research programmes (programmes.json) onto the assumptions they drop;
  3. for each route, finds whether a single programme, or a pair of programmes (one about
     quantum foundations, one about gravity), already drops everything in it;
  4. flags the routes that no programme and no pair occupies, and how far each is
     from the nearest occupant.

Caveat in one line: garbage in, garbage out. Both encodings are judgement calls by the
lead AI, written down so that a specialist can correct them.

Run:  python experiments/exp006_atlas_generator/generate.py
"""
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
atlas = json.loads((HERE.parent / "exp003_assumption_atlas" / "atlas.json").read_text())
progs = json.loads((HERE / "programmes.json").read_text())["programmes"]
fams = list(atlas["families"])
kind = {f: atlas["families"][f]["kind"] for f in fams}
sets = {r["id"]: frozenset(a[0] for a in r["assumptions"]) for r in atlas["results"]}
dom = {r["id"]: ("F" if "foundations" in r["domain"] else "G") for r in atlas["results"]}

# Assumptions with a DIRECT experimental price if dropped (not a judgement of plausibility,
# just: which ones observations already pin down hard).
EMPIRICAL_PRICE = {
    "LOR": "Lorentz violation bounded beyond the Planck scale for linear effects (LHAASO 2024, Fermi).",
    "GRIR": "GR passes every test from mm to cosmological scales; dropping it must hide from all of them.",
    "FREE": "Not excluded by experiment, but makes most of science's inferences suspect; widely regarded as costly.",
}


def hits(H):
    return all(s & H for s in sets.values())


def minimal_routes(max_extra=1):
    out, kmin = [], None
    for k in range(1, len(fams) + 1):
        for c in itertools.combinations(fams, k):
            H = frozenset(c)
            if hits(H) and not any(hits(H - {x}) for x in H):
                out.append(H)
        if out and kmin is None:
            kmin = k
        if kmin is not None and k >= kmin + max_extra:
            break
    return kmin, out


def coverage(drops, scope):
    esc, unsolved, silent = [], [], []
    for rid, s in sets.items():
        if s & drops:
            esc.append(rid)
        elif scope == "B" or scope == dom[rid]:
            unsolved.append(rid)
        else:
            silent.append(rid)
    return esc, unsolved, silent


def robustness(routes, scope, trials=2000, flip=0.1, seed=11):
    """Re-encode every programme with random errors (each family's drop/keep status flipped
    with probability `flip`) and recount. How much of the picture survives sloppy encoding?"""
    import random
    rnd = random.Random(seed)
    base = {p["id"]: set(p["drops"]) for p in progs}
    unocc = {frozenset(H): 0 for H in routes}
    any_single_all = 0
    for _ in range(trials):
        P = {k: frozenset(f for f in fams if (f in v) != (rnd.random() < flip)) for k, v in base.items()}
        if any(all(s & D for s in sets.values()) for D in P.values()):
            any_single_all += 1
        occ = list(P.values()) + [P[a] | P[b] for a in P for b in P
                                  if scope[a] in ("F", "B") and scope[b] in ("G", "B") and a != b]
        for H in unocc:
            if not any(H <= D for D in occ):
                unocc[H] += 1
    return {"trials": trials, "flip_probability": flip,
            "frac_trials_some_single_programme_escapes_all": any_single_all / trials,
            "frac_trials_route_unoccupied": {"+".join(sorted(H)): c / trials for H, c in unocc.items()}}


def main():
    kmin, routes = minimal_routes(1)
    P = {p["id"]: frozenset(p["drops"]) for p in progs}
    scope = {p["id"]: p["scope"] for p in progs}
    unknown = sorted({f for p in progs for f in p["drops"]} - set(fams))
    assert not unknown, unknown

    # programmes on their own
    prog_out = []
    for p in progs:
        esc, uns, sil = coverage(P[p["id"]], p["scope"])
        prog_out.append({"id": p["id"], "scope": p["scope"], "escapes": len(esc), "unsolved_in_scope": uns,
                         "silent": len(sil), "escapes_all": len(esc) == len(sets)})

    # candidate occupants: single programmes, and foundations x gravity pairs
    occupants = {(a,): P[a] for a in P}
    for a, b_ in itertools.product(P, P):
        if scope[a] in ("F", "B") and scope[b_] in ("G", "B") and a != b_ and (b_, a) not in occupants:
            occupants[(a, b_)] = P[a] | P[b_]

    route_out = []
    for H in sorted(routes, key=lambda h: (len(h), sorted(h))):
        singles = [k[0] for k, D in occupants.items() if len(k) == 1 and H <= D]
        pairs = [list(k) for k, D in occupants.items() if len(k) == 2 and H <= D]
        dist = min(len(H - D) for D in occupants.values())
        nearest = sorted({" + ".join(k) for k, D in occupants.items() if len(H - D) == dist})
        missing = sorted({x for k, D in occupants.items() if len(H - D) == dist for x in H - D})
        route_out.append({"route": sorted(H), "size": len(H),
                          "principles_only": all(kind[f] == "principle" for f in H),
                          "occupied_by_single": singles, "occupied_by_pairs": len(pairs),
                          "example_pairs": pairs[:5], "distance_to_nearest": dist,
                          "nearest_occupants": nearest[:8], "n_nearest": len(nearest),
                          "assumptions_nobody_drops_here": missing,
                          "empirical_price": {f: EMPIRICAL_PRICE[f] for f in H if f in EMPIRICAL_PRICE}})

    # how often each family appears across the minimal routes, and across programmes
    fam_in_routes = {f: sum(f in r["route"] for r in route_out) for f in fams}
    fam_in_progs = {f: sum(f in P[p] for p in P) for f in fams}
    out = {"k_min": kmin, "n_routes_size_kmin": sum(r["size"] == kmin for r in route_out),
           "n_routes_size_kmin_plus_1": sum(r["size"] == kmin + 1 for r in route_out),
           "n_unoccupied": sum(r["distance_to_nearest"] > 0 for r in route_out),
           "family_frequency_in_routes": fam_in_routes, "family_dropped_by_n_programmes": fam_in_progs,
           "programmes": prog_out, "routes": route_out}
    out["robustness"] = robustness(routes, scope)
    (HERE / "results" / "results.json").write_text(json.dumps(out, indent=1))

    print(f"Minimal escape routes: {out['n_routes_size_kmin']} of size {kmin}, "
          f"{out['n_routes_size_kmin_plus_1']} of size {kmin + 1}. Unoccupied: {out['n_unoccupied']}.")
    print("\nProgrammes that escape ALL 14 on their own:", [p["id"] for p in prog_out if p["escapes_all"]] or "none")
    print("\nProgrammes with contradictions IN THEIR OWN SCOPE left standing:")
    for p in prog_out:
        if p["unsolved_in_scope"]:
            print(f"  {p['id']:18s} {p['unsolved_in_scope']}")
    print("\nFamily: in how many minimal routes / dropped by how many programmes")
    for f in sorted(fams, key=lambda f: -fam_in_routes[f]):
        print(f"  {f:9s} {fam_in_routes[f]:3d} / {fam_in_progs[f]:2d}")
    rb = out["robustness"]
    print(f"\nRobustness ({rb['trials']} random re-encodings, each entry flipped with p={rb['flip_probability']}):")
    print(f"  some single programme escapes all 14 in {rb['frac_trials_some_single_programme_escapes_all']:.1%} of trials")
    for k, v in rb["frac_trials_route_unoccupied"].items():
        print(f"  {k:38s} unoccupied in {v:.1%}")
    print("\nRoutes, with nearest occupants:")
    for r in route_out:
        occ = (f"single {r['occupied_by_single']}" if r["occupied_by_single"]
               else f"{r['occupied_by_pairs']} pairs, e.g. {r['example_pairs'][:2]}" if r["occupied_by_pairs"]
               else f"UNOCCUPIED (missing {r['assumptions_nobody_drops_here']} from {r['n_nearest']} near occupants, e.g. {r['nearest_occupants'][:3]})")
        print(f"  {'+'.join(r['route']):38s} {occ}")


if __name__ == "__main__":
    main()
