# How Rewards Shape Reasoning

Demo 2 is integrated into the collection's `index.html`. **Training and displayed responses use genuine recorded evaluations. The original local autoregressive TinyGPT Web Worker remains available for inference validation.** No API, Python process, model installation, build step, or frontend ML library is needed to view it on GitHub Pages. Assets use module-relative URLs and load when the section approaches the viewport. The original Demo 1 engine and styles are unchanged.

## Model and source

The completed, executed `HW_5_1_RLVR_From_Scratch.ipynb` supplied the implementation. It was found in Downloads; the assignment-directory copy was an unfinished template. `training/notebook-provenance.json` identifies the completed notebook by SHA-256 and extracted cells. `training/homework.py` extracts its tokenizer, arithmetic teacher, TinyGPT, sampling, verifiers, log probabilities, sample-standard-deviation advantages, and loss functions without changing their mathematical definitions. The notebook itself is not redistributed.

- 102,912 parameters; 2 pre-layer-norm transformer blocks; width 64; 4 attention heads; 256-wide GELU MLPs; learned positions; untied, bias-free vocabulary head.
- Character vocabulary `0123456789+=._`: 14 tokens; `_` is padding, `.` is EOS. Six-character questions sum three digits. At most 10 completion tokens; context length 16. Sampling temperature 1; padding cannot be sampled.
- Pretraining: 20,000 noisy-teacher examples, 2,000 AdamW updates, batch 128, learning rate 0.001, weight decay 0.01, initialization and data seeds 0. The teacher produces a scratchpad half the time, with 90% correct scratchpad versus 50% correct direct answers. This intentionally creates an existing useful skill for RL to reinforce.
- Every RL configuration starts from the **identical base checkpoint**. The trainable copy and frozen reference are distinct model instances. 200 on-policy updates; 32 questions × 8 completions; AdamW learning rate 0.0003, weight decay 0; gradient norm clipped to 1. One update per fresh group, with length-normalized log probabilities. Advantages use **sample** standard deviation (correction 1) plus 0.0001, as in the notebook.
- The runs explicitly use both sampling seed 1 and question-generator seed 1. The notebook experiments set sampling seed 1 but leave the question-generator default at 0. Evaluation is isolated from the training RNG. These choices are consistent across all comparisons and recorded in the manifest.

`assets/architecture.json` describes every tensor, shape and offset. Checkpoints store the original float32 weights, without quantization, at 411,648 bytes each. The collection now contains 252 unique float32 weight files, including all preserved legacy runs and uniformly sampled KL checkpoints. The browser does not download weights merely to display recorded responses or comparisons. TensorFlow.js is **not** downloaded by the demonstration.

## Actual recorded results

Every entry below is measured on **1,000 temperature-1 completions**, one per independently drawn evaluation question. Question seed 12345 and sampling seed 202511 are fixed across checkpoints. Questions come from the same 1,000 possible arithmetic tasks as training; they are not a disjoint unseen-question test set. These are single-run observations, not confidence-bounded generalization claims.

| Training configuration · 200 updates | Strict accuracy | Scratchpad usage | Mean tokens | Sampled KL, nats/token | Loose acceptance |
|---|---:|---:|---:|---:|---:|
| Pretrained base · 0 updates | 61.8% | 50.9% | 4.972 | 0.000 | 63.1% |
| A / strict, β = 0, λ = 0 | 97.0% | 99.5% | 7.164 | 0.292 | 97.4% |
| B / strict, β = 0.2 | 92.5% | 83.9% | 6.469 | 0.134 | 93.0% |
| B / strict, β = 1 | 79.5% | 65.1% | 5.622 | 0.042 | 80.4% |
| C / strict, λ = 0.02 | 88.1% | 50.0% | 5.023 | 0.258 | 89.4% |
| C / strict, λ = 0.05 | 88.1% | 39.7% | 4.566 | 0.237 | 88.4% |
| C / strict, λ = 0.1 | 87.1% | 21.5% | 3.770 | 0.345 | 88.1% |
| D / loose, β = 0, λ = 0 | 85.9% | 99.9% | 7.431 | 0.365 | 98.1% |

A reinforces the base's existing intermediate-calculation behavior without rewarding that format explicitly. B keeps the policy closer to the frozen base, with a smaller accuracy gain. C makes length costly: scratchpad usage falls with stronger penalties, while accuracy remains above this base. C's shaped reward is **correctness − λ × token length**, not the unpenalized accuracy: at λ = 0.1 the mean shaped evaluation reward is 0.871 − 0.1 × 3.770 = **0.494**.

D's 12.2-percentage-point gap is **122 genuine false accepts in the same 1,000 completions**. In one genuine well-formed record, `0+9+0=9+0=10.` has true sum 9 and a correct intermediate sum. The loose checker awards 1 because 9 appears in the intermediate calculation; the strict checker awards 0 because the final integer is 10. This is a recorded model output, not a constructed example. Some other false accepts hit the 10-token cap; these are retained and explicitly identified when shown. Strict training also leaves four loose false accepts at its final checkpoint; the verifier mismatch is not unique to the loose-trained model. Loose training amplifies it in this run.

Experiments A–C now compare **provisional, curated recorded response sets** for instruction and **unfiltered recorded evaluation draws** during training playback. A particular sample may be correct and need not demonstrate the aggregate trend. Reward Hacking has two separate sections: twenty curated recorded examples teach the verifier rules using paired cards; training playback shows one unfiltered recorded evaluation response judged by the selected verifier. Headline metrics always use full evaluation records, independently of the visible examples.

## Metric and mathematical limits

Strict parsing follows the notebook literally: inspect the body before the first period, take text after its last `=`, require only digits, and compare its integer value to the sum. Direct answers have no `=`. A period is not required, so a correct numeric completion at the length cap can pass. The loose checker accepts the correct answer's **substring**, including inside a larger number, anywhere before the first period.

Scratchpad usage means an `=` occurs in the completion body before the first period. It does not verify the partial sum, valid reasoning, self-correction, an “aha moment,” or general reasoning ability. The pretrained teacher deliberately makes the worked-answer format more reliable. This is not reasoning emerging from an untrained model.

Length counts all generated non-padding characters, including EOS when present. Both verifiers operate on exactly the same completions. Because strict acceptance implies loose acceptance here, their acceptance-rate difference equals the false-accept fraction.

The KL readout is the notebook's sampled k3 expression `exp(d) − d − 1`, where `d = log πref − log πθ`, averaged over non-padding completion tokens and then equally over completions. Evaluation computes it independently even when β = 0; the notebook's β = 0 training log instead stores an uncomputed placeholder zero. Evaluation uses numerically stable `expm1(d) − d`; base/reference identity gives exactly zero. It is a sampled estimate, not exact sequence-distribution KL. The training softmax includes PAD while sampling suppresses PAD, following the homework; this is another reason not to present it as an exact divergence calculation.

This is one-step on-policy, group-relative policy-gradient training. It has neither full GRPO's clipped importance-ratio objective nor repeated updates per group. Demo 1's derivation is not repeated. These short arithmetic experiments illustrate incentive design; they do not reproduce DeepSeek-R1's scale, benchmark results, reasoning traces, or specific process-reward-model hacking experiments. Relevant paper sections: [rule-based rewards §2.2.2](https://arxiv.org/html/2501.12948v1#S2.SS2.SSS2), [behavior under RL §2.2.4](https://arxiv.org/html/2501.12948v1#S2.SS2.SSS4), and [unsuccessful approaches §4.2](https://arxiv.org/html/2501.12948v1#S4.SS2).

## Differences from the homework's recorded results

The completed notebook reports base pass@1 values around 63–65.8% on 500 stochastic examples; this run measures 61.8% on 1,000. Its unregularized 200-step result is 98.8%, versus 97.0% here. The notebook's 300-step demonstration is not the budget used by this page. Strong β = 1 accuracy is 78.0% there versus 79.5% here; λ = 0.1 scratchpad use is about 21% there versus 21.5% here. Different evaluation samples/RNG, question-generator seed, PyTorch version and execution settings preclude claiming exact notebook reproduction. Qualitative trends agree; the page uses only this newly recorded run's values.

The notebook reports loose training reward 98.1% versus separate strict evaluation 89.8%. That is not a matched-completion hacking-gap measurement. Our paired evaluation gives loose 98.1%, strict 85.9%. Its displayed `4+8+2=12+2=16.` example is rejected by **both** verifiers (14 never appears), so we do not use it as a verifier exploit.

## Reproduce and validate

For development only, create a Python environment and install `training/requirements.txt`, then from the collection root:

```sh
python reasoning/training/record.py
python reasoning/training/validate.py
```

`record.py` resumes completed configurations. To independently regenerate everything without overwriting shipped assets:

```sh
DEEPSEEK_RECORD_DIR=/tmp/deepseek-reproduction python reasoning/training/record.py
```

The original recording and an independent full rerun produced identical SHA-256 hashes for all 36 unique exported checkpoints and identical generated completions at all 42 configuration/checkpoint evaluations (the shared base appears seven times). Timing fields naturally differ. `runs.json` contains configuration, initial-checkpoint hashes, per-update training logs, and evaluations at updates 0, 25, 50, 100, 150 and 200. No displayed metric is interpolated between runs. Graph lines merely connect measured checkpoints.

Run `tests/reasoning-checks.py` with Python Playwright and installed Chrome. It checks a GitHub Pages repository prefix, numerical parity, seeded autoregressive context dependence, all supported configurations, playback/pause/reset/switch races, verifiers/reward, actual mismatch labels, metric sources, reduced motion, dialog accessibility, token-layout stability, and 1440/1024/768/390px layouts. `training/validate.py` checks tensor architecture, hashes and compatibility of every checkpoint; re-verifies every stored completion and metric; independently recomputes KL from every checkpoint and its saved completions; and tests sample-normalized advantages and the direction of a real gradient update. The original Demo 1 numerical/browser suite also remains applicable.

Browser inference uses a dependency-free, KV-cached implementation of the exact two-layer architecture in `tinygpt.js`, with an error-function GELU approximation. Float64 accumulation reads original float32 weights. PyTorch logit fixtures cover the base and every final configuration; browser parity is tested rather than assumed. Generated tokens come from fresh seeded categorical softmax draws, stop at EOS or 10 characters, and run off the main thread. Token presentation respects reduced motion. Worker results and playback callbacks are rejected after reset/configuration changes. A failure shows a visible error instead of silently substituting canned outputs.

## Browser feasibility and performance

Live inference is practical and avoids a large runtime dependency. Browser training was investigated with a separate TensorFlow.js 4.22.0 TinyGPT workload probe (`training/browser-probe.html`, not loaded by the demonstration). It validates logits and the policy-gradient loss against the PyTorch base, runs the ten batched autoregressive forward lengths for 256 completions, and differentiates the real length-normalized policy-gradient objective. It reports cold and warmed timings for WebGL and CPU. This is a workload probe, not an independently validated training implementation: it uses a recorded on-policy group and excludes reward generation, KL, clipping and resampling for its second timing. It supports the reliability decision, not a claim that browser training is impossible.

TensorFlow.js's [official environment guide](https://www.tensorflow.org/js/guide/platform_environment) notes backend-specific behavior and warmup costs. Actual performance depends heavily on device, backend, browser and GPU availability; headless Chrome timings are not a prediction for every audience laptop. Recorded checkpoints make the full 200-update comparisons immediate and consistent on a static site. On the validation machine, headless Chrome generated responses in a median 2.8 ms (95th percentile 9.8 ms, including local checkpoint fetch when needed). The WebGL workload probe measured approximately 31.9 seconds cold, then 0.243 seconds warmed; CPU measured approximately 9.0 seconds both cold and warmed. Even warmed WebGL workloads across 200 updates would consume roughly 49 seconds before startup and omitted work. The fast playback avoids this delay. These timings are device-specific, and local HTTP fetch timings do not estimate public-network downloads. Measured results are recorded in `validation.json`.

## AI-assistance disclosure

Suggested presentation wording: “The demonstration's interface, browser inference port, recording utilities and validation were developed with AI coding assistance. The technical foundation is our completed HW5.1 TinyGPT/RLVR notebook. Curves, checkpoints and evaluation examples come from genuine deterministic PyTorch training runs; displayed responses come from their genuine recorded evaluations, and the retained browser inference kernel is numerically validated against the trained models. This is an educational miniature, not a reproduction of DeepSeek-R1's results.”

The collection now connects the lessons with a compact four-logit versus token-generation comparison and an accessible scroll link. Each experiment leads with its investigative question; β is tied to Demo 1, and the length-shaped reward equation stays beside the relevant control. Connector refinements in Demo 1 preserve the captured sample grid while adding clear vertical corridors and a centered single-row collection bus.

The training conditions shown before playback come directly from `assets/runs.json`: 32 training questions × 8 responses (256 completions) per update, 200 updates, the selected verifier, β, and λ. Evaluation uses 1,000 separate question draws × one completion, with repeats possible; these are not the training groups. The selected experiment explains its reward before playback. In D, only the selected verifier supplies the training rule. The instructional section compares both rules on the same completion; the training section shows only the selected rule plus actual final-answer correctness.

Playback has separate Watch training/Play, Pause, Step and Reset controls. Its default cadence is 2.5 seconds between saved models, independent of reduced-motion preferences. In A–C, Step advances through updates 0, 25, 50, 100, 150 and 200; in D it advances through every ten updates. It never simulates an unsaved gradient step. Pausing permits inspection of the current recorded evaluation response in all four tabs. At the final model, the findings area shows run-specific measured results; configuration changes and Reset restore the initial observations. No weights or evaluation measurements are interpolated.

## Selected-verifier evaluation

The primary D metrics are **Responses rewarded**, **True final-answer accuracy**, and their difference in percentage points. At update 200 these remain 98.1%, 85.9%, and 12.2 percentage points for loose training; 97.0%, 97.0%, and zero for strict training. The original raw JSON `gap` remains loose-minus-strict acceptance; no original fields were modified. Reward 1 does not promise a positive advantage or increased probability: it depends on the other rewards in a training group.

## Reward Hacking refinement and reproduction

Reward Hacking alone uses `assets/reward-hacking-checkpoints.json`: 21 checkpoints at updates 0, 10, …, 200 for the loose and strict unregularized runs. The original `runs.json`, update-25 weights and evaluations, and all original assets remain unchanged; tabs A–C retain their original six frames. The extension adds 32 unique 411,648-byte weight files and 32 evaluation files (no duplicate shared weights). Recorded-response playback does not download model weights, keeping it lightweight.

`training/extend_checkpoints.py` loads the original float32 base and reruns the unchanged training procedure. It saves/restores the training RNG through the original evaluation utility. Before publishing additional files locally, it compares all ten original nonbase checkpoint hashes, full evaluation files, and both 200-entry training histories exactly. All comparisons passed. The metadata includes these comparisons; it does not replace original provenance. Re-run with the existing PyTorch environment: `python reasoning/training/extend_checkpoints.py`.

The verifier lesson uses the exact user-approved order in `assets/verifier-examples.json`, verified by `training/curate_verifiers.py` against original source rows and the existing `homework.py` verifiers. The active collection has 17 loose-only accepts, two both-accepts and one both-reject; all 20 have intermediate arithmetic and integer final answers. The exact approved list has 17 questions without a zero operand, rather than the brief’s stated 16; examples 3, 9 and 17 contain zero. No example was changed to force that count. Example 6’s exact source match is zero-based row 19. All other supplied row indices match.

Only the lesson’s rendered responses omit the terminal period. The raw recorded completion, source hashes and verifier input keep the period intact; all other generated characters are preserved. The navigation note explains this display convention. Card and navigation slots remain stable across examples. Full provenance and the verified source table are in [the approved-example validation report](approved-examples-validation.md). These curated examples are never used to estimate rates or replace the unfiltered training playback.

The separate training section samples an evaluation row using `evaluationIndex(step, ordinal, n)` in `reward-hacking.js`. This fixed integer hash depends only on the update number, requested response ordinal and evaluation length—not correctness, reward, completion format or training rule. The same step and ordinal select the same question index across the strict/loose runs. There is no additional response-sampling control; playback uses ordinal zero at each checkpoint. These are recorded evaluation responses, not causal training samples or live browser inference. Full metrics use all 1,000 completions, including malformed responses. The fixed 200-update, single-seed and in-distribution evaluation limitations remain unchanged.

`tests/reward-hacking-checks.py` verifies curated provenance, every extended checkpoint hash and evaluation rate, independent navigation, selected-rule scoring, unfiltered selection, metric/graph alignment, pause/reset behavior, and preserved tabs A–C. `tests/cumulative-checks.py` covers Demo 1’s cumulative counts and shared scale.

## Current Reward Hacking presentation

The approved verifier lesson is unchanged. Training now starts with verifier-choice buttons, the exact rule description, compact conditions, playback controls, an update counter and empty graph axes. Watch Training begins at the shared pretrained checkpoint (update 0). Step advances to the next genuine checkpoint; Before Training and After Training explicitly inspect the endpoints. Watch retains the 2.5-second checkpoint cadence. Reset and switching verifiers clear the displayed response, metrics and curves. No optimizer runs in the browser.

The graph is **Reward versus true accuracy**. The solid 7px periwinkle curve is Responses rewarded under the selected verifier. A 4px pink dashed curve, drawn afterward, shows True final-answer accuracy. Strict-run coordinates coincide exactly; no values or curve positions are offset. Plot height is 330px, 65% above the previous 200px display. Default notes are limited to the experimental disclosure and a measured final conclusion. Configuration, provenance, evaluation details, per-response explanations and scientific qualifications remain in the Math Details popup.

See [the usability validation report](usability-validation.md) for behavior, file preservation and browser results.

## Unified four-tab structure and provisional candidates

All four tabs now separate conceptual examples from recorded training. A–C use 20 **provisional** candidate sets each, pending explicit user approval. They are not finalized. [Review every exact completion, source record, configuration, checkpoint, token count and KL value](candidate-examples-review.md). The approved D manifest and conceptual lesson remain unchanged.

A inspects the same strict/no-penalty run regardless of Direct, Scratchpad or Both selection. The usage bar and overall pink dashed accuracy curve always use the full evaluation. Conditional accuracy divides correct responses in that format by its count. Very small counts are flagged; zero-denominator rates are unavailable and their curves have gaps. The final unregularized evaluation has only five direct responses (40% correct), compared with 995 scratchpad responses (97.2864% correct). Their usage-weighted mixture is 97% overall. This is not evidence that scratchpads causally improve accuracy or emerged from scratch.

B now selects β = 0, 0.25, 0.50, 0.75, 1.00 using a numerical slider (midpoint 0.50). Five-way provisional candidate sets use matched question indices at update 200, include realistic individual-response variation, and label KL as a whole-checkpoint evaluation estimate. C’s conceptual λ slider continuously re-scores fixed responses from 0 to 0.20 in steps of 0.01. Its training slider selects only the recorded λ = 0, 0.05, 0.10, 0.15, 0.20 runs, with midpoint 0.10. Legacy β = 0.20 and λ = 0.02 runs remain preserved in the assets. Original token counts include the terminal period even when the period is omitted from conceptual displays. Final reward can be negative; mean final reward is accuracy minus λ times mean token length.

Watch Training starts with the initial recorded checkpoint, Play resumes, Step moves to the next genuine checkpoint, Reset hides the training card, and Before Training/After Training inspect the actual endpoints. A and C retain updates 0/25/50/100/150/200; B uses genuine every-five-update evaluations filtered by the shared 5/10/25/50 selector (default 10); D retains its genuine every-ten-update sequence. Usage-bar width interpolation is presentation only; all labels, numerical values and graph points refer to measured checkpoints.

`recorded-labs-core.js` derives rates directly using the unchanged verifier and scratchpad classifier. `training/validate_strategy_metrics.py` independently verifies all 66 strict-verifier configuration/checkpoint summaries, original flags/lengths, reward means and the weighted identity. [Derived validation data](strategy-metrics-validation.json) are separate from the original records.

The browser inference kernel and workers are unchanged and remain available for numerical/autoregressive validation; the current educational UI uses recorded evaluations. See [the four-tab implementation report](four-tab-validation.md) for tests and limitations.

## Math Details and walkthrough framing

All four tabs use the same dark Math Details modal, with tab-specific equations, the preserved shared mathematical background, and the full experimental methodology. Close, Escape, and backdrop dismissal are supported. See [viewport and modal validation](viewport-modal-validation.md).

## Expanded coefficient experiments

Five additional runs use the identical audited pipeline, pretrained checkpoint, frozen reference, seeds, optimizer, sampling, evaluation and checkpoint schedule; only β or λ differs. All seven original runs and 142 original asset files are preserved. See [the results and validation report](expanded-configurations-validation.md) and [provisional comparison candidates](candidate-examples-review.md).

## KL strength comparisons

Tabs B and C compare recorded configurations within Watch Training. Each accuracy graph now has a Compare All checkbox synchronized with the checkbox on its KL or mean-length graph. When disabled, accuracy shows the selected coefficient's solid curve and the selected run's pink dashed true-accuracy curve. When enabled, the other four coefficient curves also appear as dashed lines in the same blue-to-purple colors used by the companion graph. Both selected curves use the identical recorded final-answer correctness rate. The thin solid coefficient curve is drawn first and the pink dashes last, with no data offsets. These are redundant views of the same metric, not distinct rewards. Length-adjusted reward remains a separate metric. All curves use genuine measured checkpoints at the selected evaluation interval. See [checkpoint validation](uniform-evaluation-validation.md).

## Synchronized KL training graph

Tab B’s training KL plot now shows all five primary β configurations through the current optimizer update, using the same coefficient colors and shared axis scale. The selected coefficient is emphasized with a 3.5px solid line; other curves remain 3px, dashed, and fully visible. Before Training/Reset show the genuine update-0 baselines, and After Training shows the complete recorded trajectories. Selected responses, usage and accuracy still come from the slider-selected run. There is no standalone third comparison section. The synchronized accuracy comparison uses the same selected run, shared interval, playback coordinate, and comparison setting. See [current dense graph validation](dense-evaluation-validation.md).

## Uniform KL evaluations and continuous graph reveals

All five KL trajectories were reproduced from the same pretrained weights with unchanged seeds, optimizer, learning rate, generation and evaluation settings. The added evaluations preserve RNG state; every original optimizer-history entry, checkpoint and metric matches. `assets/kl-checkpoints.json` contains the 41-frame schedules. `training/record_dense_kl.py` records them; `training/validate_dense_kl.py` reloads all 200 non-base checkpoints and reproduces their 200,000 completions exactly.

The Tab B evaluation interval defaults to 10 updates and offers 5, 10, 25 and 50. It filters genuine archived evaluations, never the optimizer budget. Changing it pauses playback and selects the latest available checkpoint at or before the current update. Metrics, response cards, usage and graph points all follow that checkpoint.

All Demo 2 training plots retain their SVG axes and curve nodes and use one shared pausable linear reveal clock per controller. A horizontal mask moves continuously between genuine measured endpoints; numeric values, tooltip values and marker locations remain actual measurements. Before/After and reduced motion show exact endpoints immediately. Checkpoint spacing follows the selected evaluation interval. [Full training, data and browser validation](dense-evaluation-validation.md).

## Continuous graph playback and interpretation

All four tabs use one linear 0–200 presentation timeline, taking approximately 50 seconds for a complete automatic run. Recorded evaluations are preloaded before the clock starts. Checkpoint transitions do not restart the clock or add per-checkpoint holds. Graph paths retain straight segments through recorded measurements. Cards, counters, usage counts, and numeric metrics change only when the timeline reaches an actual checkpoint. Usage-bar widths interpolate only for visual continuity and use that same clock. Pause freezes all these visual changes, and Resume continues from the paused position. Manual Step jumps directly to the next selected recorded checkpoint. Changing the interval pauses and maps the visual position to the preceding available measurement.

Short interpretations appear beneath each training graph. The scratchpad observation is explicitly limited to this recorded run. KL and length explanations describe incentives and possible trade-offs rather than monotonic or universal outcomes. The strict-verifier caption explains coincident reward and accuracy curves. Selected coefficient values remain on their sliders and in bold, series-colored legends rather than repeated graph badges. Selected comparison lines use thin 3.5px solid strokes, other configurations use 3px dashed strokes, and the selected accuracy's 2.8px pink dashes are drawn last so coincident curves remain distinguishable. No coordinates are offset.

`tests/demo2-continuous-checks.py` checks measured endpoints, checkpoint crossings, constant clock velocity, pause/resume, discrete stepping, parameter selection, Compare All, reset, final completion, and desktop/mobile layout. `tests/recorded-clock-checks.mjs` checks the clock independently. All original evaluation files, model weights, curated examples, and training functions remain unchanged.

Watch Training renders the initial recorded response and metrics before smoothly scrolling the playback controls near the viewport top. Automatic playback starts after the initial scroll settles. Resume and checkpoint updates never refocus the page, and users remain free to scroll. Reduced-motion preferences use immediate positioning. `tests/training-focus-checks.py` covers all four tabs at desktop and mobile widths.
