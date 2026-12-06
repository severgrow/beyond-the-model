"""EXP-003  Assumption Atlas v0.1 - which assumptions sit underneath the
famous contradictions of physics, and what is the cheapest set to give up?

Each entry of atlas.json says: 'these assumptions cannot all be true
together' (given quantum predictions / observations).  To escape an entry you
must drop at least one of its assumptions.  A set of assumptions that escapes
EVERY entry at once is called a hitting set; we list the smallest ones.

Run:  python experiments/exp003_assumption_atlas/analyse.py
"""
import itertools
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
atlas = json.loads((HERE / "atlas.json").read_text())
fams = atlas["families"]
results = atlas["results"]
sets = {r["id"]: frozenset(a[0] for a in r["assumptions"]) for r in results}
domain = {r["id"]: ("foundations" if "foundations" in r["domain"] else "gravity") for r in results}


def minimal_hitting_sets(sets, allowed):
    allowed = sorted(allowed)
    for k in range(1, len(allowed) + 1):
        found = [c for c in itertools.combinations(allowed, k)
                 if all(s & set(c) for s in sets.values())]
        if found:
            return k, found
    return None, []


out = {"n_results": len(results), "n_families": len(fams)}

# 1. how often does each family appear, and in which domains?
freq = Counter(f for s in sets.values() for f in s)
by_dom = {f: sorted({domain[i] for i, s in sets.items() if f in s}) for f in fams}
out["frequency"] = [{"family": f, "kind": fams[f]["kind"], "appears_in": freq[f],
                     "domains": by_dom[f], "results": sorted(i for i, s in sets.items() if f in s)}
                    for f in sorted(fams, key=lambda f: -freq[f])]

# 2. smallest sets of assumptions whose rejection escapes everything
k, hs = minimal_hitting_sets(sets, fams)
out["minimal_hitting_sets_all"] = {"size": k, "sets": [list(h) for h in hs]}

# 3. same, but only allowed to give up 'principles' (not the speculative proposals)
principles = [f for f in fams if fams[f]["kind"] == "principle"]
k2, hs2 = minimal_hitting_sets(sets, principles)
out["minimal_hitting_sets_principles_only"] = {"size": k2, "sets": [list(h) for h in hs2]}

# 4. the price of keeping each principle: smallest escape if X may NOT be dropped
price = {}
for f in fams:
    kk, hh = minimal_hitting_sets(sets, [g for g in fams if g != f])
    price[f] = {"size_without_dropping_it": kk, "n_solutions": len(hh)}
out["price_of_keeping"] = price

# 5. greedy coverage: how many contradictions does each single family dissolve?
out["single_family_coverage"] = {f: freq[f] for f in sorted(fams, key=lambda f: -freq[f])}
pairs = Counter()
for a, b in itertools.combinations(sorted(fams), 2):
    pairs[(a, b)] = sum(1 for s in sets.values() if a in s or b in s)
out["best_pairs"] = [{"pair": list(p), "dissolves": n} for p, n in pairs.most_common(5)]

# 6. sensitivity: drop each contested encoding choice and recompute the size
sens = {}
alt = dict(sets); alt["firewall"] = sets["firewall"] - {"ABS"}
sens["firewall without the implicit ABS assumption"] = minimal_hitting_sets(alt, fams)[0]
alt = dict(sets); alt["pbr"] = sets["pbr"] - {"LOC"}
sens["PBR preparation-independence not counted as LOC"] = minimal_hitting_sets(alt, fams)[0]
alt = dict(sets); alt["bell"] = sets["bell"] | {"REAL"}
sens["Bell with REAL allowed as an escape"] = minimal_hitting_sets(alt, fams)[0]
loc_as_eft = {i: frozenset("LOCAL_PARTS" if f in ("LOC", "EFT") else f for f in s) for i, s in sets.items()}
kk, hh = minimal_hitting_sets(loc_as_eft, set().union(*loc_as_eft.values()))
sens["LOC and EFT merged into one family 'the world is made of independent local parts'"] = {
    "size": kk, "sets": [list(h) for h in hh],
    "merged_family_appears_in": sum(1 for s in loc_as_eft.values() if "LOCAL_PARTS" in s)}
out["sensitivity"] = sens

(HERE / "results").mkdir(exist_ok=True)
(HERE / "results" / "results.json").write_text(json.dumps(out, indent=1))

print(f"{len(results)} results, {len(fams)} assumption families\n")
print("How many of the contradictions involve each assumption:")
for row in out["frequency"]:
    print(f"  {row['family']:9s} {row['appears_in']:2d}  {'+'.join(row['domains']):22s} [{row['kind']}]")
print(f"\nSmallest escape from everything: give up {k} families; {len(hs)} ways:")
for h in hs:
    print("   ", ", ".join(h))
print(f"\nPrinciples only: {k2} families; {len(hs2)} ways:")
for h in hs2:
    print("   ", ", ".join(h))
print("\nBest pairs:", out["best_pairs"])
print("\nPrice of keeping each family (min size if it may not be dropped):")
print("  ", {f: v["size_without_dropping_it"] for f, v in price.items()})
print("\nSensitivity:", json.dumps(sens, indent=1))
