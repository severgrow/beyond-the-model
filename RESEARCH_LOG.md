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
