# EXP-007b pre-registration: where does Gauss's law keep its information, and can "space from entanglement" see it?

Written 2026-12-07, **before any EXP-007b code was written or run**. Builds on EXP-007 (a closed shell around a superposed charge can tell the branches apart perfectly in Maxwell theory, not in scalar theory).

## 1. The question in plain words

EXP-007 showed that a whole closed wall around a charge always "knows" the charge. This experiment asks *how* that knowledge is stored, and whether the method we used in EXP-001 to build space from entanglement (comparing small pieces two at a time) can ever see it.

Analogy: a secret split among many people. Each person alone knows almost nothing; everyone together knows it perfectly. We suspect Gauss's law stores charge information this way: a single small piece of the wall knows little, the complete wall knows everything. If so, any method that compares only *pairs of small pieces* (as EXP-001 and the Cao-Carroll-Michalakis "space from Hilbert space" programme do) is blind to it by construction.

## 2. Systems and definitions

3D periodic cubic lattice of side L. Ground states of free fields (exact, Gaussian):
- **Maxwell** (noncompact U(1) gauge field; Gauss's law exact).
- **Scalar** (massless, regulator mass m0 = 1e-3; same 1/r profile, no constraint). Control.
- **Proca** (m = 0.5) and **massive scalar** (m = 0.5): short-range controls where needed.

For a set S of links (Maxwell), two choices of "what an observer in S can measure":
- **EC (electric centre, Casini-Huerta-Rosabal 2013):** all electric fields on S, and all gauge-invariant magnetic variables inside S (closed loops of S). The electric-field combinations that commute with every loop form the **centre**: these are classical variables, the partial fluxes through the region's boundary.
- **NC (no centre):** only the loops and their conjugate electric loop variables. This algebra is a full quantum system with no classical part.

For EC the entropy is S = H(centre) + S(quantum part given the centre), with H a differential (continuous) Shannon entropy. Mutual information is well defined whenever the centres of A, B and A∪B add up (regions that share no vertex); when they do not, we report it separately.

Charged state: one static charge in an equal mixture or superposition of positions a (origin) and b (far corner). For a region R, the information about "which branch" is measured by D = δᵀV⁻¹δ (EXP-007) and by the exact Holevo/mutual information χ in bits where the region's variables commute (closed surfaces, patches of surfaces).

## 3. What is computed

- **Part 1, vacuum geometry.** Cells = 3×3×3 blocks (each link belongs to the cell of its starting site). Mutual information I(cell₀ : cell_r) for EC, NC and the scalar, for all displacements r.
- **Part 2, where the charge information lives.**
  - (a) A single distant cell: D(r) for EC, NC, scalar.
  - (b) A closed lattice surface around a: χ (should be exactly 1 bit for EC).
  - (c) **Secret-sharing curve:** the observer holds only a fraction f of the surface's links, either a contiguous patch (the surface minus a polar cap "hole") or a random subset. D(f) and χ(f), for Maxwell and the scalar (thin spherical shell of sites).

## 4. Predictions (with confidence)

| ID | Prediction | Confidence |
|---|---|---|
| P1 | NC sees nothing of any static charge: D_NC = 0 (machine precision) for every region. (A Coulomb field has zero circulation; NC holds only circulations.) | 99% (essentially a theorem; a code check) |
| P2 | A closed surface, EC: χ = 1 bit at every radius. Every proper subset: χ < 1 bit. | 95% |
| P3 | Contiguous patches: D diverges as the hole closes, D ∝ n_hole^(−γ), with γ ∈ [0.5, 1.5] (n_hole = number of missing links). | 70% |
| P3b | At equal fraction f ∈ [0.5, 0.98], a contiguous patch knows more than a random subset: χ_contig(f) > χ_random(f) (averaged over 5 random subsets). | 70% |
| P4 | Scalar: no threshold. The full shell has finite D, and D(f = 1)/D(f = 0.95) < 1.3. | 85% |
| P5 | Single distant cell: D_EC ∝ r^(−p) with p ∈ [3, 5]; scalar cell D ∝ r^(−p) with p ∈ [1.5, 2.5]. So *locally* the scalar is more readable at a distance than Maxwell, the reverse of the global picture. | 75% |
| P6 | Vacuum: EC mutual information is infinite for cells whose union contains a vertex's complete set of links (face neighbours), finite otherwise; NC and scalar finite everywhere. | 85% |
| P7 | Vacuum, long distance (non-touching cells): EC and NC decay with exponents in [−10, −6]; scalar in [−5, −3]. | 60% |
| P8 | Exploratory (no confidence): the ratio I_EC / I_NC at long distance. | — |

## 5. What would count as a surprise

- χ(closed surface) ≠ 1 bit for EC; or NC seeing a static charge (would mean a bug or a misunderstanding).
- No divergence as the hole closes (P3), or random subsets doing as well as contiguous patches.
- The scalar showing a threshold at f → 1.
- Long-distance vacuum MI differing in *exponent* between EC and NC.

## 6. Honest framing before running

- P1, P2 and P6 follow from Gauss's law almost by definition. They are checks of the code and of the interpretation, not discoveries.
- That gauge-theory entanglement depends on the choice of centre, and that the electric centre carries the boundary flux, is established (Casini, Huerta & Rosabal 2013; Donnelly 2011; Soni & Trivedi 2015; Lin & Radicevic 2018; Casini, Huerta, Magán & Pontello 2019). That charge information is not available in any part of a boundary short of the whole is close to arguments of Harlow & Ooguri on symmetries and quantum error correction (to be checked).
- What we have not found in the literature (search to be repeated after running): (i) a quantitative "secret-sharing curve" for Gauss's law (P3, P3b) with a matched unconstrained control; (ii) the explicit statement that pairwise-cell entanglement geometry is blind to constraint-carried information even when the centre is included (P5 with Part 2b). If either exists, our result is a replication.
- Realistic outcome: a clear, quantitative illustration. A small chance (our estimate: 15-25%) that the secret-sharing exponent or the local-versus-global reversal is worth a short note.
