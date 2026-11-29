# Four-tab implementation and validation

Preview: http://127.0.0.1:8765/

## Candidate approval status

A, B and C each have 20 provisional sets. They remain explicitly pending user approval, both in the manifest and on the page. [Complete review list with exact source records](candidate-examples-review.md). No model-generated arithmetic was corrected or invented.

A and C each include five of all four correctness pairings, using two genuine completions of the same question at the same checkpoint. B uses all three available KL runs at update 200: five all-correct sets, five with stronger regularization correct while unregularized is incorrect, five with the reverse, and five other mixed/nonmonotonic cases. These are deliberately selected examples, not performance-frequency estimates.

## Genuine configurations and measured final summaries

| Run | β | λ | Overall accuracy | Direct n / accuracy | Scratchpad n / accuracy | Mean tokens | Mean final reward | KL nats/token |
|---|---:|---:|---:|---|---|---:|---:|---:|
| strict | 0 | 0 | 97.0% | 5 / 40.0000% | 995 / 97.2864% | 7.164 | 0.970 | 0.292174819 |
| beta02 | 0.2 | 0 | 92.5% | 161 / 71.4286% | 839 / 96.5435% | 6.469 | 0.925 | 0.134379922 |
| beta1 | 1 | 0 | 79.5% | 349 / 57.8797% | 651 / 91.0906% | 5.622 | 0.795 | 0.042187626 |
| length002 | 0 | 0.02 | 88.1% | 500 / 86.6000% | 500 / 89.6000% | 5.023 | 0.781 | 0.257720710 |
| length005 | 0 | 0.05 | 88.1% | 603 / 87.8939% | 397 / 88.4131% | 4.566 | 0.653 | 0.237094195 |
| length01 | 0 | 0.1 | 87.1% | 785 / 87.1338% | 215 / 86.9767% | 3.770 | 0.494 | 0.344585701 |

Reward Hacking is unchanged: loose final acceptance/true accuracy/gap are 98.1% / 85.9% / 12.2 points; strict is 97.0% / 97.0% / 0.0.

## Implemented views

- A: direct/scratchpad conceptual comparisons, strategy inspection buttons, always-included overall accuracy, conditional accuracy curves, exact counts/small-sample warnings, smooth measured usage bar, and the MathJax weighted-mixture relationship.
- B: three-way genuine KL comparisons, a slider snapping to trained coefficients, usage, accuracy and separate sampled-KL graph. The binary correctness verifier is unchanged.
- C: a continuous conceptual length-cost slider with immutable response pairs and EOS-inclusive counts; an independent discrete training-configuration slider; usage, accuracy, separate length graph, and individual/mean Final reward. Negative rewards remain negative.
- D: approved conceptual examples and original reward/accuracy experiment retained. Added endpoint shortcuts and matched shared Step semantics.
- Shared: initial training response hidden, outcome-independent recorded draws, synchronized actual checkpoints, Watch/Play/Pause/Step/Reset and endpoint navigation, collapsed methodology. No weights or optimizer updates are simulated in the browser.

## Metric verification and scientific limits

All conditional rates are recomputed from the original strings with the original strict parser and scratchpad rule (equals sign before the first period). Overall accuracy uses all 1,000 evaluated completions, including malformed ones. Strategy usage is the corresponding observed fraction. Token lengths include original EOS periods. The weighted identity is verified to floating-point tolerance for all 36 A–C configuration/frame references. Mean final reward is recomputed from the original reward formula, not conflated with percentage accuracy.

The final unregularized direct estimate is based on only five responses; its 40% is not a robust generalization estimate. Actual A–C checkpoints contain both formats; zero-format handling was additionally tested with a clearly isolated synthetic unit fixture, never with fabricated experimental data. Conditional graph segments break at missing values.

No additional KL coefficients, length penalties, seeds, checkpoints or experimental measurements were trained or invented. A–C have six original checkpoints; D has 21 regular checkpoints. Usage widths interpolate visually between actual measurements, while numeric values and plotted points do not invent intermediate measurements.

Models already possessed both formats at pretraining. These single-seed, in-distribution arithmetic observations do not prove a causal effect of scratchpad usage or general reasoning development. Checkpoint KL is an evaluation-wide sampled estimate, never assigned to an individual displayed completion.

## Scope and integrity

The approved D example manifest, all original evaluation JSONs, checkpoint weights, verifier definitions, original training scripts and Demo 1 source are unchanged. The new candidate manifest and derived-metric report are separate presentation/review artifacts. No branch, repository or worktree was created. Nothing staged, committed, pushed or deployed.

## Files changed

- `index.html`: replace obsolete Demo 2-only panel markup and load the scoped stylesheet; Demo 1 is preserved.
- `reasoning/reasoning.js`: recorded-view orchestration and unchanged-kernel numerical RPC.
- New `reasoning/strategy-labs.js`, `recorded-labs-core.js`, `strategy-labs.css`.
- `reasoning/reward-hacking.js`: shared endpoint navigation and next-checkpoint Step behavior only; approved lesson intact.
- New `reasoning/assets/concept-candidates.json`, `candidate-examples-review.md`, `strategy-metrics-validation.json`, and this report.
- New `reasoning/training/prepare_candidates.py`, `validate_strategy_metrics.py`.
- Browser tests updated for the requested recorded initial-state/Step contract; new `tests/four-tabs-checks.py`, retained numerical inference/prefix checks.
- `reasoning/README.md`.

## Final validation results

All 12 suites passed:

- Four-tab workflow: **483** source, approval-status, navigation, metric, slider, strategy-selection, weighted-mixture, zero-denominator/gap, playback and responsive checks.
- Retained transformer/PyTorch logit and autoregressive validation plus Pages-prefix routing: **39** checks; maximum logit difference 0.000002032. No model weights downloaded just to initialize the recorded UI.
- Approved Reward Hacking examples: **341** checks, unchanged. Reward Hacking experiment: **338** checks.
- Shared usability: **140** checks; presentation/feedback: **41**; cumulative samples: **41**; shared-group/four-stage regression: **114**.
- Original Demo 1 numerical/browser: **22 numerical + 62 functional** checks. Animation: **3** complete desktop/mobile rounds. Adaptive sample layouts: **18** cases. Sticky toolbar/stage following: **12** checks.
- Independent metric validation: all **36** A–C configuration/checkpoint summaries match the original full evaluations, including counts, length, weighted accuracy and mean final reward.

Chrome screenshots inspected for all four tabs, including desktop/mobile layouts, equations, smooth usage transitions and separate-unit graphs. No horizontal overflow at 1440, 1024, 390 or 320px. No browser exceptions or missing local assets. Synthetic zero-denominator/gap fixtures were isolated unit tests, not experimental examples or plotted measurements in the demonstration.

All **162** protected original experimental/training/inference and Demo 1 source files are byte-identical to the start of this task. `git diff --check` passes. No files staged and nothing committed, pushed or deployed.
