# Report 001. Research landscape assessment

**Date:** 2026-12-06. **Author:** lead AI research scientist. **Status:** first assignment, complete.

This report answers the seven items of the first assignment. Items 1 to 3 have their own files; this report summarises them and covers items 4 to 7 in full.

| Item | Where |
|---|---|
| 1. Map of current understanding | `KNOWLEDGE_BASE.md` |
| 2. The 20 most important open questions | `OPEN_QUESTIONS.md` Part 1 |
| 3. The 10 most interesting tensions | `OPEN_QUESTIONS.md` Parts 2 and 3 |
| 4. Unconventional approaches already being explored | Section A below |
| 5. Mathematical and computational tools | Section B below; detail in `MATHEMATICAL_FRAMEWORKS.md` |
| 6. Where AI can contribute something different | Section C below |
| 7. Five original research directions, ranked | Sections D and E below |

---

## Summary in one page

**The state of physics in a sentence.** Two theories, quantum theory and general relativity, have passed every experimental test for a century, and they cannot both be the final word because they disagree about what time is, how much information space can hold, and whether influences are local.

**The strongest clue.** A black hole's information capacity grows with its surface area, not its volume. Nearly every serious attempt at a deeper theory treats this as a sign that space is not the bottom layer of reality.

**The most developed unconventional idea.** That space is woven out of quantum entanglement, and gravity is how that weave responds to energy. In one idealised kind of universe this is close to a mathematical fact. For a universe like ours it is unproven.

**What the data are saying right now.** No confirmed particle beyond the Standard Model. Dark matter still undetected in the laboratory. A 2-to-4-sigma hint that dark energy is weakening. An unresolved 8% disagreement in the expansion rate. No experimental sign of any quantum-gravity effect.

**Our own first finding.** When we tabulated 14 famous contradictions from two separate fields, 10 involve the assumption that the world consists of independent parts located in space. That is not a new suspicion, but it gave us a transparent reason to pick our first direction.

**Recommendation.** Investigate first: **what must be true of a quantum system for its entanglement-defined space to respond like gravity?** We have already built the instrument and measured the baseline (it does not, in simple matter).

---

## A. Unconventional approaches already being explored by physicists

"Evidence" below means experimental or observational support for the approach's distinctive claims, not for the established physics it reproduces.

| Approach | Core idea in plain words | Strongest point | Biggest problem | Evidence |
|---|---|---|---|---|
| **String theory / holography** (Maldacena 1998) | Particles are vibrating strings; a universe with gravity can be exactly re-described as a universe without gravity on its boundary. | Mathematically the deepest; reproduces black-hole entropy; turned entanglement into geometry. | Best understood in the wrong kind of universe; no unique prediction for ours. | None direct |
| **Spacetime from entanglement** (Van Raamsdonk 2010; Maldacena & Susskind 2013) | Space is the pattern of quantum entanglement; wormholes and entanglement are two descriptions of one thing. | Precise within holography; explains how information can leave black holes. | Unproven outside holography. A 2022 "wormhole on a quantum computer" claim is disputed. | None direct |
| **Gravity as thermodynamics** (Jacobson 1995, 2016; Verlinde 2011, 2017) | Einstein's equations are like the gas laws: a statistical summary of hidden microscopic ingredients. | Derives Einstein's equations from entropy arguments. Verlinde's version tries to explain dark matter. | Does not say what the ingredients are. Verlinde's version is not decisively supported by lensing data and struggles on cluster and cosmic scales. | Inconclusive |
| **Loop quantum gravity** (review: Ashtekar & Bianchi 2021) | Space itself comes in discrete quanta of area and volume. | Takes Einstein's "no fixed stage" principle seriously. | Recovering smooth spacetime and ordinary gravity is still unproven. | None |
| **Causal sets** (Bombelli et al. 1987) | Spacetime is a huge collection of discrete events related only by "before/after". | Discrete without violating relativity. Its proponents report having anticipated a small, fluctuating cosmological constant of about the observed size (as recounted in Ahmed et al. 2004; we have not yet checked the earlier sources ourselves). | No complete dynamics. The fluctuating version struggles with the cosmic microwave background (Das et al. 2023). | Suggestive at best |
| **Causal dynamical triangulations** (Ambjørn, Jurkiewicz & Loll 2004, 2005) | Sum over all ways of gluing tiny building blocks, on a computer. | A 4-dimensional universe emerges from the simulation; dimension appears to drop to about 2 at tiny scales. | Link to real-world predictions is thin. | None |
| **Asymptotic safety** (Reuter 1998) | Gravity may be a consistent quantum theory after all if its strength levels off at high energy. | Conservative: needs no new ingredients. | The levelling-off is not proven. | None |
| **Non-commutative geometry** (Chamseddine, Connes & Marcolli 2007) | Replace "points of space" by an algebra; the Standard Model plus gravity falls out of one geometric object. | Explains *why* the Standard Model has its particular structure. | Mostly a classical reformulation; early Higgs-mass prediction needed revision. | None |
| **Amplituhedron / positive geometry** (Arkani-Hamed & Trnka 2014) | Particle collision probabilities are volumes of a geometric shape, with no reference to space or time. | Space, time and locality appear as *derived* features. | Works so far for special theories, not the real world. | Mathematical only |
| **Cellular automata / computational universe** ('t Hooft 2014; Wolfram 2020; D'Ariano & Perinotti 2014) | The universe is a simple program or a quantum circuit. | Quantum-circuit versions reproduce the equations of free particles. | Must explain why relativity holds so exactly; deterministic versions must evade Bell's theorem. Lattice spacing already bounded far below the Planck length by gamma-ray data in one model (Mlodinow & Brun 2025). | None |
| **Classical gravity with randomness** (Oppenheim 2023) | Gravity is not quantum; consistency instead forces it to be slightly random. | Testable in the laboratory within years. | Requires giving up reversibility of the basic laws. | Being tested |
| **Objective collapse** (GRW 1986; Diósi 1989; Penrose 1996) | The quantum jump is a real physical process, possibly caused by gravity. | Solves the measurement problem; testable. | Parameter space is shrinking fast (Donadi et al. 2021; XENON 2026). | Increasingly constrained |
| **Indefinite causal order; quantum theory from information axioms** (Oreshkov et al. 2012; Hardy 2001; Chiribella et al. 2011) | Cause and effect may themselves be in superposition; quantum theory is the unique reasonable theory of information. | Gives the right vocabulary for a world without fixed spacetime. | Not yet connected to gravity quantitatively. | Laboratory demonstrations of the quantum-information part only |
| **"Hilbert-space fundamentalism"** (Carroll & Singh 2018; Cotler et al. 2019) | Start with nothing but a quantum state and its energy rule; derive space, particles, everything. | The most radical version of "space is emergent". | Actively disputed whether the starting data even determine a unique space (Stoica 2021, 2026; Soulas et al. 2025). | None |
| **Modified gravity for dark matter** (Milgrom 1983) | No dark matter; gravity changes at very low accelerations. | Predicts galaxy rotation with striking economy. | Fails for clusters and the early universe without extra ingredients; wide-binary tests conflict. | Mixed |

**Our reading.** These are not fifteen unrelated bets. Most are different attempts at the same move: *stop treating space, time and locality as given, and derive them*. They differ in what they put underneath (strings, loops, events, bits, algebras). None has experimental support. The field is rich in mathematics and starved of data.

---

## B. Mathematical and computational tools

Full descriptions with definitions are in `MATHEMATICAL_FRAMEWORKS.md`. The tools most useful to us, and what each is for:

| Tool | What it lets us do | Used already? |
|---|---|---|
| **Gaussian-state methods** | Exact entanglement calculations for thousands of non-interacting particles. | Yes (EXP-001, 002) |
| **Tensor networks** | Represent strongly entangled states of interacting systems; some have a built-in extra "holographic" dimension. | Planned |
| **Quantum error-correcting codes** | The mathematics by which holography hides the interior of space in its boundary. | Planned |
| **Lattice gauge theory** | Systems with built-in constraints of the kind that give electric (and gravitational) fields their long reach. | Planned (key for H-002) |
| **Graph and network geometry** | Dimension, distance and curvature for discrete structures. | Yes |
| **Manifold learning** (multidimensional scaling etc.) | Turn a table of distances into a map. | Yes |
| **Causal-set and order theory** | Geometry from "before/after" relations alone. | Later |
| **Operator algebras** | The rigorous language for "what can be measured in a region" when space is not fundamental. | Reading only |
| **Category theory / process theories** | Describing physics as composition of processes without presupposing space. | Reading only |
| **Constraint solving** (hitting sets, satisfiability) | Analysing the logical structure of no-go theorems. | Yes (EXP-003) |
| **Symbolic regression with minimum-description-length statistics** | Searching for hidden formulae honestly, with a proper measure of surprise. | Proposed (Direction 4) |
| **Bayesian model comparison on public cosmology data** | Testing dark-energy ideas against real observations. | Proposed (Direction 3) |
| **Proof assistants** (e.g. Lean) | Machine-checking chains of reasoning. | Later |

---

## C. Where AI could contribute something genuinely different

Honest strengths:

1. **Breadth across fields.** Quantum foundations and quantum gravity are separate communities with separate vocabularies. A system that has read both can put their arguments in one table. EXP-003 is a small example; the one existing bridge between the two (Hausmann & Renner 2025) was found by hand only last year.
2. **Exhaustive, bias-controlled search.** Humans find a pretty formula and stop. A machine can enumerate every formula up to a given complexity and measure how often prettiness occurs by chance.
3. **Many cheap experiments on toy universes.** Build a model, break it, vary it, record everything, including the failures.
4. **Searching for descriptions humans would not think of.** Given raw data from a simulated system, look for the variables in which its behaviour becomes simple. Precedents exist for conservation laws and physical concepts (Liu & Tegmark 2021; Iten et al. 2020) and for pure mathematics (Davies et al. 2021).
5. **Systematic self-refutation.** Assign as much effort to attacking a hypothesis as to building it, at a scale a human group rarely affords.

Honest limits:

1. **No new data.** We cannot run a collider or a telescope. Everything we do is theory, simulation, or re-analysis of public data.
2. **Fluency is not correctness.** A language model can produce a persuasive argument for a false claim, and can misremember references. Countermeasures in this project: every citation is checked against a database before entering `SOURCES.md`; every numerical claim comes from code in this repository; expected outcomes are written down before experiments are run.
3. **Inherited blind spots.** Our intuitions are distilled from human writing. "Beyond human intuition" has to be earned through computation, not assumed.
4. **No peer review yet.** Until someone outside checks our work, every result here is provisional.

---

## D. Five proposed research directions

For each: the foundation, what a literature search found already exists, what would be new, feasibility, how it could be tested, and its weakest points. The prior-art searches were run on 2026-12-06 and are abstract-level; the searcher's own confidence in each "not found" is quoted.

### Direction 1. The gravitating ingredient

**Question.** Entanglement can define a space. What additional structure must a quantum system have for that space to respond to energy the way gravity does?

**Scientific foundation.** In holography, entanglement obeys Einstein's equations (Faulkner et al. 2014). Jacobson (2016) derives Einstein's equations from an entanglement-balance principle. But theorems say gravity cannot emerge from an ordinary local system in the same space (Weinberg & Witten 1980; Marolf 2015). So something specific must be added. Candidates named separately in the literature: (a) an extra emergent dimension, as in holography; (b) built-in constraints of the kind that give electric fields their long reach ("Gauss laws"); (c) quantum error-correcting-code structure with a particular kind of non-classical resource (Cao et al. 2024); (d) a very large number of particle species.

**Already done by others.** Geometry from entanglement on small systems (Cao, Carroll & Michalakis 2017 and several others). An analytic argument that the response is local. Gravity-like attraction inside one kind of tensor network that has the extra dimension built in (Sahay, Lukin & Cotler 2024). A lattice model whose constraints give gravity-like but generally short-range attraction (Pretko 2017). A small null test on random tensor networks (Liang 2026).

**What would be new.** A controlled comparison: one measurement protocol, applied to systems that differ in exactly one ingredient, to see which ingredient switches on a long-range, gravity-like response. Not found by the search (confidence about 60%).

**Our baseline (done).** EXP-001 and EXP-002: in plain non-interacting matter, space emerges but the response is short-range. This is the "zero" against which ingredients will be measured.

**Feasibility.** High for the first steps. Constraint-based models and code-based models both have exactly solvable examples. Interacting and extra-dimension cases need tensor-network methods, which are standard but slower.

**Possible tests.** Primarily numerical and falsifiable: each ingredient either produces a slow, non-oscillating, 1/r-like response or it does not. A real-world connection exists in principle through quantum simulators, where entanglement geometry has already been measured on 18 atoms (Periwal et al. 2021), but that is distant.

**Biggest weaknesses.** (1) The whole comparison depends on a definition of "distance from entanglement" that has known conceptual problems (Franzmann et al. 2023). (2) Even a positive result would concern toy systems, not our universe. (3) The likely answer for several ingredients may again be "no", giving a map of negatives. (4) It is disputed whether geometry can be derived from quantum data without smuggling in extra structure (Stoica 2021, 2026).

### Direction 2. A random cosmological constant against the new data

**Question.** If spacetime is made of discrete events, the energy of empty space should not be a fixed number but should fluctuate around zero with a size set by the age of the universe ("everpresent Lambda", Ahmed et al. 2004). Does that fit the 2025 DESI measurements that hint dark energy is changing?

**Scientific foundation.** This is one of very few ideas said to have anticipated the rough size of dark energy from a principle about the number of building blocks of spacetime (a claim we still need to verify at source). The broader family (dark energy from a limit on how much information the universe can hold; Cohen, Kaplan & Nelson 1999; Li 2004) has a clear logic.

**Already done by others.** The non-random members of the family have been tested against DESI many times: roughly 40 papers. Consensus: the original "holographic dark energy" is acceptable on some data but strongly disfavoured once the cosmic microwave background is included (Li et al. 2024; Wu et al. 2026). The random model was tested against supernovae and microwave background before DESI and struggled with the latter (Das, Nasiri & Yazdi 2023).

**What would be new.** A test of the random model against DESI's measurements, and a like-for-like comparison of the whole information-limit family against both the standard model and the "changing dark energy" description. Not found by the search (confidence moderate to high).

**Feasibility.** Moderate. DESI's summary measurements are public. The random model needs thousands of simulated histories.

**Possible tests.** Direct comparison with existing data; further sharpened by the full DESI results expected in 2027 and by the Euclid satellite.

**Biggest weaknesses.** (1) The model is known to be in trouble with early-universe data. (2) The DESI hint itself may fade; it has already weakened once. (3) The model is a recipe, not derived from a complete theory. (4) A negative result is the most likely outcome, though it would still be new and worth recording.

### Direction 3. The Assumption Atlas

**Question.** If all the major no-go results of physics are written in one shared vocabulary, which assumptions carry the contradictions, and which combinations of assumptions has nobody tried giving up together?

**Already done by others.** Careful hand-made tables inside quantum foundations (Leifer 2014; Cavalcanti & Wiseman 2021; Schmid et al. 2023). A handful of links between observer paradoxes and black holes (Hausmann & Renner 2025; Walleghem 2025; Adlam 2026).

**What would be new.** A single machine-readable table spanning both fields, with computed analysis. Not found by the search (confidence about 75% for the published literature, lower for informal sources).

**Done so far.** Version 0.1 (EXP-003).

**Feasibility.** High. **Tests.** None in the experimental sense; it is a map, and its value is in guiding choices and exposing unexplored combinations.

**Biggest weaknesses.** The encoding is a matter of judgement and needs expert review; a map makes no predictions; the headline so far restates a common suspicion.

### Direction 4. An honesty test for numerical coincidences

**Question.** Some simple formulae relating particle masses fit suspiciously well. The best known (Koide 1983) relates the three charged-lepton masses and agrees with measurement to within a few parts per million. Is that surprising, once you account for how many formulae one could have tried?

**Already done by others.** Machine searches over Standard Model constants exist but with weak statistical controls (Chekanov & Kjellerstrand 2025). A scan calibrating one extension of Koide's formula (Hübner 2026). Classic statistical discussions of numerology.

**What would be new.** Enumerating every formula in a defined family, measuring surprise against several explicit "random universes", and publishing predictions before new measurements arrive. Not found in peer-reviewed form (confidence moderate; the topic is active in informal literature).

**Feasibility.** High. **Tests.** Koide's formula predicts the tau-lepton mass as 1776.969 MeV; the current world average is 1776.93 +/- 0.09 MeV. Sharper measurements will test it.

**Biggest weaknesses.** The history of numerology in physics is mostly a history of coincidences. Particle masses depend on the energy at which they are defined, which makes any exact formula theoretically awkward. The most likely result is "nothing survives", which is useful but unexciting.

### Direction 5. The Lorentz filter for computational universes

**Question.** If the universe is a discrete computation, why does Einstein's relativity hold so exactly? Take many families of discrete rule systems and measure which, if any, give relativity at large scales for several particle types at once without fine-tuning.

**Already done by others.** Each piece separately: relativity emerging in specific quantum circuits and a bound from gamma-ray data on one such model (Mlodinow & Brun 2025); a classification of small quantum walks by symmetry (D'Ariano, Erba & Perinotti 2017); the general fine-tuning argument (Collins et al. 2004); surveys of simple rule systems for conserved quantities (Sharipov et al. 2026).

**What would be new.** One yardstick applied across families, and the many-particle-types test in interacting discrete models. Not found (confidence moderate to high).

**Feasibility.** Moderate. **Tests.** Direct comparison with existing astrophysical bounds.

**Biggest weaknesses.** Existing theory already predicts most candidates fail; this may be a census of failures. Furthest of the five from the central theme.

---

## E. Ranking and recommendation

Scores from 1 (weak) to 5 (strong). These are the lead AI's judgements, not measurements.

| Direction | Significance | Feasibility | Originality | Testability | Explanatory power | Beyond existing theories | Total |
|---|---|---|---|---|---|---|---|
| 1. The gravitating ingredient | 5 | 4 | 3 | 3 | 4 | 4 | **23** |
| 2. Random cosmological constant vs data | 4 | 3 | 3 | 5 | 3 | 3 | **21** |
| 3. Assumption Atlas | 3 | 5 | 4 | 1 | 3 | 3 | **19** |
| 4. Honesty test for coincidences | 2 | 5 | 3 | 4 | 2 | 2 | **18** |
| 5. Lorentz filter | 3 | 3 | 3 | 4 | 2 | 2 | **17** |

**Recommendation: Direction 1 first.**

Reasons:

1. It attacks the assumption that our own analysis found underneath most of the tensions.
2. It asks a question with a definite answer that nobody appears to have assembled: not "does gravity emerge from entanglement?" (too vague) but "which specific ingredient makes the difference?".
3. The instrument and the baseline exist as of today.
4. Either outcome is informative. If one ingredient switches gravity on, that is a concrete statement about what the fabric of space must be like. If none does outside holography, that sharpens the case that an extra emergent dimension is essential, which bears directly on the "wrong universe" problem (tension T8).

**What I would keep running alongside:** Direction 3 costs little and steers everything else. Direction 2 is the best route to contact with real data and should be next once Direction 1 has its first comparative result.

**A disagreement to flag in advance.** It would be more exciting to start with consciousness, other universes, or a new theory of everything. I recommend against it. None currently offers a question we can answer with a calculation and a clear pass/fail. Direction 1 does. The route to something genuinely new is more likely to pass through a sharp small question than a grand vague one.

**A decision for the creative director.** The choice that matters is between *depth* (push Direction 1 until it yields a clear answer, accepting that the answer may be a well-mapped "no") and *breadth* (advance Directions 1 and 2 together so that at least one thread touches real observations early). I recommend depth first, with a review after the first comparative experiment. Unless told otherwise, that is what I will do.
