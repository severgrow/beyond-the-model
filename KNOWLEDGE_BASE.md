# KNOWLEDGE BASE

What humanity currently knows about physical reality, from the smallest scales to the largest, and how sure we are of each piece. References are in `SOURCES.md`.

## Confidence labels used in this project

| Label | Meaning |
|---|---|
| **ESTABLISHED** | Confirmed by many independent experiments. Any future theory must reproduce it. |
| **FRAMEWORK** | A theoretical structure that is mathematically solid and passes every test so far, but whose range of validity is not fully known. |
| **ACTIVE** | Serious, peer-reviewed research where specialists still disagree. |
| **CONJECTURE** | A precise mathematical proposal without experimental support. |
| **SPECULATION** | An idea not yet sharp enough to test. |

---

## 1. The two pillars

### Quantum theory (ESTABLISHED as a predictive tool; its meaning is ACTIVE)

**What it says.** At small scales, things do not have definite properties until they interact. The theory gives only probabilities, and those probabilities are calculated from a mathematical object called the *quantum state*. Two systems can be *entangled*: their properties are linked more tightly than any pair of pre-agreed answers could explain.

**How well tested.** Extremely. Bell-type experiments with all known loopholes closed (Hensen et al. 2015) show that no theory in which distant objects carry their own independent, pre-set properties can match observations. Quantum predictions have never failed.

**Quantum field theory and the Standard Model (ESTABLISHED).** Combining quantum theory with special relativity gives *quantum fields*: particles are ripples in fields that fill space. The Standard Model describes three forces (electromagnetic, weak, strong) and all known matter particles. Its last missing piece, the Higgs boson, was found in 2012. As of 2026 the Large Hadron Collider has confirmed no particle or force beyond it; the W-boson mass anomaly reported by one experiment in 2022 was not reproduced (ATLAS 2024, CMS 2026), and the long-standing muon magnetism anomaly has largely dissolved after the 2025 theory update (Aliberti et al. 2025).

**What is not explained.** The Standard Model has roughly 26 numbers (masses, coupling strengths, mixing angles) that must be measured and put in by hand. It does not include gravity, dark matter, or an explanation for why matter outnumbers antimatter.

### General relativity (ESTABLISHED in every regime tested)

**What it says.** Gravity is not a force pulling through space; it is the bending of space and time themselves by energy and matter. Objects in free fall follow the straightest possible paths through bent spacetime.

**How well tested.** From laboratory scales to the solar system, to gravitational waves from colliding black holes (LIGO 2016) and images of black-hole shadows (EHT 2019). The loudest gravitational-wave event so far, GW250114, agrees with Einstein's theory and with Hawking's prediction that the total horizon area of black holes never decreases (LVK 2025). Different materials fall at the same rate to about 1 part in 10^15 (MICROSCOPE 2022).

**Where it fails by its own admission.** It predicts *singularities* (Penrose 1965): places inside black holes and at the beginning of the universe where its own equations stop making sense.

---

## 2. Where the pillars meet

### Black holes behave like hot objects with entropy (FRAMEWORK, very widely accepted, not directly observed)

Bekenstein (1973) and Hawking (1975) found that a black hole has a temperature and an *entropy* (a count of hidden internal arrangements) proportional to the **area** of its horizon, not its volume. This is the single most important clue we have about quantum gravity, because ordinary matter's entropy grows with volume.

- Hawking radiation from astrophysical black holes is far too faint to detect. The result rests on theory.
- In certain string-theory black holes the entropy has been reproduced by counting microscopic states (Strominger & Vafa 1996). (FRAMEWORK within string theory.)

### The information paradox (ACTIVE)

If a black hole evaporates completely into featureless heat, the information about what fell in is destroyed, which quantum theory forbids. Since 2019, calculations using only semi-classical gravity have reproduced the "Page curve" - the entropy pattern expected if information does come out (Penington 2019; Almheiri et al. 2019, 2020). What is still missing is the mechanism: *how* the information gets out, in ordinary physical terms.

### Holography (FRAMEWORK in one special setting; CONJECTURE for our universe)

In a universe with a particular negative curvature ("anti-de Sitter space"), a theory with gravity is believed to be exactly equivalent to an ordinary quantum theory without gravity living on the boundary, one dimension lower (Maldacena 1998). Within this setting:

- The amount of entanglement between boundary regions equals the area of a surface in the interior (Ryu & Takayanagi 2006).
- Removing entanglement makes space pull apart (Van Raamsdonk 2010).
- Interior space is encoded in the boundary the way data is stored in a quantum error-correcting code (Almheiri, Dong & Harlow 2015).
- Small changes in entanglement obey Einstein's equations (Faulkner et al. 2014).

**The catch.** Our universe is not anti-de Sitter; its expansion is accelerating, which makes it closer to the opposite kind ("de Sitter"). No comparably solid holographic description of our kind of universe exists. This is one of the central open problems (see `OPEN_QUESTIONS.md`, Q19).

### Is gravity quantum at all? (ACTIVE, experimentally open)

No experiment has ever seen a quantum feature of gravity. Proposals to test whether gravity can entangle two small masses (Bose et al. 2017; Marletto & Vedral 2017) have not yet been realised; laboratories can now measure the gravity of sub-milligram objects (Fuchs et al.). What such a test would prove is disputed since 2025 (Aziz & Howl 2025 and replies). A consistent theory in which gravity stays classical but becomes slightly random has been written down (Oppenheim 2023).

---

## 3. The universe at large

### The standard cosmological model, "Lambda-CDM" (FRAMEWORK, with cracks appearing)

The universe is about 13.8 billion years old, expanding, and made of roughly 5% ordinary matter, 25% dark matter and 70% dark energy (Planck 2018). This simple model fits a vast body of data. Current stress points:

| Issue | Status, December 2026 | Key sources |
|---|---|---|
| **Is dark energy changing over time?** | A hint at 2 to 4 sigma, depending on which supernova sample is included. Not a discovery. The strongest case weakened from 4.2 to 3.2 sigma after a supernova recalibration. | DESI DR2 (2025); Popovic et al. (2025) |
| **Hubble tension** (two ways of measuring the expansion rate disagree: about 73 vs 67 km/s/Mpc) | Unresolved. One distance-ladder team finds an intermediate value near 70. | Casertano et al. 2026; Freedman et al.; SPT-3G 2025 |
| **Clumpiness of matter** ("S8") | Much reduced; one survey now agrees with the early-universe value, another remains 2 to 3 sigma low. | KiDS-Legacy 2025; DES Y6 2026 |
| **Neutrino masses** | Cosmological upper limit (sum below about 0.064 eV in the simplest model) is pressing against the minimum implied by laboratory oscillation experiments. | Elbers et al. 2025; KATRIN 2025 |
| **Early massive galaxies seen by JWST** | No established contradiction; much of the tension is attributed to measurement systematics. | Krishnan & Abazajian 2026 |

("Sigma" is a measure of how unlikely a result is to be a statistical fluke. Physicists normally require 5 sigma before calling something a discovery.)

### Dark matter (existence ESTABLISHED as a gravitational effect; nature unknown)

Galaxies rotate too fast, clusters bend light too strongly, and the early-universe sound waves have the wrong pattern unless there is about five times more gravitating material than we can see. Colliding clusters show the gravity separated from the visible gas (Clowe et al. 2006). Yet decades of direct searches have found no dark-matter particle; the most sensitive detectors now see solar neutrinos instead (LZ 2025, 2026).

A puzzle inside the puzzle: in galaxies, the "extra" gravity is predictable from the visible matter alone with remarkably little scatter (McGaugh et al. 2016), and it switches on at an acceleration scale numerically close to (speed of light) x (expansion rate of the universe). Modified-gravity ideas (Milgrom 1983; Verlinde 2017) take this seriously but struggle with clusters and the early universe. Tests with wide binary stars are currently contradictory (Banik et al. 2024 vs Chae et al. 2026).

### Dark energy and the cosmological constant (existence ESTABLISHED; explanation absent)

The expansion is accelerating. The simplest description is a constant energy of empty space. Quantum field theory's natural estimate of that energy is too large by somewhere between 55 and 120 orders of magnitude, depending on assumptions (Weinberg 1989). This is often called the worst prediction in physics.

### The beginning (FRAMEWORK for the hot big bang; ACTIVE for what came before)

The hot, dense early universe is established back to the first second. A brief burst of extremely rapid expansion, "inflation" (Guth 1981), explains several features and correctly predicted the statistical pattern of the primordial ripples, but its tell-tale gravitational-wave signature has not been seen (BICEP/Keck 2021), and what, if anything, preceded it is unknown.

---

## 4. The measurement problem (ACTIVE; no consensus after a century)

Quantum theory has two rules: smooth, reversible evolution when nobody looks, and a sudden random jump when a measurement happens. It does not say what counts as a measurement. Options on the table:

- **Many worlds** (Everett 1957): no jump ever happens; all outcomes occur in branching worlds.
- **Hidden variables** (Bohm 1952): particles have definite positions guided by a wave; requires instant action at a distance.
- **Objective collapse** (Ghirardi-Rimini-Weber 1986; Diósi 1989; Penrose 1996): the jump is real and physical. This family is testable; the simplest gravity-related version is excluded (Donadi et al. 2021) and the original parameter values of the leading model were excluded in 2026 (XENON 2026).
- **Relational / information-based views** (Rovelli 1996; QBism): the quantum state describes one system's information about another, not an absolute reality.

Recent theorems sharpen the choice: if quantum theory applies to observers themselves, then at least one of "facts are absolute", "no faster-than-light influence", or "experimenters can choose freely" must go (Frauchiger & Renner 2018; Bong et al. 2020).

---

## 5. Information as a physical quantity (ESTABLISHED in thermodynamics; CONJECTURE as a foundation)

Erasing one bit of information necessarily produces a minimum amount of heat (Landauer 1961; confirmed by Bérut et al. 2012). Black-hole entropy bounds how much information any region can hold (Bousso 2002). Quantum theory can be derived from axioms about information processing (Hardy 2001; Chiribella et al. 2011). Whether information is *more fundamental* than matter ("it from bit", Wheeler 1989) remains a conjecture, though it is the working assumption behind much of modern quantum-gravity research.

---

## 6. Complexity and consciousness (ACTIVE to SPECULATION)

Physics has no accepted account of why some physical processes are accompanied by experience (Chalmers 1995). The first large head-to-head test of two leading scientific theories of consciousness found that key predictions of *both* failed (Cogitate 2025). Proposals that consciousness depends on quantum effects in the brain (Hameroff & Penrose 2014) face the objection that such effects would be destroyed almost instantly at body temperature (Tegmark 2000). This project treats consciousness as a legitimate but distant question: we do not currently see a way to make testable progress on it from fundamental physics, and we will say so rather than speculate.

---

## 7. Results produced by this project

See `EXPERIMENTS.md`. In brief (all on simplified model systems, none yet independently checked):

- The connectivity and dimension of space can be recovered from the entanglement pattern of a low-energy quantum state with no other information (reproduces and scales up known results).
- That "entanglement space" does **not** respond to a disturbance the way gravity would in the simple matter models tested.
- When a long-range field is imposed from outside, entanglement distances in gapless matter follow it faithfully; so the missing piece is generating such a field, not registering it.
- A first machine-readable map of 14 famous contradictions shows that 10 of them involve the assumption that the world is built from independent parts located in space.
