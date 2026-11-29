# Uniform KL checkpoints and smooth Demo 2 playback

## Genuine additional evaluations

The five existing 200-update experiments (β = 0, 0.25, 0.50, 0.75, 1.00) were rerun from the original pretrained weights. This records real trained weights and evaluations every five updates; it does not continue training beyond the original budget. Each run now has **41 evaluation frames**, including update 0, for **205 frames** across the five configurations. The shared base evaluation is reused.

The reruns added **159 weight/evaluation pairs** (318 new files). All **41 previously saved non-base checkpoints** for these runs—including the additional strict-control checkpoints—matched their weights, evaluation bytes and metrics exactly. All five complete 200-entry optimizer histories matched. The original metadata and assets remain preserved.

`training/record_dense_kl.py` uses the original `homework.py` GRPO-style loss, tokenizer, reward, group advantages and generation functions, and `record.py` export/evaluation functions. Only evaluation/checkpoint frequency is added. The original training scripts are unchanged.

Conditions are unchanged: 102,912-parameter TinyGPT; identical pretrained starting weights and separate frozen reference; 200 AdamW updates; learning rate 0.0003; weight decay 0; gradient clipping norm 1; 32 questions × 8 responses per update; Python prompt RNG and Torch sampling seed 1; two CPU threads; deterministic PyTorch 2.15.0. Advantages retain sample standard deviation plus epsilon 0.0001. Each evaluation uses 1,000 question draws (seed 12345), one autoregressive completion per question (sampling seed 202511), temperature 1, and ten-token maximum with period termination.

Each added evaluation saves/restores the Torch RNG and leaves the training question RNG unchanged. Independent `training/validate_dense_kl.py` reloads **all 200 non-base checkpoints**, checks hashes/finite weights, reruns evaluation, verifies original verifier/classifier/length columns, and reproduces **200,000 completion records byte for byte**. Results are in `assets/kl-checkpoint-validation.json`; original-checkpoint comparisons and RNG guarantees are in `assets/kl-checkpoints.json`.

## Final metrics remain unchanged

| β | True final-answer accuracy | KL (nats/token) | Scratchpad usage | Mean generated tokens |
|---|---:|---:|---:|---:|
| 0.00 | 97.0% | 0.292174819 | 99.5% | 7.164 |
| 0.25 | 91.5% | 0.122435683 | 85.8% | 6.571 |
| 0.50 | 87.1% | 0.066110208 | 72.8% | 5.973 |
| 0.75 | 81.7% | 0.053893184 | 70.9% | 5.880 |
| 1.00 | 79.5% | 0.042187626 | 65.1% | 5.622 |

The experiments remain single-seed, in-distribution observations. Neither accuracy nor KL is assumed to be monotonically ordered at every checkpoint. No new generalization or causal claim is made.

## Interval selection and presentation

A compact four-option **Evaluation interval** control in Tab B defaults to **10 updates**, with 5/10/25/50 choices. It filters genuine checkpoints uniformly across all five configurations in both full comparisons and the training graphs. The replay frame sequence, Step, metric values, strategy usage and response cards use the same filtered records. Every sequence includes 0 and 200. The optimizer budget remains 200. Changing interval pauses replay and selects the last available checkpoint at or before the current update. Other tabs retain their existing recorded frame schedules.

All Demo 2 training plots now keep persistent SVG axes, curve nodes and checkpoint markers. A shared pausable 1.8-second presentation clock per controller reveals connecting straight segments with a horizontal mask. Markers remain at real recorded coordinates and appear only when reached. Numeric values, tooltips and response cards always refer to actual recorded checkpoints; no intermediate measurement is computed from the reveal position. There are no splines, invented peaks or extrapolated data. The 2.5-second checkpoint playback cadence is preserved. Before/After and reduced motion jump to exact recorded views.

Pause/resume includes partial final segments; resuming at update 200 completes that segment rather than restarting the experiment. Reset, parameter changes and tab changes cancel active reveal callbacks. All graphs within a training controller use exactly the same reveal position. Individual true-accuracy curves remain pink.

The comparison palette is ice blue `#BAE6FD`, sky blue `#38BDF8`, royal blue `#5271FF`, lavender `#A78BFA`, orchid purple `#D946EF`, in ascending β order. It is shared by both metrics, legends, markers and coefficient tooltip borders. Marker radii are reduced to 1.8px in training plots and 2.2px in full comparisons.

The inconsistent-density paragraph is removed. The main comparison introduces: “Compare how different KL coefficients affect policy divergence and final-answer accuracy throughout training.” Checkpoint frequency, RNG isolation and evaluation methodology are in Math Details.

## Browser review and verification

The dedicated dense-playback suite verifies every dense source checkpoint and original checkpoint preservation, all four interval presets across all selected models, source-exact metrics/cards/usage, common graph schedules, palette, colored tooltips, persistent SVG nodes, stable axis limits, synchronized growing reveals, hidden future markers, pause/resume/reset, final-segment resume, other-tab reveals, strict reward/accuracy alignment, and desktop/mobile layouts.

Real-time early/middle/late screenshots were inspected. A requestAnimationFrame trace recorded 92 distinct reveal positions with identical KL/accuracy reveal values. This is presentation evidence, not an experimental measurement. The mobile selector keeps all four choices in one segmented row without horizontal overflow.

Original numerical engines, inference workers, all original experimental assets, curated examples and **all Demo 1 implementation/style files** match their starting SHA-256 values. Demo 1 camera code was not modified. No staging, commit, push or deployment occurred.

![Uniform-frequency KL and accuracy comparisons](validation/dense-comparisons.png)

![Mobile interval selector](validation/dense-selector-mobile.png)

## Final test results

- **592** dense-record, interval, metric/card/usage, palette/tooltip and graph animation checks passed.
- Existing suites passed: **908** four-tab checks, **196** full-comparison checks, **341** approved-example checks, **338** Reward Hacking checks, **49** browser inference/path checks, **140** usability checks, **22** numerical tests and **62** functional checks. No browser or MathJax exceptions were reported.
- Final graph-boundary checks passed after ensuring the reveal starts exactly at the preceding checkpoint while measured markers remain fully visible.
- All 200 dense trained checkpoints reloaded and reproduced their complete evaluations exactly. All five original optimizer histories and all prior checkpoints/metrics matched. Every one of the 199 original experimental assets is unchanged; Demo 1 source and styles are unchanged.

[Machine-readable validation summary](dense-evaluation-test-results.json). Reproduction commands, using the existing pinned training environment:

```sh
python reasoning/training/record_dense_kl.py
python reasoning/training/validate_dense_kl.py
```

Original records are checked before new files are installed. Browser viewers use the saved measurements; the interval selector does not launch training or evaluation.
