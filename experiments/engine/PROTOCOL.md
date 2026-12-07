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
