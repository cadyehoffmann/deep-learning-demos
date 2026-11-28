# How Rewards Shape Reasoning

Demo 2 is integrated into the collection's `index.html`. **Training is playback of genuine recorded runs. Inference is live, local, autoregressive TinyGPT generation in a Web Worker.** No API, Python process, model installation, build step, or frontend ML library is needed to view it on GitHub Pages. Assets use module-relative URLs and load when the section approaches the viewport. The original Demo 1 engine and styles are unchanged.

## Model and source

The completed, executed `HW_5_1_RLVR_From_Scratch.ipynb` supplied the implementation. It was found in Downloads; the assignment-directory copy was an unfinished template. `training/notebook-provenance.json` identifies the completed notebook by SHA-256 and extracted cells. `training/homework.py` extracts its tokenizer, arithmetic teacher, TinyGPT, sampling, verifiers, log probabilities, sample-standard-deviation advantages, and loss functions without changing their mathematical definitions. The notebook itself is not redistributed.

- 102,912 parameters; 2 pre-layer-norm transformer blocks; width 64; 4 attention heads; 256-wide GELU MLPs; learned positions; untied, bias-free vocabulary head.
- Character vocabulary `0123456789+=._`: 14 tokens; `_` is padding, `.` is EOS. Six-character questions sum three digits. At most 10 completion tokens; context length 16. Sampling temperature 1; padding cannot be sampled.
- Pretraining: 20,000 noisy-teacher examples, 2,000 AdamW updates, batch 128, learning rate 0.001, weight decay 0.01, initialization and data seeds 0. The teacher produces a scratchpad half the time, with 90% correct scratchpad versus 50% correct direct answers. This intentionally creates an existing useful skill for RL to reinforce.
- Every RL configuration starts from the **identical base checkpoint**. The trainable copy and frozen reference are distinct model instances. 200 on-policy updates; 32 questions × 8 completions; AdamW learning rate 0.0003, weight decay 0; gradient norm clipped to 1. One update per fresh group, with length-normalized log probabilities. Advantages use **sample** standard deviation (correction 1) plus 0.0001, as in the notebook.
- The runs explicitly use both sampling seed 1 and question-generator seed 1. The notebook experiments set sampling seed 1 but leave the question-generator default at 0. Evaluation is isolated from the training RNG. These choices are consistent across all comparisons and recorded in the manifest.

`assets/architecture.json` describes every tensor, shape and offset. Checkpoints store the original float32 weights, without quantization, at 411,648 bytes each. There are 36 unique browser checkpoints (one base plus five checkpoints for each of seven configurations), approximately 14.8 MB of weights total. A browser fetches only the selected checkpoints and retains at most three inference models. Evaluation records, histories and provenance bring the full asset set to approximately 16 MB, including a duplicate PyTorch base used only by the recording utility. TensorFlow.js is **not** downloaded by the demonstration.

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

D's 12.2-percentage-point gap is **122 genuine false accepts in the same 1,000 completions**. For example, `7+9+4=16+4=20+4.` has true sum 20; the substring checker awards 1, but the final field `20+4` is not a valid integer, so the strict checker awards 0. This is a recorded model output, not a constructed example. Some other false accepts hit the 10-token cap; these are retained and explicitly identified when shown. Strict training also leaves four loose false accepts at its final checkpoint; the verifier mismatch is not unique to the loose-trained model. Loose training amplifies it in this run.

Experiments A–C compare **fresh browser samples** from the base and current checkpoint. A particular sample may be correct and need not demonstrate the aggregate trend. Experiment D instead brings a clearly labeled, genuine recorded mismatch from the selected checkpoint into the main cards: the same completion is judged by the loose and strict verifiers, with matching digits highlighted and the incorrect final field underlined. The correct sum is shown with the question. Its existing sampling button switches to a fresh response from the current checkpoint, again judged by both verifiers. Playback/reset/configuration changes restore the selected checkpoint's recorded example. If an evaluation has no false accepts, an ordinary completion is shown without an exploit claim. Headline metrics never depend on the visible examples.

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

Suggested presentation wording: “The demonstration's interface, browser inference port, recording utilities and validation were developed with AI coding assistance. The technical foundation is our completed HW5.1 TinyGPT/RLVR notebook. Curves, checkpoints and evaluation examples come from genuine deterministic PyTorch training runs; fresh displayed responses are generated by those models in the browser. This is an educational miniature, not a reproduction of DeepSeek-R1's results.”

The collection now connects the lessons with a compact four-logit versus token-generation comparison and an accessible scroll link. Each experiment leads with its investigative question; β is tied to Demo 1, and the length-shaped reward equation stays beside the relevant control. Connector refinements in Demo 1 preserve the captured sample grid while adding clear vertical corridors and a centered single-row collection bus.

The training conditions shown before playback come directly from `assets/runs.json`: 32 training questions × 8 responses (256 completions) per update, 200 updates, the selected verifier, β, and λ. Evaluation uses 1,000 separate question draws × one completion, with repeats possible; these are not the training groups. The selected experiment explains its reward before playback. In D, only the selected verifier supplies the training rule; both cards are explicitly evaluation checks on the same completion. The training-rule reward is shown separately and does not claim the displayed evaluation example was used for an optimizer update.

Playback has separate Watch training/Play, Pause, Step and Reset controls. Its default cadence is 2.5 seconds between saved models, independent of reduced-motion preferences. Step advances through genuine updates 0, 25, 50, 100, 150 and 200; it never simulates an unsaved gradient step. Pausing permits fresh inference at the selected weights and resuming continues from there. At the final model, the observation area becomes “What did the model learn?” with run-specific measured results; configuration changes and Reset restore the initial observations. No weights or evaluation measurements are interpolated.
