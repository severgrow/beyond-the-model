# EXPERIMENTS

Computational experiments, with assumptions, methods, parameters, results and limitations. Negative and null results are kept. Nothing here has been independently reviewed yet.

**To reproduce everything:** `pip install -r requirements.txt`, then run the `run.py` / `analyse.py` and `figures.py` scripts named below from the repository root. Random seeds are fixed in the scripts. Software used: Python 3.13, numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2. Total run time is about 15 minutes on a 4-core machine.

| ID | Question | Outcome | Status |
|---|---|---|---|
| EXP-001 | Can the layout and dimension of space be recovered from entanglement alone? | Yes for low-energy and thermal states of local systems; no for random states. | Done (pilot). Reproduces known ideas at larger scale. |
| EXP-002 | Does that "entanglement space" react to a disturbance the way gravity would? | No. The reaction dies away far faster than gravity's 1/r. | Done (pilot). Negative result, as theory expected. |
| EXP-003 | Which assumptions lie under the famous contradictions of physics? | Locality-type assumptions are involved in 10 of 14. | v0.1; encoding not yet expert-reviewed. |
| EXP-004 | If a long-range (1/r) field is imposed from outside, do entanglement distances follow it? | Yes in gapless matter at generic density; only its slope registers in gapped matter; nothing at a special symmetric density. | Done (pilot). Two predictions held, one failed as a late refinement anticipated. |
| EXP-005 | Can any lattice material produce a gravity-like 1/r entanglement response on its own? | Only a fine-tuned band touching of order n = 5 (= D + 2). It screens or destabilises itself once the material feels its own response. 41 random-material "passes" were shown to be box-size artefacts (39 fail in larger boxes). | Done. Mostly negative; one specific positive (z = D + 2). |
| EXP-006 | Which combinations of dropped assumptions could resolve all the contradictions at once? | 14 minimal routes; no existing programme covers all; the 8 "unoccupied" routes are fragile to re-encoding. | Done (v0.1). Exploratory; depends on the encoding. |
| EXP-007 | Is "readable from far away" made by a field's 1/r shape or by a constraint (Gauss's law)? | The constraint. Maxwell: perfectly readable at every distance; massless scalar (same 1/r shape): fades as a power of distance. | Done. All substantive predictions held; core idea known since 1994. |
| EXP-007b | How does Gauss's law store that information, and can pairwise entanglement geometry see it? | As a global quantity: a closed wall knows exactly 1 bit, one missing link drops it to 0.3 bit, and any small region knows less than in an unconstrained field. Pairwise methods are blind to it. | Done. 4 predictions held, 3 partly, 1 failed; mechanism known, quantitative curve new to us. |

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

---

## EXP-005. The search for a gravitating material

**Code:** `experiments/exp005_gravity_search/`. **Date:** 2026-12-07. **Pre-registration:** `PREREGISTRATION.md`, committed in `b0ca4f3` before any search run.

### The idea in plain words

EXP-002 showed ordinary matter does not make its entanglement space gravitate. EXP-004 showed entanglement space *can* carry a gravity-shaped (1/r) profile if one is supplied. So the question became: **is there any local quantum material that generates the 1/r profile by itself, and what do such materials have in common?** Rather than guess one candidate, we built an automatic pass/fail test and searched four families of materials, including deliberately strange ones.

Analogy: instead of designing a key for a lock, we built a machine that tries thousands of keys and records which ones turn, then we study what the turning keys share.

### The test (fixed in advance)

We shake the material with a gentle ripple and measure how the entanglement lengths of links running *across* the ripple change. For Newtonian gravity, doubling the ripple's wavelength must make the response four times larger. The number **alpha** measures this: alpha = 2 is Newtonian; ordinary metals and insulators give alpha ≈ 0. A material passes only if alpha is within 0.3 of 2 at two box sizes (32 and 48 cells per side), with one sign, and with a converged "mass". Details: `MATHEMATICAL_FRAMEWORKS.md` section 2.4. The test correctly classified 14 controls before the search started.

### Families and outcomes

| Family | What | Prediction (confidence) | Outcome |
|---|---|---|---|
| F1 | 3000 random materials | none pass (95%) | **None passed.** Held. |
| F2 | band touchings of order n | n = 5 passes; alpha ≈ n − 3 (60%) | **n = 5 passes, robustly.** Held, with caveats below. |
| F2b | n = 5 plus a small spoiling term | 1/r destroyed at long wavelength (85%) | **Destroyed.** Held qualitatively; the exponent fell towards 0, not −2 as predicted. |
| F3 | blind optimiser, 4 runs | best run reaches alpha ≥ 1.5 by flattening a touching (50%) | **No run passed.** All four winners are metals tuned to the small boxes. Prediction failed. |
| F4 | let the medium push back on the field | no stable Newtonian response (70%) | Repulsion: screened. Attraction: unstable. Conserved charge in an insulator: insensitive. Weak couplings pass at small sizes only; see the follow-up below. |

### F1: random materials

3000 materials (1-4 orbitals per cell, random hoppings up to two cells, complex or real, random filling, one random disturbance each).
- Screened at L = 24: 88% had alpha ≤ 0.5; the median was −0.02.
- 75 came within 0.6 of 2 at the screening size and were re-measured at L = 32 and 48. None stayed within 0.3 of 2 at both sizes. Median re-measured alpha: 0.44 at L = 32, 0.16 at L = 48. These were finite-size flukes of metals.
- Figure: `results/fig2_random_materials.png`.
- *Limitation:* at a random filling almost all random materials are metals (only 1 of 3000 had a gap above 0.05). So F1 tests "random metals" far more than "random insulators". Insulators are covered by the controls and F3.
- *Deviation from the pre-registration:* it listed two disturbances per material (a plain potential and a random one); we ran only the random one.

### F2: band touchings, the positive result

A **band touching** is a point where a material's filled and empty energy levels just meet. Near the point, the energy needed to excite the material grows as (distance from the point)^n. Ordinary "Dirac/Weyl" materials have n = 1. Larger n means the levels meet more gently, so long-wavelength disturbances are cheap.

**Result.** With the Fermi level exactly at a single touching point:

| n | alpha at L = 32 / 48 / 64 | Passes? |
|---|---|---|
| 1 | 0.07 / 0.04 / 0.02 | no |
| 3 | 0.57 / 0.47 / 0.42 | no |
| **5** | **2.13 / 2.12 / 2.11** (and 2.10 at L = 96) | **yes** |
| 7 | 4.10 / 4.12 / 4.13 | no ("mass" grows with box size) |

(random disturbance, particle-hole-asymmetric "tilted" model; the symmetric model and the disturbance on the band-splitting term give the same exponents to two decimals.)

- **Converged.** The n = 5 "mass" changes by less than 1% from L = 32 to L = 96 (0.2555 → 0.2579). The exponent drifts slowly towards 2 (2.133, 2.116, 2.108, 2.101). The out-of-phase part is below 0.3% of the signal.
- **Matches the scaling argument** alpha = n − 3 for n ≥ 5 (section 2.5 of `MATHEMATICAL_FRAMEWORKS.md`). For n ≤ 3 the measured values sit near 0 instead, because the ordinary short-distance response dominates. The pre-registered prediction said "alpha ≈ n − 3" without stating this limit; for n = 1 it is wrong as written.
- **The same along x, y and z.** This is guaranteed by the model's cubic symmetry, so it is a consistency check, not a test of full rotational symmetry.
- **What the disturbance couples to matters.** A disturbance on the band-splitting term, or a random one, gives the 1/r response. A *plain potential*, which couples to particle number (a conserved quantity), does not: alpha ≈ −0.2 and about 1000 times weaker. Two other disturbances give exactly zero by symmetry.
  - Our tentative reading: a conserved charge cannot be moved between the touching bands at long wavelength, which costs two extra powers of q.
  - A curious echo of EXP-004: there, gapped matter felt only the slope of a conserved-charge potential.
- Figure: `results/fig1_exponent_vs_touching_order.png`.

**F2b: it needs fine tuning.** Adding a small linear term ε·(sin k) spoils the n = 5 touching below a crossover wavenumber of roughly ε^(1/4). At longer wavelengths the exponent falls away from 2, exactly at the predicted scale (figure `results/fig3_fine_tuning.png`):

| ε | longest-wavelength exponent |
|---|---|
| 0 | 2.11 |
| 10⁻⁴ | 1.37 |
| 10⁻³ | 0.79 |
| 10⁻² | 0.36 |
| 10⁻¹ | 0.14 |

The prediction that it falls towards −2 was wrong: it falls towards 0, the regular response, for the same reason as the n ≤ 3 cases.

**Why fine tuning is fatal for a theory of gravity, and known physics.** Touchings with n > 3 are not protected by any crystal symmetry (Fang et al. 2012). Nothing stops a real material from having the spoiling term. The higher-order touchings that do exist are known to be destabilised by interactions (Zhang, Jian & Yao 2017; Moon et al. 2013).

### Mistakes made during EXP-005 (kept on record)

1. **Wrong Fermi level (first F2 run invalid).** The routine that chooses the Fermi level searched ±3% around the requested filling for the largest energy gap. For touching materials that moved the Fermi level into a band and turned every model into a metal. The run gave alpha ≈ 0 for every n and seemed to refute the prediction. Spotted by checking the reported fillings (0.47-0.53 instead of 0.5). Fixed by an exact-filling mode that never splits a degenerate level. The invalid output is kept as `results/f2_touchings_INVALID_wrong_filling.json`.
2. **Hidden extra touching points.** The first, two-band touching models (`models.touching`) had extra linear touching points that I had not noticed. One sits at k = (0, 0, −π/2) for odd n; others where cos k_i ≈ 0.41 for even n. This is unavoidable in a two-band lattice model (the Nielsen-Ninomiya theorem: touching points carry a charge, and the charges must cancel). Untilted, the extra points sit at the Fermi level and barely matter: n = 5 gave alpha = 1.96-1.97 there, in agreement with the clean model. Tilted, they become metallic pockets, so every tilted two-band result, and the isotropy and fine-tuning checks built on them, are invalid. Rebuilt with a four-band model whose only touching point is k = 0 (`models.touching4`, `run_f2b_clean_touchings.py`). The two-band results remain in `results/f2_touchings.json` with this warning.
3. **A misleading "stable" verdict in F4** is discussed below.

### F3: a blind optimiser (4 runs × 50 generations × 16 materials)

An evolution strategy adjusted 40 parameters of a cubic-symmetric 4-band material. It was told only the score, measured at L = 24 and 32 for speed. The winners were then judged with the full rule at L = 32, 48 and 64, and their band structure was examined.

| Run | alpha at L = 32 / 48 / 64 | Band touching at the Fermi level? |
|---|---|---|
| 0 | 1.87 / 0.35 / 0.11 | no (smallest band separation 1.1, overlapping bands: a metal) |
| 1 | 1.49 / 2.01 / 0.15 | no (1.7; metal) |
| 2 | 1.19 / 0.47 / −0.02 | no (1.0; metal) |
| 3 | 1.46 / −0.07 / 0.60 | no (0.7; metal) |

- **None passes.** The optimiser never found the n = 5 touching that F2 shows exists in principle. Instead it repeatedly found metals whose response happened to look Newtonian at one or two box sizes: Fermi-surface features tuned to the box. Its best-per-generation alpha jumps around without converging (`results/fig4_optimiser.png`).
- **Prediction P3 failed.** It said the best run would reach alpha ≥ 1.5 *by flattening a band touching* (50%), with alternatives "stalls below about 1" (30%) and "a different mechanism" (20%). The letter of the first half was met only at the training size (1.87 at L = 32), as an artefact. The mechanism half failed: no touching was found. The honest classification is "stalled", and the search was gamed. It optimised a finite-size artefact, the failure the two-size acceptance rule was built to catch.
- **Lesson for method.** A fitness measured at small sizes rewards finite-size coincidences. A repeat should measure fitness at three sizes and penalise a non-converging "mass". Even then, the F2 result says the target is a measure-zero, fine-tuned point in parameter space, which a 40-parameter random search is unlikely to hit.


### F4: let the medium push back (linear back-reaction)

Two kinds of feedback were added (formulas in `MATHEMATICAL_FRAMEWORKS.md` section 2.6):
- **(a) A Gauss-law field.** The disturbance is a mass that sources a 1/r field. The medium feels the field and its own induced charge adds to it. Repulsive (g > 0, like electricity) or attractive (g < 0, like gravity).
- **(b) A short-range (contact) interaction.** The medium interacts with itself, and the disturbance is local.

| System | Repulsive | Attractive |
|---|---|---|
| Metal, field couples to particle number | Screened: alpha 0.79 at L = 48 for g = 1. At g = 0.1 the screening length (about 2π/0.12 ≈ 53 sites) exceeds the box, so alpha looks Newtonian at L = 32 and drifts at L = 48 | Unstable (g = −1). At g = −0.1, stable only because the box (48) is shorter than the collapse length (about 53) |
| Insulator, conserved charge | Insensitive: alpha ≈ 0.1 at every g | Insensitive |
| Insulator, non-conserved charge (σ_z) | Screened (0.44 at g = 1) | Unstable |
| n = 5 touching, field couples to particle number | No 1/r (alpha −0.7 to −1.6) | Unstable |
| n = 5 touching, field couples to the band-splitting term | Screened (0.14 at g = 1; 0.91 at g = 0.1) | Unstable |
| n = 5 touching, **contact** interaction on particle number | **Survives** (alpha 2.12 for \|g\| ≤ 0.1) | Survives until the medium becomes unstable (g = −1) |
| n = 5 touching, **contact** interaction on the band-splitting term | Survives only for g = 0.01 and drifts with box size; screened by g = 0.1 | Unstable by g = −0.1 |

**The central lesson: self-screening.** The n = 5 material makes a 1/r response because its susceptibility diverges as 1/q². The same divergence makes the medium screen (if repulsive) or collapse (if attractive) the moment its own response feeds back on it, through the channel that carries the 1/r. Mathematically, A = R/(1 − U·χ) with R and χ both ~ 1/q² gives A → R/(Uχ) ~ constant (alpha → 0). The result survives only if the feedback runs through a channel the 1/r does not use: the contact interaction on particle number.

**A correction to the pre-registration's logic (found while analysing F4).** P4 treated "attractive coupling makes the medium unstable" as a failure of the Newtonian response. But real Newtonian gravity in a uniform medium *is* unstable: the Jeans instability, which is how galaxies form. So the stability filter would also reject Newton's gravity. Instability under attraction is not evidence against gravity-like behaviour. What remains decisive is the repulsive side (screening) and the fine tuning.

**Random materials with a Gauss-law field (200 F1 materials, charge = particle number).**

| g | stable | passing the Newtonian rule | median alpha (L = 48, stable ones) |
|---|---|---|---|
| +1 | 200 | 0 | 0.72 |
| +0.1 | 200 | **25** | 1.60 |
| −0.1 | 172 | **16** | 2.58 |
| −1 | 2 | 0 | 3.57 |

By the letter of the pre-registered rule, **41 cases passed, so P4 failed as written.** This is the loophole the pre-registration itself flagged: when the medium's screening or collapse length is longer than the box, the 1/r field passes through untouched, as in EXP-004 where it was imposed from outside.

**Follow-up: testing the loophole (run_f4_followup.py, results/f4_followup.json).** All 41 passing cases were recomputed in larger boxes (L = 64 and 96). For each, the expected screening/collapse length was estimated beforehand from the material's own susceptibility (box needed ≈ 2π/√(|g|·χ₀), median about 80 sites).

| | passes at L = 32/48 | passes at L = 64/96 |
|---|---|---|
| All 41 cases | 41 | **2** |

- In 39 of 41 cases alpha drifts away from 2 as the box grows: downward (screening) for repulsive feedback, upward for attractive feedback. Example: seed 147, g = +0.1, alpha = 1.84 → 1.77 → 1.41 → 1.05 for L = 32 → 96.
- The 2 survivors are one material (seed 66, both signs of g). It has the *weakest* susceptibility of the set, so its predicted screening length (about 159 sites) is still longer than our largest box (96). Its attractive version already drifts (2.30 at L = 96).
- **Conclusion: the loophole explains the passes.** There is no evidence for a random material whose Newtonian response survives its own feedback. Strictly, P4 "failed as written" on the pre-registered box sizes, but the failure is a finite-size artefact, now demonstrated rather than argued.


### Prior art found later (2026-12-07)

A dedicated literature search found that the scaling law behind the positive result is already published. Park, Min, Hwang & Das Sarma (2018) give χ ∝ q^(3−N) and an impurity-mediated interaction ∝ r^−(6−N) for exactly this kind of isotropic order-N touching. Substituting N = 5 gives 1/r. They study N = 1-4 and do not remark on N = 5. **The statement below that this observation "has not been presented before" is therefore withdrawn in substance:** the physics is published, and only the entanglement framing, the fine-tuning crossover and the back-reaction analysis are ours. See SOURCES §2c.

**Open doubt about one of our explanations.** We wrote that a conserved-charge (plain potential) disturbance fails because moving charge between bands "costs two extra powers of q". This is probably wrong as a general statement: in the Luttinger semimetal the charge polarisation scales as |q| (no extra suppression). The *measurement* stands: our transverse-link entanglement observable did not respond to a plain potential. The likely reason is a symmetry-suppressed cross-response between the link observable and the density, not suppression of the density response itself. Not yet checked.

### What EXP-005 does and does not show

- **Shows:** a local, non-interacting lattice material can produce an entanglement-geometry response with the Newtonian long-distance law, if its bands touch with order n = D + 2 = 5 exactly at the Fermi level. As far as our literature search found, this specific observation (z = D + 2 giving a 1/r entanglement response) has not been presented before (search confidence about 70%). Its ingredients are standard condensed-matter scaling.
- **Does not show gravity.** The response is not universal (it depends on what the disturbance couples to). It does not follow from a conserved energy. It needs fine tuning. And when the medium is allowed to react to itself, it screens or destabilises its own 1/r field (F4). There is no equivalence principle and no dynamics.
- In terms of the Weinberg-Witten and Marolf theorems: nothing here contradicts them. The 1/r is a property of one fine-tuned response function, not a massless spin-2 field or a gravitational Gauss law.

---

## EXP-006. The Assumption Atlas as a generator

**Code:** `experiments/exp006_atlas_generator/` (`programmes.json`, `generate.py`, `results/`). **Date:** 2026-12-07.

### The idea in plain words

EXP-003 listed 14 famous contradictions, each a small set of assumptions that cannot all be true. To make *all* of them go away you must give up at least one assumption from each set. Call a choice of assumptions that does this an **escape route**. Here we (1) list every smallest escape route, (2) write down which assumptions 25 existing research programmes give up, and (3) ask which escape routes nobody is exploring.

Analogy: the contradictions are locked doors, each with several keys that open it. An escape route is a small keyring that opens every door. We list the smallest keyrings, then check which ones some research community is already carrying.

### Method

- Escape routes: all *minimal* hitting sets (no member can be removed) of size at most one more than the smallest possible. Exhaustive search.
- Programmes: 25, from quantum foundations (Copenhagen, many-worlds, Bohm, collapse models, QBism, relational, consistent histories, superdeterminism, retrocausal) and quantum gravity (string theory with holography, entanglement-built spacetime, loop gravity, causal sets, dynamical triangulations, asymptotic safety, Horava-Lifshitz, deformed relativity, Verlinde, Oppenheim, analogue gravity, unimodular gravity, MOND, the landscape, shape dynamics) plus Penrose's gravitational collapse. For each: the assumptions it gives up, its scope (foundations, gravity, or both), and my confidence in the encoding.
- A route counts as **occupied** if one programme, or a pair (one foundations programme plus one gravity programme), gives up everything in it.
- **Robustness test:** redo everything 2000 times with each programme's encoding randomly corrupted (every drop/keep entry flipped with 10% probability), and count how often each conclusion survives.

### Results

1. **The smallest escape routes have 5 assumptions; there are 4 of them, plus 10 of size 6.** Every one of the 14 contains *local counting* (each region of space has its own independent degrees of freedom). Locality itself is in 8, hidden definite reality (REAL) in 10.
2. **Six assumption families appear in no minimal escape route at all:** exact Lorentz invariance, "GR is right at all scales", uniqueness of the constants (i.e. the multiverse), black-hole entropy being real, the epistemic view of the quantum state, and regular discreteness. Giving these up is never part of a *cheapest* way out of the 14 contradictions. Several popular programmes are built mainly on dropping them (MOND, unimodular gravity, the landscape, deformed relativity).
3. **No single programme escapes all 14.** The cheapest routes are occupied only by *pairs*, such as many-worlds + holography or QBism + causal sets. The two programmes that speak to both halves of physics (Penrose's collapse, Oppenheim's classical gravity) leave the most contradictions standing in their own scope (4 and 10). Robustness: a single programme escaping everything appears in only 10% of corrupted encodings.
4. **8 of the 14 routes are unoccupied, all of size 6.** They fall into three groups:
   - *Realist and contextual, without free choice:* give up free choice, locality and non-contextuality, plus absolute facts or unitarity. Superdeterminist and retrocausal programmes come closest but keep both absolute facts and unitarity.
   - *Keep locality: relative facts plus non-unitary dynamics:* give up absolute facts **and** unitarity together (plus definite reality, same-dimension emergence of gravity, local counting, and the fixed stage). The foundations programmes that abandon unitarity (collapse models) keep absolute facts; those that abandon absolute facts (relational, QBism, many-worlds) keep unitarity.
   - *Keep locality: no free choice plus non-unitary dynamics.*
5. **But the "unoccupied" verdicts are fragile.** Each sits one or two encoding decisions away from being occupied; under random 10% corruption they stay unoccupied only 29-57% of the time. The occupied cheapest routes, by contrast, stay occupied in 95-99% of trials.

### What this does and does not show

- The robust finding is structural. Every cheapest escape from these 14 contradictions gives up local counting, and needs a stance in *both* quantum foundations and gravity. No current programme takes both stances by itself. The famous "beyond GR" moves (Lorentz violation, modified gravity, the multiverse) are never part of a cheapest route.
- The "unexplored combinations" are **leads, not findings.** A programme combining relative facts with genuinely non-unitary dynamics may well exist in the literature under a name we did not encode; no literature search has yet been done specifically for it. Until one is, we claim no gap.
- Everything inherits EXP-003's limitations: our selection of 14 contradictions, our grouping of assumptions, no expert review. The programme encodings are a first pass from general knowledge, not from re-reading each programme's literature; confidence labels are in the file.

---

## EXP-007. Is "readable from far away" made by a field's shape or by a constraint?

**Code:** `experiments/exp007_constraint_information/`. **Date:** 2026-12-07. **Pre-registration:** `PREREGISTRATION.md`, committed in `7432c69` before any code ran, plus a dated addendum after the literature search.

### The idea in plain words

Gravity and electricity let you "weigh" what is inside a region from arbitrarily far away. We think of this as strings: every charge must be tied by field lines to any wall around it (Gauss's law). Is it the *shape* of the field (falling as 1/r) that makes this possible, or the *rule* (the constraint)?

We put one source in a quantum superposition of two places: a, at the centre of a sphere, and b, far outside it. We then ask how well a distant spherical shell of radius R can tell the two branches apart. We compare four exactly solvable fields:
- **Maxwell:** has the constraint.
- **Massless scalar:** the same 1/r shape, no constraint.
- **Massive vector (Proca)** and **massive scalar:** short-range fields.

### Method

- 3D periodic lattices, L = 32 and 48.
- Shells of width 2 at R = 2-12 (vector fields up to R = 8).
- For each shell: the classical difference δ between the two branches' static fields, the vacuum noise V of the field on the shell, and the distinguishability D = δᵀ V⁻¹ δ. This is the signal-to-noise ratio squared of the best measurement, and equal to the quantum Fisher information here (see the code header).
- Built-in checks:
  - the static field obeys Gauss's law to 2×10⁻¹⁶;
  - the flux through a closed lattice sphere is exactly 1;
  - its vacuum noise is 1.3×10⁻¹⁴ for Maxwell, against 17.5 for Proca.

### Results

| Field | D at R = 2 → 8 (L = 48) | Behaviour | Prediction |
|---|---|---|---|
| **Maxwell** (Gauss's law) | **infinite at every R** | perfect distinguishability; about 95% of δ lies in noise-free directions | Q1 held |
| Massless scalar | 0.080 → 0.0080 (0.0027 at R = 12) | power law, D ~ R^(−1.9) | Q2 held (power law, exponent in [1, 3]) |
| Proca (m = 0.5) | 0.064 → 6.7×10⁻⁵ | exponential: falls by a factor of about 3 per lattice step | Q3 held |
| Massive scalar (m = 0.5) | 0.021 → 4.8×10⁻⁵ (9×10⁻⁷ at R = 12) | exponential | Q3 held |
| Maxwell, information *outside* the noise-free (boundary-flux) directions | 0.014 → 0.0008 | small and finite | Q4 held |

L = 32 and L = 48 agree to three digits for Maxwell, Proca and the massive scalar. Figure: `results/fig1_distinguishability.png`.

**Robustness of the scalar exponent (pre-registration addendum).** The decay is a power law in every variant, but its exponent is **not universal**. It depends on the shell width (−2.03, −1.91, −1.73, −1.55 for w = 1-4) and on the tiny regulator mass that tames the box's uniform mode (−1.4 to −1.9 for m₀ = 10⁻² to 10⁻⁴). The robust statement is: it decays as a power of R, and stays finite.

**Q5 (the mutual-information diagnostic) was a weak test.** Within either branch, a static source only shifts a free field, and a shift is a product of local operations. Pairwise mutual information is therefore exactly unchanged, for Maxwell and the scalar alike. Q5 "held" trivially. Seeing the constraint requires including the boundary flux (the "electric centre"), which is what EXP-007b will do.

### What this does and does not show

- **Shows, in one controlled comparison:** a 1/r field *shape* is not enough to make a source readable from far away. The massless scalar's information fades as a power of distance. Only Gauss's law gives perfect readability at every distance, and essentially all of that information sits in the boundary flux through the shell. The constraint, not the shape, does the work.
- **Not new in its qualitative core.** Giulini, Kiefer & Zeh (1994) stated it. What we add is the matched, exact comparison with an unconstrained 1/r field and with short-range fields, and the link to this project's earlier negative results.
- **Connection to EXP-002/004/005.** Those experiments measured ordinary mutual information. EXP-007 shows that this measure is structurally blind to exactly the information that distinguishes gravity-like (constrained) fields. That is consistent with why matter-only models never produced robust gravity-like behaviour.
- **Limitations:**
  - free fields only;
  - a static, classical source in superposition;
  - lattice and box effects;
  - Maxwell rather than gravity: gravity's charge is energy, which has one sign and also gravitates itself.

---

## EXP-007b. Where does Gauss's law keep its information, and can "space from entanglement" see it?

**Code:** `experiments/exp007b_centre_geometry/` (`run.py`, `followup.py`, `figures.py`). **Date:** 2026-12-07. **Pre-registration:** `PREREGISTRATION.md`, committed in `bfde905` before any code existed. Total run time under 2 minutes.

### The idea in plain words

EXP-007 showed that a complete closed wall around a charge always knows the charge perfectly. Here we ask *how* that knowledge is stored. Is it spread evenly, so that half the wall knows half? Or is it like a secret split among many people, where only the whole group knows it? And can the method of EXP-001, which builds space by comparing small pieces two at a time, see it at all?

### Method

- Exact ground states on 3D periodic lattices: Maxwell (L = 30-60), plus scalar and Proca controls.
- **Two ways to define "what a region of a gauge field holds":**
  - **EC (with the electric centre):** all electric fields in the region, including the flux through its boundary. The boundary fluxes behave as classical variables.
  - **NC (no centre):** only loop variables (magnetic loops and their electric partners). No boundary flux.
- **Part 1:** vacuum mutual information between cubic cells (3×3×3 sites).
- **Part 2:** a static charge at a or at b (far corner).
  - (a) one small cell far away;
  - (b) a closed lattice wall around a;
  - (c) the same wall with links removed, either as one connected hole or at random.
- Knowledge is measured by D = δᵀV⁻¹δ (EXP-007) and, for walls, by the exact mutual information with the branch in bits (exact because the wall's electric fields commute with one another).
- Checks:
  - gauge invariance: a pure-gauge change alters the loop variables by at most 2×10⁻¹⁵;
  - all symplectic eigenvalues ≥ 1/2;
  - flux through each closed wall = 1.000000000000;
  - vacuum noise of that flux ≈ 10⁻¹³.

### Results

**1. The perfect knowledge has a cliff (Figure `results/fig1_cliff.png`).**

| Wall (radius, links) | Complete | 1 link missing | 16 missing | half missing (contiguous / random) |
|---|---|---|---|---|
| 4.5, 414 links | 1 bit | 0.28 bit | 0.089 bit | 0.0082 / 0.0007 bit |
| 6.5, 822 links | 1 bit | 0.29 bit | 0.101 bit | 0.0067 / 0.0003 bit |
| 8.5, 1350 links | 1 bit | 0.30 bit | 0.111 bit | 0.0061 / 0.0002 bit |

- Removing a *single* link out of 1350 drops the wall's knowledge from exactly 1 bit to about 0.3 bit.
- The value after one missing link (D ≈ 1.9-2.0) is almost **independent of the wall's size**. The missing link's own vacuum noise sets it; the remaining links partly "fill in" for it, giving about 1.6 times better than the naive flux estimate.
- After the first link, knowledge falls slowly: D ∝ n_hole^(−0.4).
- A connected hole costs far less than the same number of links removed at random: at half the wall, about 10-30 times more knowledge is left.
- Explanation: the flux through an *open* patch fluctuates with a noise that grows with the patch's edge (a perimeter law, known from Casini, Huerta, Magán & Pontello 2019). Only a closed surface has no edge, hence no noise.
- **Scalar control (same 1/r field, no constraint):** the full shell knows very little (D = 0.0014 at radius 8.5) and losing 5% of it changes nothing (ratio 1.003). No cliff.

**2. Locally, the constraint makes the charge *harder* to read (Figure `results/fig2_single_cell.png`).**

| One 3×3×3 cell at distance r | r = 3 | r = 6 | r = 12 | decay (r ≤ 8) |
|---|---|---|---|---|
| Massless scalar | 0.018 | 0.0024 | 1.3×10⁻⁴ | r^(−3.1) |
| Maxwell, with boundary flux (EC) | 0.0090 | 3.8×10⁻⁴ | 1.2×10⁻⁵ | r^(−4.5) |
| Proca | 0.0027 | 1.5×10⁻⁵ | 6.5×10⁻⁹ | faster than any power |
| Maxwell, without boundary flux (NC) | 0 (10⁻³⁴) | 0 | 0 | — |

- Without the boundary flux, a static charge is **completely invisible** in every region, at any distance. A Coulomb field has no circulation, and loops are all NC holds. This is exact.
- With the boundary flux, one small Maxwell cell knows 2 to 11 times *less* than a scalar cell at the same distance.
- Gauss's law therefore does not make a charge more visible to any small piece of space. It moves the information into one collective variable that only a complete closed surface holds.

**3. Empty space: the boundary flux changes the amount of correlation, not its law (Figure `results/fig3_vacuum.png`, `followup.py`).**

- Cells sharing a face: with the boundary flux, the mutual information is **infinite**, because a partial flux of one cell equals (minus) a partial flux of the other exactly. Without it, the "mutual information" of touching cells is not well defined (the union contains new loops).
- Far apart, both decay as r^(−8.3 to −8.5), close to the r^(−8) expected for the electric and magnetic fields (scaling dimension 2). The correctly defined massless scalar gives r^(−8.1).
- The ratio of the two definitions is **not universal**: 5.2, 2.9 and 2.6 for cells of 2, 3 and 4 sites. The classical boundary part carries 72%, 50% and 40% of the total. It is a boundary effect that shrinks as the cells grow.

### Pre-registered predictions: scorecard

| ID | Prediction | Outcome |
|---|---|---|
| P1 | NC sees nothing of a static charge | **Held** (D ~ 10⁻³⁴; exact) |
| P2 | Closed wall: exactly 1 bit; any proper subset less | **Held** |
| P3 | D diverges as the hole closes, D ∝ n_hole^(−γ), γ ∈ [0.5, 1.5] | **Failed as written.** It is a jump (1 bit at no hole, 0.3 bit at one missing link), followed by a slow decay with γ ≈ 0.4. |
| P3b | Connected hole beats random removal at f ∈ [0.5, 0.98] | **Held** at every point |
| P4 | Scalar: no cliff, D(1)/D(0.95) < 1.3 | **Held** (1.003) |
| P5 | Single cell: Maxwell r^(−3…−5); scalar r^(−1.5…−2.5); local reversal | **Partly held:** Maxwell −4.5 ✓, reversal ✓; scalar −3.1 ✗ (its uniform part is buried in long-wavelength noise, so only the 1/r² gradient registers) |
| P6 | EC infinite for face neighbours, finite otherwise; NC and scalar finite | **Held for EC.** For NC the face-neighbour case is not a valid mutual information, so it could not be tested. |
| P7 | Far vacuum: EC, NC exponents in [−10, −6]; scalar in [−5, −3] | **Maxwell held** (−8.4, −8.3). **Scalar failed.** As pre-registered (field values, tiny mass) it is dominated by the box's uniform mode, a constant floor of 0.24 nats. Correctly defined (differences only), it decays as r^(−8.1). Our prediction wrongly used the field's own scaling (r^(−4)) instead of that of its observable gradients. |
| P8 | Exploratory: EC/NC ratio | Not universal (5.2 → 2.6 as cells grow) |

**Deviation from the pre-registration (recorded honestly):** the shift-symmetric scalar (differences of φ only) was added after the first test run showed the zero-mode floor. The pre-registered version is kept in the results (`I_scalar` in `part1.json`).

### What this does and does not show

- **Shows, in one controlled set of exact computations:** Gauss's law stores a charge's information as a *global* quantity: perfect on a closed surface, sharply degraded by one missing link, and *weaker* than an unconstrained field in any small region. Information "readable from infinity" (EXP-007) is therefore invisible to any method that builds geometry from pairs of small regions (EXP-001, Cao-Carroll-Michalakis), with or without the boundary flux. It would need multi-region (closed-surface) quantities.
- **Connection to the project:** this explains structurally why EXP-002/004/005, all built on pairwise mutual information, could never have seen the feature that distinguishes gravity-like fields.
- **Not new in mechanism.** The perimeter-law noise of open-surface flux, the electric centre, and the idea that gauge charge is recoverable only from complete boundaries (a quantum-error-correction picture) are all in the literature (SOURCES §4c). New, as far as our quick search found: the quantitative "cliff" curve with matched unconstrained and random-removal controls, and the explicit local-versus-global reversal. These are illustrations, not discoveries.
- **Limitations:** free fields; noncompact U(1) (continuous fluxes; in compact theories the cliff would be softened by discreteness of flux); static sources; lattice-scale holes dominate the cliff, so its height (0.3 bit) is not universal and depends on the cutoff.
