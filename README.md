# Beyond the Model

An independent, AI-led investigation into the fundamental nature of reality.

**Question.** Is our current understanding of the universe fundamentally incomplete, and could a different mathematical description explain what existing theories cannot reconcile?

**How we work.** A human creative director sets direction and challenges conclusions. An AI research scientist does the reading, mathematics, coding and experiments, and reports in plain English. Every claim is labelled as established physics, active research, conjecture or our own hypothesis. Failed experiments are kept. Nothing is called a discovery without verification.

## Current status (7 December 2026)

**Phase:** wrapping up. Direction 1 ("what makes entanglement-built space gravitate?") reached its review point and a literature search showed its best result was already implied by a 2018 paper.

**Start here.** The two-minute film in `animation/` (see `animation/README.md`), then the plain-English summary page `docs/index.html`.

**Where we stand in three sentences.**
Physics' two great theories disagree about time, about how much information space can hold, and about whether the world is built from independent local parts. Our first analysis found that this last assumption sits underneath 10 of 14 famous contradictions. We are now testing, by computer experiment, what you get when space is *derived from quantum entanglement* instead of being assumed, and in particular what it would take for such a space to have gravity.

**Results so far** (pilot experiments on simplified systems; not independently checked):

| | Finding |
|---|---|
| EXP-001 | The neighbour structure and dimension of space can be recovered from a shuffled table of quantum entanglement alone. Random states contain no space at all. |
| EXP-002 | That entanglement-defined space does **not** respond to a disturbance the way gravity would: the effect dies off as r^-3 or faster, not r^-1. |
| EXP-003 | A machine-readable map of 14 no-go results points to locality as the most frequently shared assumption. |
| EXP-004 | If a long-range field is supplied from outside, entanglement distances *do* follow it faithfully. So entanglement can carry a gravity-like profile; what plain matter lacks is a way to generate one. |
| EXP-005 | A local material *can* give a Newtonian (1/r) entanglement response, but only with a finely tuned band touching of order 5 (= space dimension + 2). The medium then screens or destabilises its own 1/r once it feels it. 41 apparent successes among random materials were box-size artefacts. |
| EXP-006 | No single research programme removes the assumptions behind all 14 contradictions; every cheapest route drops "local counting". Fragile to how the map is encoded. |
| EXP-007 | Being "readable from far away" (as gravity and electric charge are) comes from a constraint (Gauss's law), not from the 1/r shape: a 1/r field without the constraint fades with distance. Known qualitatively since 1994. |
| EXP-007b | That information is *global*: a closed wall knows exactly 1 bit, a wall with one link missing knows 0.3 bit, and every small region knows less than without the constraint. Methods that compare small regions in pairs, including ours, cannot see it. |

None of these is a discovery. The first reproduces known ideas at larger scale, the second confirms a theoretical expectation with a measurement, the third formalises a common suspicion, and the fourth is unsurprising to specialists in materials physics. Together they are the foundation and the baseline for the question we think is genuinely open. A dedicated literature search (7 December 2026) found that EXP-005's "order D + 2" law follows directly from a published formula (Park et al. 2018). No result of this project is new physics; their value is in careful, reproducible demonstration and in what they show about the "space from entanglement" idea.

**The question we are pursuing:** *which specific ingredient makes an entanglement-built space gravitate?*

## Where to find things

| File | Contents |
|---|---|
| [`reports/001_landscape_assessment.md`](reports/001_landscape_assessment.md) | **Start here.** The full first report: approaches, tools, five ranked research directions. |
| [`KNOWLEDGE_BASE.md`](KNOWLEDGE_BASE.md) | What is known, with confidence levels and the December 2026 experimental status. |
| [`OPEN_QUESTIONS.md`](OPEN_QUESTIONS.md) | The 20 biggest open questions, the 10 sharpest tensions, and their possible common root. |
| [`HYPOTHESES.md`](HYPOTHESES.md) | Our own hypotheses and their status. |
| [`EXPERIMENTS.md`](EXPERIMENTS.md) | Every computational experiment: method, results, limitations. |
| [`MATHEMATICAL_FRAMEWORKS.md`](MATHEMATICAL_FRAMEWORKS.md) | The mathematics we use, explained in words first. |
| [`SOURCES.md`](SOURCES.md) | Every reference, with how far it has been verified. |
| [`RESEARCH_LOG.md`](RESEARCH_LOG.md) | Chronological record, including mistakes. |
| [`NEXT_STEPS.md`](NEXT_STEPS.md) | The prioritised roadmap. |
| `experiments/` | Code, data and figures. |

## Reproducing the experiments

```
pip install -r requirements.txt
python experiments/exp001_space_from_entanglement/run.py        # about 2.5 minutes
python experiments/exp001_space_from_entanglement/figures.py
python experiments/exp002_does_entanglement_space_gravitate/run.py   # about 6 minutes
python experiments/exp002_does_entanglement_space_gravitate/figures.py
python experiments/exp003_assumption_atlas/analyse.py           # instant
python experiments/exp004_imprinting_a_long_range_field/run.py  # about 4 minutes
python experiments/exp004_imprinting_a_long_range_field/figures.py
python experiments/exp005_gravity_search/run_f1_random.py       # EXP-005: see EXPERIMENTS.md for all run_f*.py scripts
python experiments/exp006_atlas_generator/generate.py           # seconds
python experiments/exp007_constraint_information/run.py         # a few minutes
python experiments/exp007b_centre_geometry/run.py               # under 1 minute
python experiments/exp007b_centre_geometry/followup.py
python experiments/exp007b_centre_geometry/figures.py
```

Random seeds are fixed. Results are written to each experiment's `results/` folder.

## Ground rules

1. No fabricated papers, results or citations. Every reference is checked against a database.
2. Established physics, active research, conjecture and our own ideas are always labelled separately.
3. Predictions are written down before experiments are run.
4. Negative results and mistakes stay in the record.
5. Elegance is not evidence.
