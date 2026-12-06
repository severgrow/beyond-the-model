# HYPOTHESES

Original ideas of this project and where each stands. A hypothesis is only listed if it says something that could turn out false.

**Status words:** *untested*, *supported (pilot)* = passed a first test on a simplified system, *not supported*, *rejected*, *retired*. Nothing here is "confirmed": no result has been independently checked.

| ID | Hypothesis in one line | Status |
|---|---|---|
| H-001 | The layout and dimension of space can be read from the entanglement pattern of low-energy or thermal states, and from nothing else. | Supported (pilot). Not original. |
| H-002a | In ordinary local matter, entanglement-defined space does **not** respond to a disturbance like gravity. | Supported (pilot). Expected by theory. |
| H-002b | A gravity-like (slow, 1/r, non-oscillating) response appears only when the system contains a long-range constraint of the kind found in gauge theories. | First step supported (EXP-004): an *imposed* long-range field is registered. Whether a system can *generate* one is untested. **Top priority.** |
| H-003 | Most of the standing contradictions of fundamental physics share one root: the assumption of independent local parts. | Suggestive only; depends on our encoding. |
| H-004 | A randomly fluctuating cosmological constant fits the 2025 dark-energy measurements at least as well as a constant one. | Untested. |
| H-005 | The famous numerical coincidences among particle masses are not statistically surprising once every comparable formula is counted. | Untested. |
| H-006 | No regular-lattice computational model gives exact relativity for several particle types without fine-tuning. | Untested (expected true from existing theory). |

---

## H-001. Space is readable from entanglement

**Statement.** For low-energy and thermal states of systems with local interactions, the table of pairwise mutual information determines which sites are neighbours and the dimension of the space; for typical random states it does not.

**Supports it.** EXP-001: exact neighbour recovery in 1D, 2D, 3D at 4096 sites; correct dimension in 1D and 2D; 3D estimate converging toward 3 with size; total failure for random states, as predicted.

**Counts against it / limits.** Partial failure of our neighbour rule when correlations extend over several sites. Only non-interacting particles tested. A published objection notes that some entangled states give nonsensical distances (Franzmann et al. 2023).

**Could be falsified by.** An interacting local system whose ground-state mutual information fails to reveal its neighbour structure.

**Originality.** None claimed; due to Cao, Carroll & Michalakis (2017) and others. We extend the scale and add controls.

## H-002. The gravitating ingredient

**Background.** In Einstein's theory, energy changes the geometry around it and the change fades like 1/r. Theorems say ordinary local matter cannot produce gravity (Weinberg & Witten 1980; Marolf 2015).

**H-002a (baseline).** In local, unconstrained matter, the response of entanglement distances to a point disturbance is short-range (exponentially screened with an energy gap; a steep oscillating power law without one).
*Status:* supported by EXP-002 (r^-3 without a gap; far steeper with one).

**H-002b (the real claim).** The response becomes long-range and gravity-like only if the system includes a field tied to its sources by a constraint (a "Gauss law": the field far away is fixed by what is inside, as with electric charge), coupled in the same way to all matter.

*Why we think so.* In electromagnetism the 1/r field of a charge is not a ripple that travels out; it is forced by a constraint. Gravity has the same structure (Donnelly & Giddings 2016). A system without such a constraint has no way to make a disturbance felt far away without paying energy.

*What would have to be true.* (i) The constraint field reaches far (is not confined or screened). (ii) Matter's local entanglement depends on the local value of that field. (iii) The effect has one sign, so it does not cancel.

*Specific predictions to test next (written before running EXP-004):*
1. Matter placed in a fixed external potential that itself falls as 1/r, with no feedback: for matter with an energy gap, entanglement distances respond to the *slope* of the potential, giving a fall-off close to r^-2; for gapless matter they respond to the potential itself, giving close to r^-1.
2. When matter is allowed to react back on the field, mobile matter of both charges screens it and the response becomes short-range again. A lasting 1/r response therefore needs "charge" of a single sign, which is exactly what distinguishes gravity from electricity.

These are quick analytic expectations by the lead AI, not established results. They may be wrong; that is the point of testing them.

*Scorecard after EXP-004 (2026-12-06).* Prediction 1: the gapped half held (97.9% of the response explained by the slope of the potential); the gapless half held at generic density (79% explained by the potential itself; shell averages proportional to it with correlation 0.9998) and **failed at exactly half filling**, where a particle-hole symmetry cancels the leading effect. The lead AI had not thought of that symmetry when the prediction was first written; it was noticed and recorded after the prediction was committed but before the experiment ran. Prediction 2 is untested (EXP-005).

*Counts against it.* Pretko (2017) found that a lattice model with gravity-like constraints gives attraction that is generically short-range. Cao et al. (2024) argue a different ingredient (a specific non-classical resource in error-correcting codes) is what gravitational response needs. Sahay, Lukin & Cotler (2024) obtained gravity-like forces from an extra emergent dimension, with no explicit constraint.

*Could be falsified by.* A constrained system with unscreened single-sign charge showing only short-range response; or an unconstrained system showing a clean 1/r response.

*Originality.* The ingredients are each in the literature. The controlled comparison was not found (search confidence about 60%).

## H-003. One root under many contradictions

**Statement.** In any reasonable shared encoding of the major no-go results of quantum foundations and quantum gravity, locality-type assumptions occur in a majority of them.

**Supports it.** EXP-003 v0.1: 10 of 14; stable under three encoding changes.

**Counts against it / limits.** Our encoding, our selection of results; no expert review. "Reasonable encoding" is doing a lot of work.

**Could be falsified by.** An expert-reviewed encoding in which no assumption family exceeds, say, a third of the entries.

## H-004, H-005, H-006

Stated in the table; developed in `reports/001_landscape_assessment.md` (Directions 2, 4, 5). Each will get a full entry when work on it begins.

---

## Rejected or retired

*(none yet; rejected hypotheses will be kept here with the evidence against them)*

One near-miss worth recording: before running EXP-002 we considered it possible, though unlikely, that the entanglement geometry of gapless matter would show a slow fall-off resembling gravity. It does not (r^-3, oscillating). The naive idea "entanglement geometry automatically gravitates" is therefore **not supported** in the systems tested.
