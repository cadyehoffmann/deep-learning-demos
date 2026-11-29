# Uniform evaluation checkpoints and shared Demo 2 intervals

All ten unique trained configurations now have 41 genuine recorded evaluation checkpoints, from optimizer update 0 through 200 in increments of five. The correctness-only / zero-KL / zero-length / strict-verifier baseline is one shared trajectory and one set of assets.

## Additional training and evaluation

The unchanged pretrained `base.bin` was used to reproduce five original 200-update trajectories: `length005`, `length01`, `length015`, `length020`, and `loose`. No additional pretraining or optimization beyond those original trajectories was performed. Each run's complete 200-entry optimizer history matched. All 41 previously saved non-base checkpoints from these five runs matched weights, metrics, and evaluation file bytes. The five already-dense KL configurations were reused.

The missing data required **159 new measured checkpoints**, **159,000 newly recorded completions**, and **318 new files** (159 float32 weight files and 159 full evaluation files). The four length runs each needed 35 checkpoints; the loose-verifier run needed 19. Existing files were not rewritten. All pre-existing experimental assets and Demo 1's files match their starting SHA-256 hashes.

Training retains seed 1, AdamW at 3 × 10⁻⁴ with weight decay 0, 32 questions × 8 completions per optimizer update, gradient clipping at 1, two CPU threads, and the original reward functions and GRPO-style loss. Evaluation retains 1,000 question draws, problem seed 12345, sampling seed 202511, temperature 1, and at most 10 generated characters, including period termination. Torch RNG and the local Python prompt RNG were checked around each additional evaluation. Optimizer histories remain identical. These are the same single-seed, in-distribution experiments, not unseen-question tests.

Independent validation reloaded **400 trained checkpoints** from all ten configurations, reproduced **400,000 autoregressive completions byte-for-byte**, and matched all saved metrics, rewards, lengths, hashes, and classifications. All source histories and final results remain unchanged.

| Reproduced run | λ | Verifier | Final true accuracy | Final mean tokens |
|---|---:|---|---:|---:|
| `length005` | 0.05 | strict | 88.1% | 4.566 |
| `length01` | 0.10 | strict | 87.1% | 3.770 |
| `length015` | 0.15 | strict | 87.0% | 3.161 |
| `length020` | 0.20 | strict | 78.9% | 2.877 |
| `loose` | 0.00 | loose | 85.9% | 7.431 |

## Interface

A shared question component keeps the rendered question on the left and the correct-answer label separately on the right, wrapping the label to another row where needed. Both curated and recorded-training cards in all four tabs use it. Completion text and verifier-specific highlighting are unchanged.

One segmented control is moved into the active training tab. Its 5/10/25/50 presets default to 10 and persist across tab switches. All graphs, metrics, usage bars, response cards and Step use the same filtered genuine checkpoint sequence, always including 0 and 200. A changed interval pauses playback and maps inspection to the preceding available checkpoint. It does not change training hyperparameters or regenerate responses.

The base checkpoint is held for 1,800 ms at every preset. Automatic cadence is `(50000 - 1800) / (200 / interval - 1 + 0.72)` milliseconds and line-reveal duration is 72% of that cadence. This keeps the nominal full replay, including its final reveal, at 50 seconds for every preset. Manual reveals remain at most 1.8 seconds. Lines still connect real recorded measurements; the moving reveal is presentation only. Numeric values never interpolate. Pause/resume retains the current partial segment. Shared controls and async activation guards prevent stale tab loads from moving the control into a hidden tab.

## Validation

- `tests/shared-interval-checks.py`: **1,337 checks passed**, including all ten configurations, all presets, per-checkpoint graph/metric/response/usage synchronization, shared preference, hidden-tab remapping, real animation/pause, comparison trajectories, rapid tab changes, single-node controls and viewport layouts at 1440, 1024, 390 and 320 pixels.
- `reasoning/training/validate_dense_all.py`: **400 checkpoints / 400,000 exact recorded completions** reproduced.
- Real-time complete replay: **50.24 seconds** at a 5-update interval and **50.07 seconds** at a 50-update interval, including the final reveal. Both Before Training → Play and a fresh Watch Training use the same base hold.
- Existing regression suites passed: **248** mathematical/comparison checks, **592** dense-playback checks, **1,268** four-tab checks, **341** approved-recording checks, and **49** inference/parity checks. No browser or MathJax exceptions occurred.
- All six browser/data suites passed: **3,835 checks** in total.

Reproduce with the existing pinned environment:

```sh
python reasoning/training/record_dense_all.py
python reasoning/training/validate_dense_all.py
python tests/shared-interval-checks.py --full-playback
```

No staging, commit, push or deployment is part of this change.
