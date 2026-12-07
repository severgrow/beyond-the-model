# EXP-005 pre-registration: the search for a gravitating material

Written and committed **before** any of the search runs (F1-F4) were executed. Only the score validation (`validate.py`) had been run when this file was committed.

## 1. The question

Is there any local quantum system whose entanglement-defined geometry responds to a disturbance the way Newtonian gravity does, and if so, what do such systems have in common?

## 2. The score (fixed before searching)

**What is measured.** A static wave-shaped disturbance cos(q x) V is applied. We record A(q): the change in entanglement length of the links running across the wave (transverse links), summed over the two transverse directions.

**Why transverse links.** Changing coordinates (relabelling points) can produce or remove changes in lengths along the wave, but not across it. In the language of general relativity, A(q) equals the linearised spatial curvature (Ricci scalar) divided by q². This is the part of the response that carries a mass. See `MATHEMATICAL_FRAMEWORKS.md` section 2.4.

**What "Newtonian" means.** For Newtonian gravity A(q) ~ 1/q² at long wavelength. That is a 1/r tail in real space and a non-zero total mass. The index alpha is defined so that alpha = 2 is exactly Newtonian.

**Acceptance rule.** A system counts as Newtonian only if all of these hold:

- |alpha - 2| ≤ 0.3, separately at L = 32 and at L = 48, using the four longest wavelengths.
- The response has the same sign at all four wavelengths.
- The out-of-phase part is at most 20% of the in-phase part.
- The "mass" estimated at the longest wavelength changes by a factor between 0.7 and 1.4 from L = 32 to L = 48.
- The response is above a numerical floor of 1e-8.

**Validation, before searching.** The score was checked on 14 controls.

- Rejected, correctly: insulators, a metal (Friedel tail ~ r^-3), a screened response, synthetic 1/r^3 and 1/r^2 tails, and cases with no response.
- Accepted, correctly: an exact Poisson response, and a metal sitting in an *imposed* 1/r field.

All 14 are now classified correctly. One control label was corrected after the first validation run:

- **What happened.** An insulator in an imposed field that couples to sigma_z had been labelled "expected: not Newtonian", and the score accepted it.
- **Why the label was wrong.** sigma_z is not conserved in that insulator, so a uniform field of that kind changes its state, and the insulator follows the potential itself.
- **What is corrected.** My EXP-004 lesson that "insulators only feel the slope" is true only for a field that couples to a conserved quantity. The score itself was not changed.

Results: `results/validation.json`.

**Known limitations of the score.**

- It tests the static, linear, long-wavelength response only.
- It does not test the equivalence principle (that every kind of energy gravitates equally) or anything about time.
- A system whose screening length is longer than the box looks Newtonian (control S2 would pass if its screening length exceeded about 50 sites). This is why two box sizes are required.

## 3. Families searched

All are non-interacting fermions with finite-range hopping, so every system is local. Each comes with the disturbances V listed below.

| Family | What | Size |
|---|---|---|
| **F1** random materials | 1 to 4 orbitals per cell, random hoppings of range ≤ 2 (complex or real), random filling. V = identity (a potential) and V = random. | 3000 materials |
| **F2** band touchings | Two bands meeting at one point with energy ~ ±\|k\|^n, n = 1 to 7. Variants: particle-hole asymmetric ("tilt"), and with a lower-order term added that spoils the fine tuning. | designed |
| **F3** blind optimisation | 4-band cubic-symmetric materials with 40 free parameters, optimised by an evolution strategy to bring alpha to 2. The optimiser is told nothing except the score. | 4 independent runs |
| **F4** back-reaction | For F1 and F2 systems: add a field obeying Gauss's law (lattice Poisson kernel), sourced by the same conserved charge it couples to, repulsive or attractive, at mean-field (RPA) level. | derived from F1, F2 |

## 4. Predictions, with confidence, written before running

**P1 (F1).** No random local material passes the Newtonian test. alpha clusters at or below about 0.5. *Confidence 95%.*

**P2 (F2).** alpha ≈ n − 3 for a touching with energy ~ |k|^n. This follows from the scaling argument that static susceptibilities go as q^(D−z) with D = 3 and z = n, so n = 5 (= D + 2) should pass the Newtonian test. *Confidence 60%.* Ways it could fail:

- the entanglement observable may not respond at linear order when particle-hole symmetry is present (hence the tilt variant);
- anisotropy;
- finite-size effects at very flat dispersion.

**P2b (F2).** Adding a lower-order term to the n = 5 touching destroys the Newtonian behaviour at long wavelengths, with alpha falling towards −2 below a crossover scale. In other words, the effect needs fine tuning. *Confidence 85%.*

**P3 (F3).** The blind optimiser raises alpha well above the generic value. The best of four runs reaches alpha ≥ 1.5. Its winners achieve this by flattening a band touching at the Fermi level (effective n ≥ 4), not by some other mechanism. *Confidence 50%.* Alternatives, with my odds:

- the optimiser stalls below alpha ≈ 1 (30%);
- it finds a different mechanism (20%).

Any winner must survive the two-size test, which is designed to catch finite-size mimicry.

**P4 (F4).** Feeding the response back through a Gauss-law field never produces a stable Newtonian response:

- repulsive coupling to a compressible medium: screened (alpha ≈ 0);
- incompressible medium coupled to a conserved charge: insensitive (alpha ≈ 0);
- attractive coupling to a compressible medium: unstable (Jeans-type collapse);
- even the n = 5 touching: screened back to a constant.

*Confidence 70%.*

## 5. What would count as a surprise

- Any F1 material passing.
- A blind F3 winner with no flat band touching.
- A stable Newtonian response in F4.

Any of these will be attacked as a probable bug or loophole before it is believed.
