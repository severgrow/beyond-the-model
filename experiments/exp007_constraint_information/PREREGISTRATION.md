# EXP-007 pre-registration: is "readable from far away" made by the field's shape or by a constraint?

Written and committed **before** any EXP-007 code was run. A literature search on the same question was running in parallel when this was written; its outcome is recorded separately in `RESEARCH_LOG.md` and does not change the predictions below.

## 1. The question in plain words

Gravity and electricity share a special property: the total mass or charge inside a region can be read off from arbitrarily far away (Gauss's law). Ordinary matter does not have it. Our earlier experiments (EXP-002, EXP-004, EXP-005) found that matter alone does not produce a robust gravity-like response in entanglement. We suspect the missing ingredient is a **constraint**, a rule tying the field outside to the charge inside, rather than the 1/r *shape* of the field.

To separate the two, we put one source in a quantum superposition of two places: **a**, at the centre of a sphere, and **b**, far outside it. We then ask how well a distant region, a spherical shell of radius R around a, can tell the two branches apart. We compare fields that have the same 1/r shape but differ in whether a constraint exists.

## 2. Systems (3D cubic lattice, periodic box of side L, all exactly solvable Gaussian states)

| ID | System | Long-range static field? | Constraint? |
|---|---|---|---|
| G | Noncompact U(1) lattice gauge theory (lattice Maxwell), source = static charge | yes, 1/r² electric field | **yes**: Gauss's law, div E = charge, as an operator identity |
| S | Massless free scalar field, source = linear coupling | yes, 1/r field | no |
| P | Massive vector field (Proca, mass m), same coupling as G | no, Yukawa | no (the mass term removes Gauss's law) |
| Sm | Massive scalar (mass m) | no, Yukawa | no |

Box size L up to 48, R from 2 to about L/4, b placed at maximal distance from a.

## 3. What is computed

The two branches differ only by a classical shift δ of the field (a "coherent displacement"); the noise is the vacuum fluctuation of the field in the region, covariance V_R.

The **distinguishability** is D(R) = δᵀ V_R⁻¹ δ, computed for the field variables (E on the shell's links for G and P; φ on the shell's sites for S and Sm). This is the signal-to-noise ratio squared for the best measurement, and, because the ground-state covariance has no field-momentum cross terms, it equals the quantum Fisher information for the displacement up to a fixed convention factor. D → ∞ means the region can tell the branches apart perfectly; D → 0 means it knows nothing.

If V_R is singular along a direction in which δ has a component, D = ∞ exactly. We report that component separately, so that infinity is never just a numerical artefact.

## 4. Predictions (with confidence)

- **Q1 (G).** D = ∞ at every R. Reason: the electric flux through the sphere is an operator equal to the enclosed charge, so it has zero vacuum noise and differs by one unit between the branches. *Confidence 95%* (the only doubt is lattice and box details).
- **Q2 (S).** D(R) is finite and decays as a power law in R, not exponentially. Guess: D ~ R^(−p) with p between 1 and 3. *Confidence 65% for power-law decay; 35% that p lies outside [1, 3] or that D does not decay at all.* This is the prediction I am least sure of, and the most informative.
- **Q3 (P, Sm).** D(R) decays exponentially, with rate set by the mass. *Confidence 90%.*
- **Q4 (G, the location of the information).** If the shell's links crossing the sphere (the normal flux, i.e. the "electric centre" / edge part) are removed from the region, D for G becomes finite and small. In other words, essentially all of the constraint-carried information lives in the boundary flux. *Confidence 85%.*
- **Q5 (bridge to EXP-001/002).** The usual mutual-information diagnostic used to build geometry (pairwise mutual information between small local regions) shows nothing distinctive for G compared with S at large R. *Confidence 70%.*

## 5. What would count as a surprise

- G with D finite: the constraint is not doing what I think.
- S with D not decaying: a 1/r shape alone suffices, and H-002b's emphasis on constraints is wrong.
- G's information not concentrated in the boundary flux.

## 6. Honest framing before running

Q1 and Q3 are close to textbook (superselection of charge; Yukawa screening). The value of the experiment is in Q2, Q4 and Q5, and in putting all four in one controlled comparison tied to this project's earlier negative results. No novelty is claimed until the literature search is assessed.

## 7. Addendum (2026-12-07, after the literature search; the first Maxwell rows had already printed, matching Q1)

- **Prior art.** Q1's qualitative content is published: Giulini, Kiefer & Zeh (1994) state that Gauss's law makes Coulomb fields carry charge information to any distance. Q4 (charge information sits in the electric centre) follows from Casini-Huerta-Rosabal (2013) and Donnelly (2011). No paper found does the matched lattice comparison of Maxwell, scalar and Proca. None found takes the "most novel angle" below.
- **Correction to my framing of P.** Proca does have a constraint, div E = rho − m² A₀. So G versus P is "a constraint without a bulk term" versus "a constraint with one", not "constraint versus none". S is the genuinely unconstrained case.
- **Added robustness check (not a new prediction).** The scalar's *average* flux through a sphere also equals the source (from the static field equation); only its fluctuations differ from Maxwell. So the scalar result may depend on shell thickness and on R measured in lattice units. A width scan (w = 1 to 4) is added.
- **Next step suggested by the search (EXP-007b, to be pre-registered separately).** Build a mutual-information distance in the style of Cao, Carroll & Michalakis with and without the electric centre. Test whether a charged region becomes "adjacent" to every enclosing shell once the centre is included.
