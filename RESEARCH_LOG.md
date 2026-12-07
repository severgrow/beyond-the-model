# RESEARCH LOG

Chronological record. Entries are never rewritten; corrections are added as new entries.

---

## 2026-12-06. Session 1: landscape assessment, first experiments

### What was investigated

1. **Landscape.** Mapped current knowledge (`KNOWLEDGE_BASE.md`), the 20 leading open questions and 10 leading tensions (`OPEN_QUESTIONS.md`), unconventional approaches, tools, and the role of AI (`reports/001_landscape_assessment.md`).
2. **Literature verification.** About 140 foundational references, written from the lead AI's memory, were checked against arXiv / Crossref / INSPIRE records. Outcome: no wrong authors, years or identifiers; three title variants and five missing identifiers fixed. A separate pass collected the 2024-2026 experimental status of 19 topics. Two further passes searched for prior work on each of five proposed directions.
3. **Three computational experiments** (`EXPERIMENTS.md`).

### What was found

- **EXP-001.** From a shuffled table of pairwise entanglement of 4096 sites, a blind procedure recovered the exact neighbour structure of 1D, 2D and 3D grids and the correct dimension (1.00, 1.91 to 2.01, and 2.69 rising toward about 3 with system size). Random states contain no such structure. Thermal states do.
- **EXP-002.** A point disturbance changes entanglement distances only nearby. Fall-off: about r^-3 with no energy gap (the textbook value), much steeper with a gap. Gravity would give r^-1. So: space from entanglement, yes; gravity from entanglement, not in ordinary matter.
- **EXP-003.** Of 14 major contradictions encoded in a shared vocabulary, 7 involve locality and 10 involve locality or local counting. The smallest set of assumptions that would dissolve all 14 has five members.

### What changed in our thinking

- The prior-art search showed that reconstructing geometry from entanglement is well trodden. The proposal was therefore narrowed from "an entanglement-geometry laboratory" to a sharper question: *which ingredient makes it gravitate?*
- The search showed "holographic dark energy versus DESI" is saturated (about 40 papers). The proposal was narrowed to the untested random-Lambda model.
- While designing EXP-002 it became clear that the long reach of gravity (like that of electric fields) comes from a *constraint*, not from a propagating response. That observation became hypothesis H-002b.

### Mistakes, surprises and things that did not work

- The parameter-free neighbour rule failed in one case (3D, small gap): it merged the body-diagonal sites with the true neighbours, and the spectral-dimension estimator then gave 4.4. Kept in the record.
- First draft of the EXP-002 write-up quoted the fitted distance range as "2 to 9"; the actual bins span 2.5 to 8.5. Corrected before commit.
- An early draft comment in the code described the experiments as pre-registered in `EXPERIMENTS.md`. That was not accurate: only EXP-002's expectations were written (in the script header) before it ran. The comments were corrected. From EXP-004 onward, predictions are recorded in `HYPOTHESES.md` and `NEXT_STEPS.md` before the code is run.
- The lead AI's memory of the literature was accurate on bibliographic details in this sample, but was missing most 2025-2026 developments (for example the dispute over what gravity-mediated entanglement would prove, and the 2026 exclusion of the original collapse-model parameters). Recent status must always be searched, never recalled.

### What remains unknown

See "Open questions raised by our own results" in `NEXT_STEPS.md`.

### Decision

Proceed with Direction 1 (the gravitating ingredient), beginning with EXP-004. Rationale and ranking in `reports/001_landscape_assessment.md`, section E.

---

## 2026-12-06. Session 1, continued: EXP-004

### What was investigated

Whether a long-range, 1/r-type potential imposed from outside leaves its imprint on entanglement distances. Predictions were committed to the repository (commit `c922765`) before the code was written.

### What was found

- Gapless matter at generic density: yes. Each link stretches in proportion to the local potential; shell averages track the potential with correlation 0.9998, including through its change of sign.
- Gapped matter: only the slope of the potential registers, with mixed signs that average out.
- Gapless matter at exactly half filling: the first-order effect vanishes (response grows as the square of the field strength).

### Why it matters

It splits the gravity question in two. *Carrying* a long-range, single-signed geometric response is something entanglement can do. *Generating* the long-range field is what plain matter fails at. The search for "the gravitating ingredient" is now a search for what generates an unscreened, single-signed, long-range field tied to energy.

### Mistakes and surprises

- The original prediction for gapless matter ignored a symmetry and was wrong at half filling. The omission was caught by further reasoning before the run and recorded in the script header, so the experiment included a case that could distinguish the two. Recorded as a partial prediction failure.
- The first summary statistic chosen (a power-law slope of the potential's profile) turned out to be meaningless in a periodic box, because the potential there changes sign. The analysis was switched to a link-by-link comparison, which does not depend on the box. The original slope numbers remain in `results.json`.

### Decision

Next: EXP-005 (let matter react back on the field; test screening and the role of single-signed charge).

---

## 2026-12-07. Session 2: the search programme (EXP-005, EXP-006) and a pivot (EXP-007)

### What was investigated

The creative director asked for a more ambitious, search-based approach. The approved programme:
1. A computable "responds like gravity" score, validated on controls before use.
2. Searches over large families of materials: random, designed (band touchings), blind optimisation, and back-reaction.
3. Only experiments whose outcome I could not predict with more than about 80% confidence, with predictions committed first (`b0ca4f3`).
4. The Assumption Atlas turned into a generator of unexplored combinations (EXP-006).

### What was found

- **A local, non-interacting material can show a 1/r (Newtonian) entanglement response:** a band touching with energy ~ k^5 (5 = D + 2) at the Fermi level, alpha = 2.10-2.13, converged to L = 96.
- **It is fragile.** It needs fine tuning; a plain potential does not trigger it; and once the medium reacts to itself it screens or destabilises the very field it makes.
- 3000 random materials: none passes. The blind optimiser: none, and it learned to game small box sizes.
- EXP-006: no research programme escapes all 14 contradictions alone. Every cheapest escape drops "local counting" and needs a stance in both quantum foundations and gravity. Lorentz violation, modified gravity and the multiverse never appear in a cheapest escape. The "unexplored combinations" it flagged are not robust to encoding errors.

### What changed in our thinking

The "gravitating ingredient" question has narrowed. Producing a 1/r *shape* is possible but cheap and fragile. The robust property of gravity that matter lacks is that a source is *readable from arbitrarily far away*, which comes from a constraint (Gauss's law). The project pivots to that (EXP-007), on the lead AI's recommendation and with the creative director's approval.

### Mistakes, surprises and things that did not work

1. **Fermi-level bug.** It invalidated the first F2 run, which seemed to refute P2. Kept as `f2_touchings_INVALID_wrong_filling.json`. Found by checking the reported fillings.
2. **Hidden extra nodes** in the two-band touching models (Nielsen-Ninomiya). They invalidated all tilted two-band results. Rebuilt with a four-band, single-node model.
3. **P4's logic was flawed.** Real gravity is Jeans-unstable in a uniform medium, so "unstable under attraction" cannot count against gravity-likeness.
4. **The optimiser gamed the box size.** All four winners were metals tuned to L = 24-32.
5. **Container out of memory** when three heavy jobs ran at once. No committed data was lost; the jobs were rerun one at a time with lower memory use.
6. **Prior art for EXP-007.** Its qualitative core is in Giulini, Kiefer & Zeh (1994). Recorded in a dated addendum to its pre-registration, written before most results.

### Decision

Finish EXP-007 (constraint versus shape), then pre-register EXP-007b. EXP-007b asks whether a mutual-information geometry that includes the electric centre places a charged region "next to" every shell around it. The literature search found no prior work on that.

---

## 2026-12-07 (later). EXP-007 and EXP-007b done; review point reached

**EXP-005 follow-up.** The 41 random materials that passed the Newtonian rule with self-interaction (F4) were recomputed in boxes of 64 and 96. 39 fail there, as the box-size loophole predicted. The 2 survivors are one material whose predicted screening length (159) still exceeds the box.

**EXP-007** (pre-registered Q1-Q5). Maxwell: a distant shell distinguishes a superposed charge perfectly at every radius. Massless scalar with the same 1/r shape: the information decays as a power of R. Short-range fields: exponentially. Q1-Q4 held; Q5 held only trivially.

**EXP-007b** (pre-registered P1-P8, commit `bfde905`).
- **The cliff.** A closed wall knows exactly 1 bit. Remove one link of 1350 and it knows 0.3 bit, whatever the wall's size.
- **The local reversal.** Without the boundary flux, a static charge is invisible everywhere. With it, any single small region knows *less* than for a scalar.
- **Empty space.** The boundary flux changes the amount of vacuum correlation, not its 1/r⁸ law.

Scorecard: 4 held, 3 partly, 1 failed. The failures:
- **P3:** I expected a gradual divergence, not a jump.
- **The scalar parts of P5 and P7.** I used the field's own scaling where its observable gradients matter. The pre-registered scalar also hit a zero-mode artefact, so a shift-symmetric scalar was added post hoc and labelled as such.

**Literature.** The mechanism (perimeter-law noise of flux through open surfaces; charge as an error-correcting code) is known: Casini-Huerta-Magán-Pontello 2019; Donnelly-Michel-Marolf-Wien 2017; Mintun-Polchinski-Rosenhaus 2015. Recorded in SOURCES §4c.

**What changed in our thinking (H-010).** The feature that separates gravity-like fields from matter is stored globally. Every method in this project that compares small regions two at a time (EXP-001/002/004/005; Cao-Carroll-Michalakis) is structurally blind to it. This explains our run of negative results better than any single experiment did.

**Honest assessment given to the creative director.** EXP-007/007b are clean demonstrations, not discoveries. The result most likely to be genuinely new is still EXP-005's z = D + 2 observation plus self-screening. Decision: write that up after a deeper literature search, then open Direction 2 (DESI data).

---

## 2026-12-07 (engine mode)

The creative director approved "engine mode": terse technical records; plain English only for candidates that survive every filter. Built `experiments/engine/`, a discovery engine:
- exactly solvable model families;
- automatic exponent extraction with strict cleanliness filters;
- an integer-relation search;
- a novelty filter (`known.py`).

Protocol and filters were committed before the code. Calibration (v0) took six runs. It found and fixed four engine bugs, each recorded as a dated amendment in `PROTOCOL.md`: an over-cautious noise floor, a precision-losing running sum, a judging hole, and an offset from the k = 0 treatment. The final v0 run rediscovered the known laws blind, with zero unexplained anomalies. Next (v1): point the engine at our own hypothesis H-007 (entanglement response exponent α = z − D) in dimensions other than 3, where we have no data.

---

## 2026-12-07 (wrap-up begins). Literature search on our best candidate

The creative director chose to wrap up the project (option 1): finish the one possibly-new result and write a final summary. First step: a dedicated prior-art search. Three independent searches ran (materials physics, entanglement/emergent gravity, screening no-go), and the decisive paper was checked by reading its full text.

**Result: the "order 5 = D + 2" law is not new.** Park, Min, Hwang & Das Sarma (PRB 98, 064425, 2018) publish χ ∝ q^(d−N) and an interaction ∝ r^−(6−N) for isotropic order-N touchings. N = 5 gives 1/r by substitution. They do not mention it, but a referee would rightly call our version a corollary.
- H-007 is now marked KNOWN.
- H-008 (self-screening) is partly known: its two branches are Debye screening and the Jeans instability, and published emergent-gravity models come out screened. Its general formulation was not found, but its ingredients are standard many-body physics.
- The "entanglement does not give Newtonian behaviour in ordinary matter" finding was not found stated anywhere. It is, however, close to a direct consequence of standard susceptibility scaling.

A search agent also flagged a likely error in our *explanation* of why a plain potential gives no response. The measurement stands; the explanation is marked as doubtful in EXPERIMENTS.md.

**Consequence for the wrap-up.** There is no new result to write up as a scientific note. The planned extra checks in other dimensions are moot, because the published law already covers every dimension. The finished piece becomes the final report: an honest record of what was tried, what was learned, and where the method's limits are.

---

## 2026-12-07 (film). The project told as a two-minute animation

The creative director asked for the whole project as a visual animation: YouTube first, easy to reuse on social media, two minutes at most, no voice, tone between poetic and explanatory. Built in `animation/`.

**What it is.** One continuous shot of 4,096 points of light that keep rearranging: dust, the rebuilt sheet of space, the 3,000 tested materials, the touching energy surface, the closed wall of 1,350 tiles, the 2018 formula, the scorecard. Eight scenes, 120 seconds. Two renders: 1920 x 1080 for YouTube and 1080 x 1920 for phones. Also a live web version.

**Data rule.** Every scene is driven by experiment output (`animation/build_data.py`), and each carries an on-screen label saying which experiment it shows. The first scene needed the EXP-001 method re-run at 64 x 64 so that all 4,096 pieces could be shown: all 8,064 links recovered, none wrong; mean position error of the redrawn map 2.8 lattice spacings (the squashed sides are visible in the film and were left in). Three things are illustrations and are labelled or documented as such: the depth scale of the dent, the motion of the fading rings, and the screening/clumping motion. `animation/README.md` lists scene by scene what is measured and what is drawn.

**Changes to the plan made while building.** Cut from about 6.5 minutes to 2: the random-state contrast, EXP-004, the blind optimiser and the discovery engine are not shown. EXP-007 and 007b were merged into one wall scene. The comparison with gravity is shown by letting the sheet itself take the 1/distance shape and spring back, which reads better than a wireframe overlay.

**Limits, stated to the creative director.** The sound is a synthesised ambient bed that its author cannot hear; it is a placeholder. Visual polish was judged from still frames, not from watching motion.

**Also corrected.** The findings page still called the order-5 observation "our best candidate" for a new result. It now says it follows from Park et al. 2018.

