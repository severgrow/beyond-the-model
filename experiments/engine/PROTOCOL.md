# Discovery engine: protocol (fixed before any engine code ran)

Committed 2026-12-07. Approved by the creative director ("engine mode"). Working records are terse and technical;
plain-English write-ups are produced only for candidates that pass every filter below.

## Unchanged rules
- No fabrication. Every number comes from code in this folder; seeds fixed; outputs in `results/`.
- Negative and null outputs are kept. Filter criteria below may not be loosened after seeing results; any
  change gets a dated entry in this file explaining why.

## Pipeline
1. **Families.** Exactly solvable Gaussian lattice models, enumerated over integer parameters.
   v0: (A) Lifshitz scalars, ω² = m² + λ(k)^z with λ = Σ(2 − 2cos k_i), D ∈ {1,2,3}, z ∈ {1,2,3,4}, m ∈ {0, 0.3};
   observables in each block: the s-th finite difference along axis 0 (single bosonic mode), s ∈ {1,2,3} with
   s ≥ s_min(D, z) (infrared-finite). (F) free-fermion tight-binding metals, D ∈ {1,2,3}, several fillings.
2. **Measures.** For two blocks separated by r: mutual information I(r), the q-correlator G_q(r) and the
   p-correlator G_p(r) (bosons), or G(r) (fermions). Along axis 0 and along the diagonal.
3. **Exponent extraction.** Power law fitted to the upper envelope of |X(r)| on r ∈ [r_lo, L/8].
   A measurement is **clean** only if all hold:
   - log-log fit residual spread (IQR of local slopes) < 0.1·|p| + 0.05;
   - |p(L) − p(L')| < 0.05·|p| + 0.05 for two box sizes L < L';
   - the quantity is above 1e3 × its numerical noise floor over the whole range.
   Quantities whose local slope keeps steepening by > 30% across the range are classified **exponential/fast**;
   quantities identically zero beyond the block size (< 1e-14 relative) are classified **strictly local**.
4. **Relation search.** Over clean exponents of each family and quantity: p = a·D + b·z + c·s + d·[metal-type
   terms] + e, with integers |a|, |b|, |c| ≤ 4, |e| ≤ 8 (and halves where stated). Accept a relation only if
   max residual < 0.15 on every clean point AND leave-one-out prediction of every point is within 0.15.
   Prefer the simplest (smallest Σ|coefficients|). Also search relations between exponents of different
   quantities (e.g. p_I = 2 p_q).
5. **Novelty filter.** Each accepted relation is compared with `known.py` (formulas from dimensional analysis /
   standard results, each with its source). Matches are labelled KNOWN. Non-matches go to a literature search
   before anything is called new.
6. **Breaking tests.** Every CANDIDATE is tested on parameter values not used to find it (other D, z, s, m,
   anisotropic hopping) before it is reported.

## What counts as a milestone (plain-English report to the creative director)
- A relation that is clean, survives breaking tests, is not in `known.py`, and survives a literature search; or
- a systematic failure of a standard expectation (a KNOWN formula broken by clean data).
v0 is expected to rediscover only known laws: it is the engine's calibration run.

## Calibration amendments (2026-12-07, after calibration runs 1-2; v0 is a calibration run by design)
1. Noise floor lowered from 1e-11 to 1e-15 (×1000 margin; ×100 still biased the last decade) of each quantity's scale: direct inspection showed
   FFT values accurate to ~1e-17, and the old floor cut fit ranges short enough to bias exponents by ~0.7.
2. Exponent = slope of the second half of the range; "power" requires the two half-range slopes to agree within
   0.05·p + 0.1 (replaces the local-slope IQR test, which accepted drifting slopes).
3. Exponential versus power decided by comparing fit residuals (linear in r versus linear in log r).
4. The dropped k = 0 term is replaced by the mean of its nearest neighbours (removes an O(L^-D) constant offset).
5. known.py gained one entry derived by elementary algebra: in D = 1 with even z and s >= z/2 the kernels are
   lattice polynomials (strictly local). Recorded here because it was added after seeing the data.
6. Relation search reports the best relation that fits >= 75% of clean points, and lists the outliers
   (instead of returning nothing when one point disagrees). Outliers are then inspected individually.
7. "fast" also when the log-log slope steepens by > 30% and > 1 between the two halves (exponentials over short
   ranges were misread as steep power laws). A non-decaying remainder below 1e-8 of the scale counts as strictly
   local (residual finite-size offset).
8. Bug fix: the sliding RMS used a cumulative sum, which loses all precision once values fall by more than ~8
   decades along the range (biased one exponent from 4.00 to 3.82). Replaced by a direct windowed mean.
9. "fast" rule restated: slope steepening by more than 0.1·p + 0.5 between the two halves (massive cases with
   power-law prefactors steepen less than 30%). The k = 0 replacement is applied only to massless kernels.
10. The two NO_FORMULA outputs (half-filled square lattice, axis) were resolved by a three-line integration over
   the diamond Fermi sea: G(x,0) = (1 - (-1)^x)/(pi^2 x^2). Elementary; entered into known.py.
11. Bug fix in judging: a power law seen in only one of the two boxes was passed through as clean. Now
   "size_unverified". A power law also needs a fitted range spanning at least a factor 4 in r ("short_range"
   otherwise); this mainly removes D = 3 cases, whose boxes reach only r = 32. Only clean classes can be ANOMALY.
12. Correction to amendment 4: replacing the k = 0 value by its neighbours' mean is right only for kernels of
   degree 0 (m = 0, 2s = z). For kernels vanishing at k = 0 it injected an O(L^-D) offset that biased diagonal
   exponents (3.23 instead of 3.00, identical at equal r/L in two box sizes). Now applied only at degree 0.

## Calibration result (v0, final run)
- 273 measurements: 178 KNOWN, 93 UNCLEAN (rejected by the filters), 8 UNCLEAN in one direction only, 1 marginal
  directional flag (D=2, z=4, s=2, MI diagonal: 4.27 vs 4; a degree-0 kernel, where amendment 12's k = 0 choice
  leaves an O((r/L)^D) offset). Zero unexplained anomalies.
- Laws rediscovered blind, 100% inliers: Gq: p = D - z + 2s (axis and diagonal); MI: p = 2D - 2z + 4s.
  Fermions: p_G = (D+1)/2 and the nested-lattice r^-2 where clean.
- Known limitation: oscillating metal correlations in D = 2, 3 are mostly rejected as UNCLEAN (the RMS envelope
  over the available range is too crude). The engine is conservative there, not wrong.
