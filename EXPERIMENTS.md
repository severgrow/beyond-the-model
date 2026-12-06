# EXPERIMENTS

Computational experiments, with assumptions, methods, parameters, results and limitations. Negative and null results are kept. Nothing here has been independently reviewed yet.

**To reproduce everything:** `pip install -r requirements.txt`, then run the `run.py` / `analyse.py` and `figures.py` scripts named below from the repository root. Random seeds are fixed in the scripts. Software used: Python 3.13, numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2. Total run time is about 15 minutes on a 4-core machine.

| ID | Question | Outcome | Status |
|---|---|---|---|
| EXP-001 | Can the layout and dimension of space be recovered from entanglement alone? | Yes for low-energy and thermal states of local systems; no for random states. | Done (pilot). Reproduces known ideas at larger scale. |
| EXP-002 | Does that "entanglement space" react to a disturbance the way gravity would? | No. The reaction dies away far faster than gravity's 1/r. | Done (pilot). Negative result, as theory expected. |
| EXP-003 | Which assumptions lie under the famous contradictions of physics? | Locality-type assumptions are involved in 10 of 14. | v0.1; encoding not yet expert-reviewed. |
| EXP-004 | If a long-range (1/r) field is imposed from outside, do entanglement distances follow it? | Yes in gapless matter at generic density; only its slope registers in gapped matter; nothing at a special symmetric density. | Done (pilot). Two predictions held, one failed as a late refinement anticipated. |

---

## EXP-001. Space from entanglement

**Code:** `experiments/exp001_space_from_entanglement/` (`run.py`, `figures.py`; shared tools in `experiments/common/`). **Date:** 2026-12-06.

### The idea in plain words

Imagine thousands of quantum particles sitting on the points of a grid, in their lowest-energy state. Now erase the grid: shuffle the labels of all the points so nobody knows which point was next to which. All we keep is one table of numbers saying, for every pair of points, how strongly they are entangled (their *mutual information*: how much knowing one tells you about the other).

Question: from that table alone, can a "blind analyst" work out who was next to whom, and whether the points lived on a line, a sheet or a solid block?

This is a test of the idea that **space is not a container that things sit in, but a summary of how strongly things are entangled** (Van Raamsdonk 2010; Cao, Carroll & Michalakis 2017).

### Method

- **System.** Non-interacting fermions hopping between neighbouring sites, with an alternating on-site energy `m` that opens an energy gap. 4096 sites arranged as a 1D ring, a 64x64 2D torus, or a 16x16x16 3D torus. Such states can be handled exactly through their correlation matrix (Peschel 2003), which is why thousands of sites are feasible.
- **Data given to the analyst.** Only the 4096 x 4096 matrix of pairwise mutual information, with site labels randomly permuted.
- **Neighbour rule ("gap rule", no tunable parameter).** Sort all pairs from most to least entangled and cut at the largest multiplicative drop (searching only cuts that give between 2 and 20 neighbours per site on average).
- **Dimension estimators.** (a) *Ball growth*: starting from a site, count how many sites can be reached within r steps; in d dimensions this grows like r^d. (b) *Spectral dimension*: how quickly a random walker's chance of being back at its start falls with time (the same quantity used in several quantum-gravity approaches). (c) A check of whether growth is a power law (finite dimension) or exponential (no finite dimension).
- **Scoring.** After the analysis, labels are un-shuffled and the analyst's neighbour list is compared with the true grid.
- **Controls.** A network with no geometry (random 6-regular graph); a random highly excited energy eigenstate of the same 3D Hamiltonian; a completely random state; hot thermal states.

### Results

| State | Neighbours found / correct | Ball-growth dimension | Spectral dimension | Growth law |
|---|---|---|---|---|
| 1D ring, ground state (m = 1.0 and 0.3) | 100% / 100% | 1.00 | 0.99 | power law |
| 2D torus, ground state (m = 1.0 and 0.3) | 100% / 100% | 1.91 | 2.01 | power law |
| 3D torus, ground state, m = 1.0 | 100% / 100% | 2.69 | 3.13 | power law |
| 3D torus, ground state, m = 0.3 | 100% found, but only 43% of chosen links were true neighbours | 2.87 | 4.38 (unreliable) | power law |
| 3D torus, thermal state, T = 1 and T = 10 | 100% / 100% | 2.69 | 3.13 | power law |
| Random network (no geometry), ground state | 100% / 100% | (5.2) | (4.3) | **exponential** |
| 3D torus, random excited eigenstate | 0% | none | none | no neighbour signal |
| Completely random state | not applicable | none | none | no neighbour signal |

Figures: `results/fig1_mi_rank.png` (the neighbour signal), `results/fig2_ball_growth.png` (dimension from counting), `results/fig3_redrawn_map.png` (a 32x32 sheet redrawn from shuffled data; all 1984 links recovered with no false links; positions correct to 1.4 lattice spacings on average).

**Reading the results.**

1. For low-energy states of systems with local interactions, the entanglement table contains the complete wiring diagram of space. The analyst recovered every neighbour relation exactly in 1D, 2D and (for the larger gap) 3D.
2. The dimension comes out right in 1D and 2D. In 3D the ball-growth estimate is low (2.69) because a 16x16x16 box is small: the count runs into the edge of the box before settling. The estimate rises steadily with box size (2.33, 2.57, 2.69 for side 8, 12, 16) and a straight-line extrapolation gives 3.05 for an infinite box. That extrapolation rests on only three points and should be treated as suggestive.
3. **Space is a property of the state, not of the particles.** Same particles, same laws, but a random high-energy state or a random state: the neighbour signal vanishes completely (Figure 1) and no geometry can be recovered.
4. It is not specifically about the *ground* state: hot thermal states still encode the geometry.
5. The method does not hallucinate geometry: for a network with no dimension, it correctly recovers the network and reports exponential growth.

### Failures and limitations (kept on record)

- **Partial failure of the neighbour rule in 3D with a small gap (m = 0.3).** The rule grouped the 8 body-diagonal sites with the 6 true neighbours, because they are almost as strongly entangled. The resulting network is still three-dimensional and still local, but it is not the original grid, and the spectral-dimension estimate on it (4.38) is wrong because the network becomes too compact for that estimator at this size. Using a fixed 4 nearest partners instead gives 3.00. Lesson: "who is my neighbour" becomes ambiguous when correlations extend over several sites, and estimators need larger systems there.
- Only non-interacting fermions were tested. Interacting systems need different numerical methods.
- Only a simple grid-like geometry was tested; no curved or irregular space yet.
- Perfectly gapless (critical) states were not tested in this experiment.
- The redrawn 2D map is visibly pin-cushion distorted. This is a known artefact of converting step-counts along a grid into straight-line positions, not a property of the quantum state.
- Label shuffling does not affect any of the estimators (they do not use labels); it is done so that no information can leak by accident.

### How new is this?

Not new in concept. Recovering geometry from mutual information was proposed and demonstrated on about 100 sites by Cao, Carroll & Michalakis (2017), and several related reconstructions exist (see `SOURCES.md` section 2). Our literature search did not find a label-blind dimension measurement at thousands of sites in two and three dimensions, but we regard this experiment as **building and validating an instrument**, not as a discovery.

---

## EXP-002. Does entanglement space gravitate?

**Code:** `experiments/exp002_does_entanglement_space_gravitate/`. **Date:** 2026-12-06.

### The idea in plain words

In Einstein's theory, space is not a fixed stage. Put a lump of energy somewhere and distances around it change, and the change fades slowly with distance: in three dimensions like 1/r. That slow fade *is* Newton's law of gravity.

EXP-001 showed that entanglement can define a space. So: if we disturb the quantum state at one point, does the entanglement-defined space change around it the way gravity would?

### Method

- 3D torus of 20x20x20 = 8000 sites, same fermion model. Three cases: large gap (m = 1.0), small gap (m = 0.3), no gap (m = 0, with boundary conditions chosen to avoid an ambiguous ground state).
- Disturbance: an extra energy V on a single site (V = 1.0, and V = 0.1 to check the response is proportional).
- Define the entanglement length of each nearest-neighbour link as d = -ln(mutual information). Measure the change in d for every link, with and without the disturbance, and average over links at the same distance r from the disturbed site.
- Compare the fall-off between r = 2.5 and r = 8.5 lattice spacings (seven distance bins) with three candidate laws: 1/r (gravity-like), a steeper power law, an exponential.

**Expectation written down before running** (in the script header): gravity-like behaviour was *not* expected. Theory says free particles should show an exponentially screened response when there is an energy gap, and a steep oscillating power law without one.

### Results

| Case | Fall-off between r = 2.5 and r = 8.5 | Best power law | Verdict |
|---|---|---|---|
| Gravity-like 1/r would give | factor 3.4 | r^-1 | |
| Large gap (m = 1.0) | factor 2000 | about r^-6 (equally well fitted by an exponential with length 0.8) | not gravity-like |
| Small gap (m = 0.3) | factor 120 | about r^-3.8 | not gravity-like |
| No gap (m = 0) | factor 37 | r^-2.97 | not gravity-like |

Figure: `results/fig1_response.png`.

- In every case the response falls far faster than 1/r. A pure 1/r law misfits by a typical factor of 2 to 8 per point.
- Without a gap, the exponent is -2.97, matching the textbook r^-3 "Friedel" response of a 3D Fermi gas to an impurity.
- The change is not a uniform stretch. At a given distance some links lengthen while others shorten, and the average over a shell changes sign as distance grows. Gravity does not do that.
- Results are the same for the weak and strong disturbance (exponents agree within 0.15), so this is the proportional-response regime.

**Conclusion.** In these simple matter models, entanglement gives you *space* but not *gravity*. A disturbance leaves a short-range dent that heals within a few sites.

### Limitations

- The range of distances (2.5 to 8.5 sites) is short. It is enough to reject 1/r decisively but **not** enough to tell a steep power law from an exponential in the gapped cases.
- A site-energy disturbance is one particular stand-in for "a lump of energy". Other choices (a moving excitation, a different operator) were not tested.
- "Distance = -ln(mutual information)" is one definition among several.
- The comparison target (a 1/r change in link lengths) corresponds to a specific way of writing the Newtonian limit of general relativity; a more careful invariant comparison (for example via curvature) is future work.

### How new is this, and why run an experiment whose answer was expected?

The physics of the response (screening, Friedel oscillations) is textbook. Cao, Carroll & Michalakis argued analytically that the response is local. Our literature search found no numerical test of this specific question in a non-holographic system (the searcher's confidence that none exists: about 65 to 70%). We ran it because (i) it converts "everyone expects" into a measured number with code anyone can rerun, and (ii) it is the **baseline** for the real question, which is now sharply posed: *what must be added to a quantum system so that its entanglement space does respond like gravity?* See hypothesis H-002.

---

## EXP-003. Assumption Atlas v0.1

**Code and data:** `experiments/exp003_assumption_atlas/` (`atlas.json`, `analyse.py`). **Date:** 2026-12-06.

### The idea in plain words

Many of the deepest results in physics are "no-go" results: they show that a handful of reasonable-sounding assumptions cannot all be true together. Each field has its own list. We put 14 of them, from quantum foundations and from quantum gravity, into one table with a shared vocabulary of 17 assumption "families", and asked a computer:

1. Which assumptions appear most often?
2. What is the smallest set of assumptions that, if given up, would dissolve *all* the contradictions at once?

### Results

- **Most frequent assumption: locality / separability** (7 of 14, in both fields). Next: absolute facts (4), universal quantum theory (4), local counting of degrees of freedom (4).
- Locality plus local counting together touch **10 of 14**.
- **Smallest escape from everything: five families.** There are four such sets. All contain locality, local counting and "pre-existing definite properties"; they differ in whether "absolute facts" or "universal quantum theory" goes, and whether "spacetime as a fixed stage" or "exact background independence" goes.
- If locality must be kept, at least six families must go; if local counting must be kept, at least seven.
- **Sensitivity.** Three disputable encoding choices were reversed one at a time; the minimum stayed at five each time. If locality and local counting are treated as one assumption ("the world is made of independent local parts"), the minimum drops to four.

### Limitations (serious)

- **The encoding is ours.** Deciding that "locality" in Bell's theorem and "local field theory outside the horizon" in the firewall argument are the same assumption is a judgement. Specialists spend whole papers on such questions. Every judgement is visible in `atlas.json`, but none has been reviewed by an expert.
- 14 results is a small sample, and we chose them.
- One entry (that the firewall argument implicitly assumes observers' viewpoints can be combined) rests on the abstract of a 2025 paper we have not yet studied in full.
- A minimum-size answer treats all assumptions as equally costly to give up, which they are not.
- The headline is not a new idea; many physicists already suspect locality is not fundamental. A link between observer paradoxes and black-hole paradoxes is already published (Hausmann & Renner 2025). What our search did not find elsewhere is a single machine-readable cross-field table with this kind of computed analysis.

### Why it matters for the project

It gives a transparent, checkable reason for the choice of first research direction: the assumption most entangled with physics' contradictions is that the world is made of independent parts located in space, so we test directly what you get when space is *derived from* entanglement instead of assumed.

---

## EXP-004. Imprinting a long-range field

**Code:** `experiments/exp004_imprinting_a_long_range_field/`. **Date:** 2026-12-06.

### The idea in plain words

EXP-002 found that a point disturbance leaves only a local dent in entanglement space. There are two possible reasons. Either entanglement distances are simply unable to register anything long-range, or they could, but plain matter never *produces* a long-range influence. This experiment separates the two.

We impose, from outside, a potential (an energy landscape felt by every particle) of exactly the shape a point source produces under Newton's law of gravity or Coulomb's law of electricity: the solution of the "Poisson equation", which falls off as 1/r. Then we ask whether the entanglement length of each link changes in step with that potential.

This is the easy half of the gravity question. Nothing here makes the matter generate the field; we hand it over ready-made.

### Predictions recorded before the run

In `HYPOTHESES.md` and `NEXT_STEPS.md` as committed before the code existed (commit `c922765`):

- **P1.** In matter with an energy gap, the response follows the *slope* of the potential (how fast it changes from site to site), not the potential itself.
- **P2.** In gapless matter, the response follows the potential itself.

Added in the script header after that commit but before the first run:

- **P2'.** At exactly half filling (as many particles as empty places) a symmetry between particles and holes may cancel the leading response, so P2 may fail there. A second gapless case near quarter filling was therefore added.

### Method

- 20x20x20 torus, same fermion model. Potential: the exact solution of the lattice Poisson equation for a unit point source on the torus, multiplied by a strength q (q = 1.0 and 0.2).
- Three kinds of matter: gapped (m = 1.0) at half filling; gapless at half filling; gapless at 26.2% filling (the closed shell nearest one quarter, so the state is unambiguous).
- For every link at least 2 sites from the source, compare the change in entanglement distance with (a) the potential at the link, (b) the step in potential across the link. "R-squared" is the fraction of the link-to-link variation explained (1 = perfect, 0 = none).
- Because the box is periodic, the potential in it is not a clean 1/r (it flattens and changes sign near the far side). So we test the link-by-link relationship with the potential, which does not depend on the box, instead of fitting a power law.

### Results

| Matter | Response grows in proportion to field strength? | Explained by the potential itself | Explained by the step in potential | Prediction |
|---|---|---|---|---|
| Gapped, half filled | Yes (5.0x for 5x field) | 0.5% | **97.9%** | P1 held |
| Gapless, half filled | **No**: grows as the square (24.8x for 5x field) and is about 25 times weaker | 0.0% | 28% | P2 failed, as P2' anticipated |
| Gapless, quarter filled | Yes (5.0x for 5x field) | **79%** | 1% | P2 held |

For the quarter-filled case, averaging over all links at each distance, the change in entanglement distance equals 0.17 times the potential at every distance from 2.5 to 9.5 sites, including the place where the potential changes sign (correlation 0.9998; figure `results/fig1_follows_potential.png`). The proportionality factor drifts from 0.17 to 0.15 over most of that range.

**Reading the results.**

1. **Entanglement distances can carry a long-range, single-signed, 1/r-type profile.** When the field is there, compressible matter (gapless, generic density) registers it faithfully: each link stretches in proportion to the local potential.
2. So the short-range result of EXP-002 was not a limitation of entanglement as a carrier of geometry. It was that plain matter does not *generate* a long-range field. The open problem is now confined to the generating side.
3. Matter with an energy gap is "stiff": it ignores the potential itself and feels only its slope, and the effect has opposite signs on different links, averaging to nearly zero.
4. At the special symmetric density the first-order effect cancels exactly (response proportional to the square of the field), confirming the symmetry argument.

### Limitations

- **The field was imposed, not emergent.** This is the central caveat. Nothing here shows gravity arising from entanglement.
- To a condensed-matter physicist the positive result is unsurprising: it says local entanglement depends on local particle density, which a potential shifts. We claim no new physics, only a measured link in an argument.
- In real matter with both signs of charge, mobile particles rearrange to cancel ("screen") an imposed potential. That feedback is switched off here. EXP-005 will switch it on.
- 21% of link-to-link variation in the quarter-filled case is not explained by the local potential (short-wavelength ripples are the likely cause; not yet analysed).
- A single box size; the clean 1/r range is limited by the periodic box.
- "The response follows the potential" in the relativity analogy corresponds to a simplified, scalar version of gravity (distances rescaled equally in all directions by a potential), not to the full structure of Einstein's theory.
