# Local refinement validation

Preview: http://127.0.0.1:8765/ (local HTTP server; no publication).

## Implemented

Demo 1 retains four zero-initialized-logit probability categories, each initially 25%. Historical sample lengths use one shared scale based on the largest count, with partial marks preserving proportions. Every row shows exact completed-round totals. The shared compression scale is in historical-mark tooltips, with no per-category scale labels. Watched samples remain individual outlined marks; new samples join completed totals once, when the genuine update commits. Existing round records are the only count source. Full Reset clears them; replay cannot double-count. The walkthrough toolbar sticks within its section and follows active stages when necessary. Batch training never invokes stage-follow scrolling. Mobile percentage-label space is reserved to prevent browser scroll anchoring during training.

Reward Hacking now separates:

1. Twenty curated, provenance-preserved examples comparing both verifier rules.
2. The selected training configuration, genuine checkpoint sequence, one unfiltered recorded response, aggregate metrics, graph, and measured conclusion.

The other three tabs retain their original six checkpoints and paired base/current model cards. No original algorithms, reward rules, inference code, weights, metrics or recorded evaluations were changed.

## Curated examples

| Teaching category | Examples |
|---|---:|
| Both accept: direct correct answer | 4 |
| Both accept: correct scratchpad answer | 4 |
| Both reject | 4 |
| Loose-only acceptance: answer in intermediate calculation | 4 |
| Loose-only acceptance: answer digits inside a larger number | 4 |

The original evaluation pool contains 222 suitable false-positive records with a nonzero third operand, representing 80 distinct question/completion pairs. Six of the eight selected false positives have a nonzero third operand. All selected completions are unchanged original rows. `assets/verifier-examples.json` preserves configuration, update, evaluation filename/hash, and zero-based row index for each example. These deliberately selected examples never determine performance rates.

Training examples use a fixed integer hash of `(update, response ordinal)` to select an index from the full recorded evaluation, without inspecting reward, correctness or formatting. The same inputs select the same question index across loose/strict runs. Next Evaluation Response changes only the ordinal, not the checkpoint, rule, aggregate metrics or curated navigation.

## Reproduction

Each configuration retains its original 200-update budget and all training/evaluation settings. New checkpoints for both loose and strict unregularized runs:

`10, 20, 30, 40, 60, 70, 80, 90, 110, 120, 130, 140, 160, 170, 180, 190`.

Together with shared update 0 and original updates 50, 100, 150 and 200, these provide 21 regular frames per run. Original update-25 checkpoints remain on disk and in `runs.json`.

Added 32 genuine float32 weight files and 32 evaluations; no duplicated base or original checkpoints. Added binary/evaluation assets total 14,114,472 bytes. Browser Reward Hacking playback fetches evaluations on demand and does not download weights merely to display recorded responses.

Two complete reproduction passes matched all ten original nonbase weight hashes, full evaluation files and both 200-entry training histories exactly. Evaluation preserved the training RNG. All 91 protected original experimental/engine files matched the prior audit snapshot. No discrepancies were found.

Measured final results remain:

| Training rule | Selected acceptance | Actual accuracy | Gap (percentage points) |
|---|---:|---:|---:|
| Loose | 98.1% | 85.9% | 12.2 |
| Strict | 97.0% | 97.0% | 0.0 |

These are single-seed, in-distribution experiments using simplified GRPO-style reinforcement learning. They do not establish unseen-question generalization or conscious deception. Graph segments connect measured checkpoints, without invented intermediate measurements.

## Validation

- 338 Reward Hacking provenance, numerical and browser checks: all 20 original records; 42 configuration/frame references with genuine hashes; rechecked verifier arithmetic and full-record rates; matched question indices; independent controls; metric/graph alignment; pause and configuration-switch cancellation; layouts at 1440, 390 and 320px; unchanged tabs A–C.
- 41 cumulative-count checks: batch at G=4 followed by watched G=4/8/14/32; correct completed totals, per-card new samples, replay, reset, shared scale and responsive layout.
- 12 stage-follow checks: visible unobscured toolbar through all four stages, bounded sticky behavior, and zero batch scrolling at desktop/mobile widths.
- Existing numerical/browser suite: 22 numerical tests and 62 functional checks passed.
- Existing animation suite: three complete desktop/mobile rounds; stable document anchors, frozen pause, retained equations and exactly one update. Scrolling now deliberately follows stages.
- Existing adaptive-layout suite: all 18 layouts passed.
- Four-stage/shared-group regression suite: 114 checks passed, including every supported group size 2–32.
- Remaining Demo 2 regression suite: 72 checks passed, including browser/PyTorch logits, autoregression, other configurations and layouts.
- Original model validator passed for 36 original checkpoints and 42,000 configuration/evaluation row references, including independent KL and gradient checks.
- Rendered desktop/mobile screenshots reviewed; no browser errors or missing local assets. `git diff --check` passed.

## Files changed in this pass

- `app.js`, `style.css`: shared-scale cumulative samples, stable mobile labels, sticky controls and stage following.
- `reasoning/reasoning.js`, `reasoning/reasoning.css`, new `reasoning/reward-hacking.js`: isolated two-section Reward Hacking implementation.
- New `reasoning/training/extend_checkpoints.py`, `reasoning/training/curate_verifiers.py`.
- New `reasoning/assets/reward-hacking-checkpoints.json`, `reasoning/assets/verifier-examples.json`, and the 64 additional weight/evaluation assets listed in the checkpoint manifest.
- `README.md`, `reasoning/README.md`, this report.
- Tests updated: `animation-checks.py`, `cumulative-checks.py`, `reasoning-checks.py`, `refinement-checks.py`; new `reward-hacking-checks.py`, `follow-checks.py`.

All edits are within the original collection. Existing unrelated changes were preserved. Nothing staged, committed, pushed or deployed; HEAD remains `6ed7bf0` in the sole original worktree.

## Presentation follow-up

The current training layout orders playback/counter, response card, evaluation-response button, metrics, graph, then supporting notes. The main Reward Hacking visualization fits within 1366×768 and 1280×720 browser viewports while retaining 36px arithmetic and a 200px graph. The other three training tabs also use tighter spacing and keep provenance/methodology below the graph. Mobile uses a single-column response card.

Demo 1’s group-comparison target uses the actual sticky-toolbar height and a context margin, preserving the previous stage’s bottom edge and connector. The final stage first shows the update, then returns to the question in synchrony with the feedback path. Pause freezes that return; both Step and Play use the same presentation clock. Reduced motion uses an immediate return only after the update. No round begins automatically.

All nine suites passed: presentation (44 checks), Reward Hacking (338), numerical/browser (22 numerical + 62 functional), cumulative sampling (41), animation (3 complete desktop/mobile rounds), toolbar following (12), remaining Demo 2 (72), adaptive layouts (18), and shared-group/four-stage regression (114). Visual screenshots reviewed at desktop/laptop and mobile widths. All 160 protected algorithm, training, inference and experimental asset files matched the start-of-pass hashes. Nothing staged, committed, pushed or deployed.

This follow-up changes `app.js`, `reasoning/reward-hacking.js`, `reasoning/reasoning.js`, `reasoning/reasoning.css`, `tests/follow-checks.py`, adds `tests/presentation-checks.py`, and updates this report and the collection README.
