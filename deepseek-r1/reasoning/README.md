# How Rewards Shape Reasoning — Demo 2

[Live collection](https://cadyehoffmann.github.io/deep-learning-demos/deepseek-r1/) · [Collection guide](../README.md) · [Mathematical audit](math-audit.md)

This demonstration studies a small language model trained on synthetic addition with simplified GRPO-style reinforcement learning. Its four tabs explore correctness rewards, KL regularization, length penalties and verifier failures. It accompanies the [DeepSeek-R1 paper](https://arxiv.org/abs/2501.12948), but does not reproduce DeepSeek-R1’s models, datasets, benchmark results or full clipped probability-ratio objective.

**The interface plays genuine recorded checkpoints and evaluation completions.** It neither trains models nor generates fresh completions during playback. The retained JavaScript TinyGPT kernel and Web Worker support numerical and autoregressive validation. Viewing the collection requires no model installation, backend, API, frontend ML library or build step.

## Four experiments and controls

| Tab | Training objective/configurations | What the controls inspect |
| --- | --- | --- |
| A — Learning to Reason | Strict final-answer reward; β = λ = 0 (`strict`). | Direct, Scratchpad or Both conditional-accuracy curves from the same run; strategy usage and overall accuracy always use all evaluation responses. |
| B — KL Regularization | Strict reward; β = **0, 0.25, 0.50, 0.75, 1.00**; λ = 0. | The selected model’s responses, strategy usage and true accuracy, with optional comparisons across all five coefficients. |
| C — Penalizing Length | Strict correctness minus λ times generated length; λ = **0, 0.05, 0.10, 0.15, 0.20**; β = 0. | Conceptual checkbox controls re-score fixed examples; the training radio buttons choose genuinely trained configurations and their recorded outcomes. |
| D — Reward Hacking | Loose substring reward or strict final-answer reward; β = λ = 0. | Selected-verifier acceptance, true final-answer accuracy, their gap, and genuine evaluation examples. |

Training selectors initially use β = 0 and λ = 0. The conceptual checkboxes initially select all five coefficients. Tab A initially shows both formats; Tab D initially selects the loose verifier. Legacy β = 0.20 and λ = 0.02 runs remain archived but are not available on the current training radio selections.

### Discrete coefficient controls and conceptual comparisons

Conceptual comparisons use independent checkboxes, with all five coefficients selected initially. KL options are 0, 0.25, 0.50, 0.75 and 1.00. Length options are 0, 0.05, 0.10, 0.15 and 0.20. Select All reflects full, partial or empty selection. Deselecting it clears every coefficient. An empty selection preserves the question, responses and navigation and displays “Select one or more coefficients to compare.” Selecting an individual coefficient selects only that option, and the last option can be deselected. The baseline remains optional and is never automatically selected. Selections persist between examples and are independent for the two tabs. KL cards appear in ascending coefficient order, with five columns where desktop space permits and responsive wrapping at narrower widths. Length examples use equal-width direct and scratchpad columns: each original response header appears above its compact, vertically stacked coefficient calculations. Matching λ cards align across columns. On narrow screens, each response is followed by its own calculations. Positive/negative/zero length-adjusted rewards use green/red/neutral text, independently of final-answer correctness and response borders. The conceptual checkboxes are understated native controls without individual button backgrounds. Recorded training retains single-selection native radio buttons, initially at coefficient 0; its graph Compare All controls remain separate. Demo 1 retains its live-optimization sliders.

KL examples display each distinct recorded completion once, preserving all source associations. The KL mechanism and general objective are introduced once before the conceptual coefficient controls. A brief sampled-estimate clarification stays beside the numerical comparison cards. Each selected coefficient’s card shows its recorded **checkpoint-wide mean KL divergence** and KL penalty to four decimal places; multiplication uses the original unrounded values internally. These are sampled evaluation estimates, not per-response KL or a numerical training-batch loss. The precise k3 estimator, its derivation, per-completion token averaging, subsequent evaluation-completion averaging, and nats/token units remain in Math Details. Numerical policy-gradient contributions and total losses were not preserved for these examples and are not displayed. Selecting β compares separate trained policies, rather than holding a per-response KL value fixed.

All comparison-card content is left-aligned at every width. “Compute KL penalty” and “Compute final reward” labels sit directly above their rendered substitutions. Muted labels, closely stacked values and subtle result dividers distinguish inputs, calculations and final results without changing the comparison grids.

The length-penalty introduction explains the per-token cost and correctness tradeoff before the controls, with a labeled reward equation, coefficient/token definitions and a fixed-response comparison explanation. Length examples display the genuine direct and scratchpad responses once each, with correctness reward and original generated token count. Compact cards beneath each response associate every selected λ with its token cost, worked reward substitution and signed final reward, including negative rewards. Fixed correctness and token-count labels appear only in the original response headers. This penalty modifies rewards before advantage computation. No generated response or recorded measurement is changed by conceptual re-scoring.

### Recorded checkpoint playback

All ten currently selectable configurations have **41 genuine evaluations**, at updates 0, 5, …, 200. The shared interval selector offers **5, 10, 25 or 50 updates**, defaults to **10**, and includes both endpoints. It filters displayed checkpoints, not the number of optimizer updates performed in the experiments. Every tab uses this same selected interval.

- **Watch Training** renders the initial recorded response and metrics, smoothly focuses the playback controls, then begins automatic playback. It does not repeatedly scroll at checkpoints or on resume.
- **Play/Pause** resumes or freezes one shared visual timeline for curves and response-strategy bars. A complete automatic run takes approximately **50 seconds** at every interval.
- **Step** advances discretely to the next genuine selected checkpoint. **Before Training** and **After Training** inspect updates 0 and 200.
- Endpoint highlighting follows the displayed state: Before initially/on reset, neither while progressing or paused between endpoints, and After at completion.
- **Reset** clears the training presentation and starts a fresh display-selection session. Parameter changes select another recorded run and reset its presentation.

Graphs connect measured points with straight segments and stable scales. Smooth line reveals and strategy-bar interpolation are presentation only. Cards, counters, numeric metrics and tooltips refer to actual measured checkpoints; no interpolated value is presented as a new experiment or generated completion.

### Three different kinds of responses

| Kind | Source and purpose | Used to calculate displayed aggregate curves? |
| --- | --- | --- |
| Training samples | Fresh autoregressive completions generated by the current model during the original offline optimizer updates. Rewards and group-relative advantages drive training. | No. Training histories are archived separately. |
| Evaluation samples | Saved autoregressive completions generated from each checkpoint under the fixed evaluation protocol. Playback displays selected individual rows. | **Yes: all 1,000 rows at that checkpoint**, independently of which card is visible. |
| Curated examples | Selected genuine recorded completions, paired or grouped to illustrate a concept or compare verifiers. | No. They are illustrations, not frequency estimates. |

All four tabs retain 20 conceptual example sets. A–C manifest review status remains `provisional-awaiting-user-approval`; the documentation does not change that status. The Reward Hacking manifest preserves the approved source order. Detailed source files, row indices, checkpoints, original completions and token counts remain in **Math Details → Experimental Details & Example Sources** and the manifests.

Conceptual displays omit terminating periods for readability without correcting any arithmetic or changing verifier inputs. Original completions and token counts retain those periods. Intermediate reasoning correctness and final-answer correctness are separate: strict verification does not validate intermediate arithmetic.

### Randomized display selection and false-positive inspection

[EvaluationSamples](evaluation-samples.js) selects uniformly from the current checkpoint’s recorded rows. Cryptographic display randomness is independent of training/evaluation RNG state; rejection sampling avoids modulo bias. Each session caches choices by evaluation filename and display mode. Pausing, resuming, changing display interval and revisiting a checkpoint retain its selection. Reset, restarting a completed playback and changing training configuration create fresh choices. A row can repeat by chance.

For loose verification, **Show false positives is checked by default**. It selects only same-checkpoint rows with loose reward 1 and strict reward 0. The adjacent disclosure explains that examples are genuine and that graphs still reflect all 1,000 evaluation responses. Unchecking restores uniform, unfiltered selection; switching modes restores that session’s cached choice for the mode. Playback actions preserve the user’s choice. Reset restores the checked loose-verifier default. Strict verification hides the filter; selecting loose again restores it checked.

If a checkpoint has no matching rows, the card explicitly reports that none were recorded at that update. It never substitutes a response from another checkpoint. Filtering changes only the visible example, never optimizer progression, aggregate metrics, graph data or verifier definitions.

### Aggregate graphs and comparisons

A displays direct/scratchpad usage and accuracy by format, plus pink overall true accuracy. A format with zero evaluation responses has unavailable conditional accuracy and a gap in its curve; small sample counts are flagged.

B and C each retain **two training graphs**: accuracy, and KL divergence or mean generated length. Their synchronized **Compare All** controls default on. The selected configuration is solid and emphasized in its legend; unselected configurations use dashed, coefficient-specific colors. Turning comparison off retains the selected configuration. Pink true-accuracy labels identify the selected β or λ dynamically. The selected coefficient accuracy series and pink series measure **identical strict correctness values** and overlap intentionally. Penalized reward is not labeled accuracy. There is no standalone duplicate comparison section.

D shows **Reward versus true accuracy**: selected-verifier acceptance and strict final-answer accuracy on the same evaluation rows. Loose mode uses thin curves. Strict mode retains thicker overlapping solid/dashed curves because the quantities coincide. No values are offset to separate curves. The displayed reward–accuracy gap uses the selected verifier; the raw JSON `gap` field remains loose-minus-strict acceptance and is not repurposed.

## Model architecture and data

[architecture.json](assets/architecture.json) describes the 29 tensors, shapes and offsets. Their lengths sum to **102,912 trainable parameters**:

- Two pre-layer-normalized causal transformer blocks, width **64**, **4** attention heads.
- Two-layer, **256**-wide GELU feed-forward networks in each block; residual connections.
- Learned token and position embeddings; final LayerNorm; untied, bias-free vocabulary projection.
- Fourteen character tokens: `0123456789+=._`. `_` is padding and `.` is the termination token.
- Six-character questions such as `3+8+6=`, with each operand uniformly drawn from 0–9; context length **16**, at most **10** generated characters, temperature **1**. Padding is excluded from sampling; generation stops at the first period or length limit.

The task has 1,000 possible input questions. [homework.py](training/homework.py) procedurally constructs the teacher corpus and task; no DeepSeek weights or external reasoning dataset are used. Pretraining teaches both direct and scratchpad formats: scratchpad format probability 0.5, final-answer correctness probability 0.9 for scratchpads and 0.5 for direct responses. The teacher’s intermediate sum is correct, while its final answer can be corrupted.

Float32 checkpoints store 102,912 values at **411,648 bytes** each, without quantization. There are currently **411 `.bin` files**: the shared base, 400 nonbase checkpoints used by current configurations, and ten preserved legacy checkpoints. The original `base.pt` is also retained. The interface does not download weights just to display recorded responses.

## Actual training and evaluation protocol

| Setting | Pretraining | Reinforcement learning |
| --- | --- | --- |
| Updates | 2,000 | 200 per configuration |
| Data/batch | 20,000 generated teacher sequences; batches of 128 | 32 question groups × 8 independently sampled completions = 256 responses/update |
| Optimizer | AdamW | AdamW |
| Learning rate | 10⁻³ | 3 × 10⁻⁴ |
| Weight decay | 0.01 | 0 |
| Seeds | Model, teacher corpus and batch sampling: 0 | PyTorch sampling and Python question-generator seed: 1 |
| Gradient-norm clipping | Not applied by this pretraining loop | 1 |

Each RL run starts from the identical saved pretrained weights. Its separate pretrained reference stays frozen. Training uses one gradient update per fresh batch: **51,200 sampled completions per run**. Question draws can repeat. Runs use two CPU threads and deterministic PyTorch algorithms. The recording requirements pin PyTorch **2.15.0** and NumPy **2.5.5**. These are the recorded environment versions, not browser requirements.

The completed notebook initializes its question-generator RNG with seed 0 and sets PyTorch sampling seed 1 for its experiments. The recording pipeline explicitly resets both generators to seed 1 per configuration; that difference is preserved and documented rather than claiming exact notebook-run identity.

At each saved checkpoint, evaluation draws **1,000 questions**, one temperature-1 autoregressive completion per draw, with question seed **12345** and sampling seed **202511**. The same question sequence is used across checkpoints/configurations; repeated questions are possible. This is an in-distribution evaluation, not a disjoint unseen-question test. Evaluation saves and restores the training RNG state, so additional evaluations do not change the optimizer trajectory.

The original [runs.json](assets/runs.json) retains training histories and original six-frame recordings. [all-checkpoints.json](assets/all-checkpoints.json) is the current playback schedule for all ten configurations. Intermediate KL and Reward Hacking manifests remain archived. The expanded recording procedures checked original checkpoint hashes, evaluations and optimizer histories before retaining additional five-update measurements.

## Mathematical foundations

### Rewards and true accuracy

Let q be the input question, a its ground-truth sum, and y the generated response. Demo 2’s strict parser takes the field after the last equals sign before the first period, or the whole body for direct responses. The strict reward r_strict(q, y) is 1 only for a digit-only field equal to a; malformed or incorrect fields earn 0. A terminating period is not required.

The loose reward is 1 when the decimal digits of a occur anywhere before the first period, including inside another number or an incorrect intermediate calculation. Neither verifier checks intermediate reasoning. The length-adjusted reward is:

```text
r_final = r_strict(q, y) - lambda * T
```

T counts non-padding generated characters, including a generated period, and excludes question tokens. Negative rewards are allowed. Across evaluation responses, mean final reward equals strict accuracy as a fraction minus λ times mean length.

For format subscripts d (direct) and s (scratchpad), u is the format’s proportion and Acc its within-format accuracy:

```text
Accuracy = u_d * Acc_d + u_s * Acc_s
```

Classification uses the presence of `=` before the first period, not reasoning validity. If a format has no responses, its contribution to the weighted sum is zero without inventing a conditional accuracy measurement.

### Group advantages, token means and sampled KL

Let B be question groups/update, G responses/group, b the group index, i or j a response index, r the selected training reward, μ the group mean, s the sample standard deviation and A the advantage:

```text
mu[b] = (1/G) sum_j r[b,j]
s[b] = sqrt((1/(G-1)) sum_j (r[b,j] - mu[b])^2)
A[b,i] = (r[b,i] - mu[b]) / (s[b] + 1e-4)
```

For trainable parameters θ, the current policy is πθ. Response i in group b has T[b,i] generated tokens. Token t is y[b,i,t], and h[b,i,t] contains its question and preceding tokens. The reference π_ref is frozen and logarithms are natural. Here ell is mean token log-probability, d the reference-minus-current log-ratio, k3 a token KL estimate, K its response mean, and L the batch loss:

```text
ell[b,i] = (1/T[b,i]) sum_t log pi_theta(y[b,i,t] | h[b,i,t])
d[b,i,t] = log pi_ref(y[b,i,t] | h[b,i,t])
           - log pi_theta(y[b,i,t] | h[b,i,t])
k3[b,i,t] = exp(d[b,i,t]) - d[b,i,t] - 1
K[b,i] = (1/T[b,i]) sum_t k3[b,i,t]
L = (1/(B*G)) sum_b sum_i (-A[b,i]*ell[b,i] + beta*K[b,i])
```

The loss first averages real completion tokens within each response, then weights responses equally; it does not pool all tokens into one length-weighted mean. Evaluation KL uses that same per-response token mean followed by an equal response mean, in nats/token. `record.py` uses the equivalent expression `expm1(d) - d`. At a fixed context, the k3 estimator’s expectation under current-policy tokens is the conditional current-to-reference KL; it is not exact whole-sequence KL.

Sampled responses and computed advantages remain fixed when differentiating. AdamW performs the parameter update. Training skips the KL computation when β = 0, but evaluation still measures divergence. The k3 label is an estimator name, not a token index.

Demo 1 instead uses population standard deviation with a 10⁻¹² zero-spread threshold, exact four-category KL and plain gradient descent. Identical coefficients across the demos need not mean equal regularization strengths. Neither simplified loss implements the paper’s clipped probability-ratio GRPO objective. See [the mathematical audit](math-audit.md) and the five independently readable Math Details boxes for definitions and implementation checks.

## Recorded results at update 200

These are measured checkpoint evaluation results, rounded for display. The source JSON retains full precision. All correctness rates use the same strict final-answer criterion. Mean training reward uses the training run’s selected reward and length penalty, not a renamed accuracy metric. Baseline evaluation is **61.8%** strict accuracy, **63.1%** loose acceptance, **50.9%** scratchpad usage, **4.972** mean tokens and zero reference KL.

| Run | β | λ | True accuracy | Scratchpad usage | Mean tokens | KL (nats/token) | Mean training reward |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `strict` | 0.00 | 0.00 | 97.0% | 99.5% | 7.164 | 0.292175 | 0.97000 |
| `beta025` | 0.25 | 0.00 | 91.5% | 85.8% | 6.571 | 0.122436 | 0.91500 |
| `beta050` | 0.50 | 0.00 | 87.1% | 72.8% | 5.973 | 0.066110 | 0.87100 |
| `beta075` | 0.75 | 0.00 | 81.7% | 70.9% | 5.880 | 0.053893 | 0.81700 |
| `beta1` | 1.00 | 0.00 | 79.5% | 65.1% | 5.622 | 0.042188 | 0.79500 |
| `length005` | 0.00 | 0.05 | 88.1% | 39.7% | 4.566 | 0.237094 | 0.65270 |
| `length01` | 0.00 | 0.10 | 87.1% | 21.5% | 3.770 | 0.344586 | 0.49400 |
| `length015` | 0.00 | 0.15 | 87.0% | 8.9% | 3.161 | 0.396420 | 0.39585 |
| `length020` | 0.00 | 0.20 | 78.9% | 3.2% | 2.877 | 0.622960 | 0.21360 |
| `loose` | 0.00 | 0.00 | 85.9% | 99.9% | 7.431 | 0.364562 | 0.98100 |

The strict control is shared by tabs A, B at β = 0, C at λ = 0, and D strict. In its final evaluation, only **5 direct responses** were recorded, with **2 correct (40%)**. Scratchpads account for **995**, with **968 correct (97.2864%)**. Their usage-weighted overall accuracy is **97%**. The direct subset is very small and does not establish a causal scratchpad advantage.

For Reward Hacking, the actual selected-verifier comparison is:

| Training verifier | Responses rewarded | True final-answer accuracy | Gap |
| --- | ---: | ---: | ---: |
| Loose | 98.1% | 85.9% | 12.2 percentage points |
| Strict | 97.0% | 97.0% | 0 percentage points |

The strict-run raw loose acceptance is 97.4%; it is not the selected strict-verifier reward curve. All rates use the same 1,000 rows at that checkpoint. The completed notebook’s separate strict evaluation of 89.8% is not substituted for the matched-completion loose-run accuracy of 85.9%.

Preserved legacy configurations, not current coefficient options:

| Run | β | λ | True accuracy | Scratchpad usage | Mean tokens | KL (nats/token) | Mean training reward |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `beta02` | 0.20 | 0.00 | 92.5% | 83.9% | 6.469 | 0.134380 | 0.92500 |
| `length002` | 0.00 | 0.02 | 88.1% | 50.0% | 5.023 | 0.257721 | 0.78054 |

The final results illustrate incentives in these runs. They do not imply monotonic trends at every checkpoint or universal effects of increasing β or λ.

## Provenance, reproducibility and limitations

[notebook-provenance.json](training/notebook-provenance.json) retains the archived notebook hash and extraction record. [homework.py](training/homework.py) preserves the training extract. An independently inspected completed notebook corroborates the answer parser, reward, token log-probabilities, advantage normalization and GRPO loss, ignoring comments/docstrings, and independently confirms AdamW, RL learning rate and clipping. **Its file hash differs from the archived hash, so exact notebook file identity remains unverified.** Historical hashes and that limitation remain in [math-audit.md](math-audit.md). The notebook itself is not redistributed.

Recording and verification sources are retained:

| Source | Role |
| --- | --- |
| [record.py](training/record.py) | Original pretraining, seven RL configurations, exports and isolated evaluations. |
| [expand_configurations.py](training/expand_configurations.py) | Additional KL/length configurations with matched settings. |
| [extend_checkpoints.py](training/extend_checkpoints.py) | Initial Reward Hacking ten-update recordings, preserving original checkpoints. |
| [record_dense_kl.py](training/record_dense_kl.py) | Five-update evaluations for all five KL configurations. |
| [record_dense_all.py](training/record_dense_all.py) | Uniform five-update playback schedules across all ten current configurations. |
| [validate.py](training/validate.py), [validate_expanded.py](training/validate_expanded.py) | Architecture, numerical parity, recorded outcomes and expanded-run verification. |
| [validate_dense_kl.py](training/validate_dense_kl.py), [validate_dense_all.py](training/validate_dense_all.py) | Reload saved weights and reproduce genuine checkpoint completions and metrics. |
| [validate_strategy_metrics.py](training/validate_strategy_metrics.py) | Recompute format usage, conditional accuracy and shaped-reward summaries. |

The existing [all-checkpoint verification record](assets/all-checkpoint-validation.json) documents **400 trained checkpoints and 400,000 byte-identical regenerated evaluation completions**, with original histories reproduced and RNG preserved. [KL verification](assets/kl-checkpoint-validation.json), [expanded-run verification](assets/expanded-validation.json), [architecture/parity fixtures](assets/parity.json), and [strategy verification](strategy-metrics-validation.json) remain intact. Historical validation records are evidence of those runs, not newly executed experiments on every documentation edit.

Scientific limitations:

- The model is an educational miniature trained on synthetic arithmetic, not DeepSeek-R1 weights.
- Both formats are present in pretraining, with unequal teacher correctness. Format usage does not establish reasoning emerging from scratch or a causal benefit of scratchpads.
- These are single-seed, in-distribution observations with repeated questions and only one completion per evaluation draw, not confidence-bounded generalization results.
- Final-answer correctness does not certify intermediate reasoning. Incorrect reasoning alone does not prove intentional exploitation.
- Curated examples and filtered false positives are selected illustrations. Their frequency on screen is not a frequency estimate.
- The loose substring verifier illustrates a flawed reward signal; it does not reproduce the paper’s process-reward-model experiments.

## Validation and reproducibility

For local serving and optional Playwright setup, follow [the collection instructions](../README.md#local-setup-and-validation). Current focused suites include:

```bash
# From deepseek-r1/, with Playwright and Google Chrome available:
python tests/math-popup-format-checks.py
python tests/evaluation-selection-checks.py
python tests/false-positive-default-checks.py
python tests/concept-radio-checks.py
python tests/adaptive-samples-checks.py
python tests/advantage-intro-checks.py
python tests/mean-collision-checks.py
python tests/mean-responsive-checks.py
python tests/demo2-continuous-checks.py
python tests/training-selection-checks.py
python tests/shared-interval-checks.py
python tests/reasoning-checks.py
node tests/evaluation-samples-checks.mjs
node tests/recorded-clock-checks.mjs
```

Browser tests check genuine source rows, stable/fresh display selections, filter boundaries, all interval presets, real graph endpoints, pause/resume, reset, reduced motion, mathematical rendering and responsive layouts. Retained inference tests check numerical parity and genuine autoregressive context dependence without implying that the instructional playback generates responses live.

Optional PyTorch verification uses the pinned [recording requirements](training/requirements.txt). For example, `python reasoning/training/validate_dense_all.py` from the collection directory reloads the saved models and regenerates evaluations; it does not retrain. Validation utilities can write verification reports and temporary evaluation files. Recording scripts perform training and write assets and are separate from routine viewing and browser testing.

Preserved detailed reports:

- [Mathematics, notebook corroboration and notation](math-audit.md).
- [Dense playback/evaluation validation](dense-evaluation-validation.md) and [uniform evaluation reproduction](uniform-evaluation-validation.md).
- [Expanded configurations](expanded-configurations-validation.md) and [original KL comparison validation](kl-comparison-validation.md).
- [Curated source review](candidate-examples-review.md) and [approved Reward Hacking source validation](approved-examples-validation.md). Current manifests remain the authority for exact content, ordering and review status.
- [Original numerical/performance results](validation.json), [four-tab validation](four-tab-validation.md), [usability validation](usability-validation.md), [modal/viewport validation](viewport-modal-validation.md) and [presentation refinement validation](refinement-validation.md).

These reports and screenshots preserve historical verification states; earlier checkpoint counts, UI descriptions and timings in them need not describe the current interface. Their underlying experimental and provenance records have not been discarded.

## AI-assisted development disclosure

ChatGPT and Codex assisted with interface code, explanations, the browser inference port, recording utilities and validation tooling. Development involved iterative human review, mathematical verification against the preserved homework extract and completed notebook, and numerical/browser testing. Curves, checkpoints and completions come from actual experiments. AI assistance does not establish mathematical correctness by itself or make these simplified experiments a reproduction of DeepSeek-R1’s results.
