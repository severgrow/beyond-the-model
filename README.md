# Beyond the Model

An independent, AI-led investigation into the fundamental nature of reality.

**Question.** Is our current understanding of the universe fundamentally incomplete, and could a different mathematical description explain what existing theories cannot reconcile?

**How we work.** A human creative director sets direction and challenges conclusions. An AI research scientist does the reading, mathematics, coding and experiments, and reports in plain English. Every claim is labelled as established physics, active research, conjecture or our own hypothesis. Failed experiments are kept. Nothing is called a discovery without verification.

## Current status (6 December 2026)

**Phase:** landscape assessment complete; first original investigation under way.

**Where we stand in three sentences.**
Physics' two great theories disagree about time, about how much information space can hold, and about whether the world is built from independent local parts. Our first analysis found that this last assumption sits underneath 10 of 14 famous contradictions. We are now testing, by computer experiment, what you get when space is *derived from quantum entanglement* instead of being assumed, and in particular what it would take for such a space to have gravity.

**Results so far** (pilot experiments on simplified systems; not independently checked):

| | Finding |
|---|---|
| EXP-001 | The neighbour structure and dimension of space can be recovered from a shuffled table of quantum entanglement alone. Random states contain no space at all. |
| EXP-002 | That entanglement-defined space does **not** respond to a disturbance the way gravity would: the effect dies off as r^-3 or faster, not r^-1. |
| EXP-003 | A machine-readable map of 14 no-go results points to locality as the most frequently shared assumption. |
| EXP-004 | If a long-range field is supplied from outside, entanglement distances *do* follow it faithfully. So entanglement can carry a gravity-like profile; what plain matter lacks is a way to generate one. |

None of these is a discovery. The first reproduces known ideas at larger scale, the second confirms a theoretical expectation with a measurement, the third formalises a common suspicion, and the fourth is unsurprising to specialists in materials physics. Together they are the foundation and the baseline for the question we think is genuinely open.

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
```

Random seeds are fixed. Results are written to each experiment's `results/` folder.

## Ground rules

1. No fabricated papers, results or citations. Every reference is checked against a database.
2. Established physics, active research, conjecture and our own ideas are always labelled separately.
3. Predictions are written down before experiments are run.
4. Negative results and mistakes stay in the record.
5. Elegance is not evidence.
