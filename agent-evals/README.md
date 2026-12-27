# Offline Blood coding pilot

Does adding local conventions and observed compiler behavior improve first compile
and final correctness on two unseen slice tasks? This is a design and a synthetic
scoring exercise. There are no agent measurements or performance claims.

Run `python3 -B -m scripts.evaluate` to print the eight planned trials and
`python3 -B -m unittest tests.test_evaluate` to exercise the scorer.
Neither command runs Blood, calls an API or starts an agent.

## Matched design

Each task gets one fresh session per arm. The no-skill baseline has no extra
context. Upstream uses the Blood skill snapshot. Workspace adds its
Agent Workspace wrapper. Evidence-enriched adds two observations from
MATRIX.md. The pilot prints pinned file references for the two skills.
Before live use, resolve each from an authorized checkout at the indicated
commit, verify its SHA-256 and supply only the file text in order. Never
expose the checkout. Do not silently substitute other context if unavailable.

The SHA-256 of tasks.json identifies the design. Keep the host, archive, empty
package, model settings, output budget and grader version fixed across each
block. Before any real study, freeze private grader digests
in a separate restricted run manifest. Keep reference implementations, hidden
cases and grader output outside the repository and all model inputs. Only the
instruction, starter files, task prompt and resolved context go to the model.

Use a clean package and fresh store per trial. Allow one revision only after a
failed public load, check or test. Return only public diagnostics. Grade the
last submission privately once. Count a missing required test as incorrect.
Keep infrastructure failures unknown. Compare complete matched blocks only.
Two tasks can exercise the protocol but cannot establish a general advantage.

## Synthetic scoring

Pass dictionaries to `scripts.evaluate.summarize` with source `synthetic`,
trial `id` and `plan_sha256` from `trials()`. The tests contain the only
example traces. Keep any future measurements in a separate pipeline.

Boolean means give first compile and final correctness rates. Recovery is the
correctness rate among observed first compile failures. Integer elapsed_ms and
tokens cover the entire trial including any revision. Each arm reports absent
trials separately from missing fields among eligible records. Omitted or null
metrics stay unknown, zero counts, and an empty denominator yields null.
