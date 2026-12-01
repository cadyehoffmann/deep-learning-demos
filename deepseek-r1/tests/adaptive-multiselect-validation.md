# Adaptive history and multi-select conceptual comparisons

> Historical validation snapshot. Some controls and terminology were refined afterward. See [the final publication verification](release-validation.md) for the final implementation and checks. Screenshot paths below identify local review artifacts; these images are not published.

Validated locally on 2026-11-30 in Chrome through Playwright. Builds on the prior mean-line, deduplicated-response and discrete-control refinements. Nothing was staged, committed, pushed or deployed.

## Implementation

`policy-visualization.js` now uses a single width-aware history renderer for the main and Step 4 policy displays. Small histories retain the original marker dimensions and spacing. Marker width and spacing decrease continuously as the available width is exhausted, with a legibility floor of 3 CSS pixels and a 1-pixel gap. Once historical samples cannot fit at that floor, a solid green/red strip replaces historical individual markers. “Compact sample history” identifies the strip as observed history, not a probability. Exact numerical totals remain visible.

A `ResizeObserver` recomputes the representation from actual container geometry, CSS marker dimensions and sample counts. No fixed sample-count thresholds or horizontal history scrollbars are used. Current watched-group samples stay separate, individually identified, fully opaque markers beside the historical strip. If necessary, current samples wrap into additional rows rather than being aggregated. Both views use the same round records and sample identities. As before, totals count completed-round samples; pending watched samples are labeled separately until commitment. After commitment, the current highlight is included in the total, not counted again. Resizing, replay and review are presentation-only.

Conceptual KL/length controls now use independent native checkboxes. All five options start selected in both tabs. Select All has a native indeterminate state for partial selection. At least one coefficient remains selected; deselecting Select All retains the lowest selected value. Controls retain focus during changes, preserve selections across examples, and keep the two tabs' selections independent. Recorded training remains single-select native radio inputs with its original defaults and reset behavior. Graph Compare All controls are unchanged.

Comparison cards have equal widths/heights, ascending coefficient order and aligned metrics. Five columns fit in the tested 1280-, 1440- and 1920-pixel desktop views; narrower views wrap without horizontal scrolling. Each λ card contains separate direct/scratchpad calculations, preserving correctness reward, original token count, token cost and signed final reward. Generated responses remain shared above the cards. KL cards show genuine checkpoint-wide mean KL and its coefficient-weighted value. Duplicate completions are displayed once with all original coefficient associations. No per-response policy-gradient or total-loss values were introduced.

Collection/Demo 2 README descriptions and the length Math Details control wording are updated. No model, experiment, verifier or training mathematics was modified.

## Validation results

| Suite | Result |
| --- | --- |
| Browser numerical/training engine suite | 22 passed |
| `adaptive-samples-checks.py` | 295 passed |
| `concept-radio-checks.py` (conceptual multi-select / training radios) | 1,186 passed |
| `demo2-continuous-checks.py` | 159 passed |
| `training-selection-checks.py` | 131 passed |
| `step4-fit-checks.py` | 42 passed |
| `next-round-checks.py` | 28 passed |
| Endpoint-selection and recorded-clock Node suites | Passed |
| Changed JavaScript syntax and `git diff --check` | Passed |

Adaptive coverage includes all supported G = 2–32, each with 90 genuine stochastic training rounds plus a new watched group, at widths 1440, 768, 390 and 320. Exact source counts and current-group identities are checked in both views, including the strip's represented sample count. Geometry assertions check no horizontal history scrolling, escaped marks or unreadably narrow individual markers. A fixed real history is resized through individual → compressed → compact → individual states. Full-application checks use real controls for small/medium histories, 100 G = 32 training rounds (3,200 samples), a fresh highlighted group, policy updates, backward review, replay and reset. Current samples are brighter than history; reset clears both views.

Conceptual coverage exercises every one of the 20 examples in both tabs with each coefficient individually, all coefficients together, and three intermediate combinations. Tests check exact recorded response text, deduplication, source evaluation associations, coefficient order, actual numerical costs/rewards, negative rewards, equation fit, Select All/indeterminate states, minimum selection, selection persistence and keyboard focus. Responsive widths span 320, 390, 768, 1024, 1280, 1440 and 1920. All ten genuinely trained configurations are still selectable through their independent training radios, with correct checkpoint highlighting.

Continuous playback, Step 4 framing and consecutive-round checks cover automatic/manual progression, pauses, reset, both Reward Hacking verifiers, comparison graphs and genuine measured endpoints. Video-free temporary copies of the continuous and Step 4 suites were used; their assertions were unchanged.

`git diff` confirms no changes to `reasoning/assets/`, `reasoning/training/`, `model.js`, `training.js`, `app.js`, `playback.js` or `walkthrough-camera.js`. The existing preservation snapshot still matches all 1,077 unrelated local files. Git's index remains empty.

## Review screenshots

| State | Screenshot |
| --- | --- |
| Small history, individual markers | `/private/tmp/adaptive-small.png` |
| Medium history, compressed markers | `/private/tmp/adaptive-medium.png` |
| Large history, solid strips | `/private/tmp/adaptive-large.png` |
| Large history with fresh individual samples | `/private/tmp/adaptive-large-fresh.png` |
| Step 4, same history | `/private/tmp/adaptive-step4.png` |
| Five β cards in one desktop row | `/private/tmp/multiselect-B-1440.png` |
| Five λ cards in one desktop row | `/private/tmp/multiselect-C-1440.png` |
| Mobile sample history | `/private/tmp/adaptive-mobile.png` |
| Mobile KL comparisons | `/private/tmp/multiselect-B-390.png` |
| Mobile length comparisons | `/private/tmp/multiselect-C-390.png` |

These screenshots were visually reviewed and are temporary artifacts outside the repository. The medium screenshot uses genuine G = 4 training with β = 5 and a viewport that demonstrates compression; thresholds are not selected by a hardcoded count.
