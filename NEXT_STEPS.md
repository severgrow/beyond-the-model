# NEXT STEPS

Prioritised roadmap. Updated at the end of every work session. Last update: 2026-12-07.

## Status: wrapping up (decided 2026-12-07)

The creative director chose to wrap the project up. The literature search found that our best candidate result follows from a 2018 paper, so there is no scientific note to write. What exists as finished, presentable work:

- **The film** (`animation/`): the whole project in two minutes, in 16:9 and 9:16, plus a live web version.
- **The findings page** (`docs/index.html`): plain-English summary, corrected to say the order-5 result is not new.

Still open, for the creative director to decide:

1. Feedback on the film (pacing, wording of captions, look, sound). The sound is a synthesised placeholder; real music would lift it.
2. A final written report of about five pages (not yet written).
3. Whether to make the repository, the page and the film public, and how to word the credits.

The roadmap below is kept as a record of where the research stood. Nothing in it is scheduled.

## Now: Direction 1, narrowed to "constraint-carried information"

**Where we are (2026-12-07).**
- EXP-005 showed that a gravity-shaped 1/r entanglement response *can* come from plain local matter, but only fine-tuned, and the medium then screens or destabilises it.
- The property of gravity that ordinary matter lacks is that a source is readable from arbitrarily far away. That comes from a constraint (Gauss's law).
- EXP-007 confirmed this; EXP-007b showed the information is global (closed surfaces only), so pairwise entanglement geometry is blind to it.

| Step | What | Why | Pass / fail |
|---|---|---|---|
| ~~EXP-004~~ done | Imposed 1/r field | Can entanglement carry the shape? | Yes |
| ~~EXP-005~~ done | Search for a gravitating material (4 families, pre-registered) | Can matter generate it? | Only fine-tuned and self-screening |
| **EXP-007** (done: Q1-Q4 held, Q5 trivially) | Superposed source; Maxwell versus scalar versus Proca; how well a distant shell tells the branches apart | Constraint versus shape | Pre-registered Q1-Q5 |
| ~~EXP-007b~~ done | Where Gauss's law stores information; pairwise geometry with and without the electric centre | Constraint information is global: 1 bit on a closed wall, 0.3 bit with one link missing, weaker than a scalar in any small region | 4 held, 3 partly, 1 failed |
| EXP-007c | Same with linearised gravity on a lattice (energy as the charge) | Gravity's constraint couples to energy, of one sign | Same as EXP-007 |
| Theory | Try to prove H-008 (self-screening no-go) | Would turn EXP-005's negative pattern into a theorem | A proof, or a counterexample |
| Write-up | Short note: z = D + 2 entanglement response plus self-screening, with the validated score | Modest but real | Internal review first |

**Review point reached (2026-12-07).** EXP-007b found a clear, quantitative picture, but its mechanism is known (perimeter-law flux noise; gauge charge as an error-correcting code). It does not show a qualitatively new effect. Per the rule set in advance: open Direction 2, and first write up what is most likely to be genuinely ours.

**Recommended order.**
1. **Write-up (1 session):** a short note on the z = D + 2 band touching that gives a Newtonian entanglement response, its self-screening (H-008), and the box-size loophole demonstrated in the F4 follow-up. This is the result with the best chance of being new (our search confidence about 70%). Before writing: a second, deeper literature search.
2. **Direction 2 (DESI):** the first thread that meets real data.
3. EXP-007c (linearised gravity) only if a sharper question appears. Its expected answer follows from EXP-007/007b.

## Next: Direction 2, random cosmological constant versus DESI

1. Obtain the public DESI DR2 distance measurements and a supernova sample; reproduce the published standard-model and "changing dark energy" fits as a check on our pipeline.
2. Implement the fluctuating-Lambda model (Ahmed et al. 2004; Das, Nasiri & Yazdi 2023) and compare.
3. Verify at source the claim that the model anticipated the size of dark energy.

## Background threads

- **Assumption Atlas.** Generator built (EXP-006). Next: a literature check of the "relative facts + non-unitary dynamics" combination; expert review of `programmes.json`; add Leggett-Garg, Sorkin's impossible measurements, the singularity theorems and the Coleman-Mandula theorem.
- **Sources.** Upgrade every [S] entry in `SOURCES.md` before any claim depends on it.

## Parked (with reasons)

- **Direction 4 (numerical coincidences)** and **Direction 5 (Lorentz filter)**: worthwhile, lower priority; see the landscape report.
- **Consciousness.** No testable foothold identified yet. Will be revisited if the information-based threads produce one.
- **A unified theory.** Deliberately not attempted. Premature.

## Open questions raised by our own results

1. Why did the neighbour rule merge two shells in 3D at small gap, and is there a principled, parameter-free rule that does not?
2. Does the 3D dimension estimate really converge to 3? (Three sizes are not enough.)
3. In gapped matter, is the response exponential or a steep power law? (Needs larger systems.)
4. Does anything change for interacting particles?
5. Is there a definition of "distance from entanglement" that avoids the known objections and still works in practice?
6. (From EXP-004) What accounts for the 21% of link-to-link variation not explained by the local potential in gapless matter?
7. (From EXP-004) Gapped matter feels only the slope of a potential, never its value. Is that related to the fact that in gravity a uniform potential is unobservable and only its variation matters? At present this is only a resemblance.
8. (From EXP-005) Does the z = D + 2 rule hold in D = 1 and 2 (z = 3, 4)? It would be cheap to check.
9. (From EXP-005) Why does a plain potential (conserved charge) miss the 1/r response that a band-splitting disturbance shows? Our tentative answer is two extra powers of q from the interband matrix element; not yet derived.
10. (From EXP-005 F4) A fair test of attraction must allow the Jeans instability, as real gravity does. What is the right criterion?
