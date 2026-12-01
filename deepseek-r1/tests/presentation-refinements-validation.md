# Mean-line and conceptual presentation refinements

> Historical validation snapshot. Some controls and terminology were refined afterward. See [the final publication verification](release-validation.md) for the final implementation and checks. Screenshot paths below identify local review artifacts; these images are not published.

Validated locally on 2026-11-30. Builds on the approved adaptive-history and multi-select implementation. No staging, committing, pushing or deployment was performed.

## Changes

- Demo 1 measures the rendered SVG text bounding boxes before drawing the mean marker. The line is interrupted only where its stroke intersects text. Gaps use two pixels of vertical padding, overlapping gaps are merged, and dash phase remains tied to the same origin across segments. The endpoint and deviation arrows share one geometric junction value. Measurement is refreshed when the plot renders, becomes visible or resizes. Rewards, dot distribution, deviations and statistics are unchanged.
- Conceptual coefficient checkboxes are plain, clickable native controls with periwinkle checks. Individual filled backgrounds and borders are removed. Existing all-selected defaults, Select All/indeterminate behavior, minimum selection, keyboard focus and persistence are retained. Training radios are unchanged.
- Length examples use one direct-response column and one scratchpad-response column. Original response headers retain arithmetic, reasoning/final-answer indicators, correctness reward, original token count and correctness-based borders. Selected λ calculations stack beneath their corresponding response, with matching coefficients aligned on desktop. Mobile follows each response with its own calculations. Cards omit repeated fixed-quantity labels, show the actual worked substitution and token cost, and emphasize signed final reward in green/red/neutral according to its numerical sign.
- KL introduces the general objective once, with defined symbols and a labeled KL penalty. The five-column cards show mean KL divergence, multiplication and weighted KL penalty to four decimal places. Computation still uses the full-precision recorded value. No barred k3 notation or repeated units remain in the main cards. The concise interpretation refers explicitly to separately trained policies and derives its observation from the selected actual measurements.
- Math Details preserves the sampled k3 equations, context/current/reference definitions, derivation and averaging procedure. It explicitly defines nats and nats/token and distinguishes the general objective from the sampled implementation and evaluation estimates. Relevant README descriptions are updated.

## Mathematical and experimental verification

The implementation retains `k3 = exp(d) - d - 1`, with `d = log(reference probability) - log(current probability)`. At a fixed context, the current-policy expectation of the probability ratio is 1, so its expected value equals conditional current-to-reference KL. The implementation averages non-padding generated-token estimates within each completion, then averages completion means equally across evaluation responses. This is not a pooled-token average or an exact full-distribution/whole-sequence calculation.

Every conceptual length result is checked against the original correctness reward minus λ times its recorded generated token count. Positive, negative and zero results are checked against actual computed CSS colors. Correctness borders/indicators remain independent of length-adjusted reward.

Every KL card is checked against its original source configuration and evaluation filename. Displayed means and weighted terms are rounded only for presentation; weighted penalties use the original full-precision floating-point measurement. No per-response policy-gradient loss, total training-batch loss or missing experimental value was introduced. Original completions, provenance, model weights and evaluation files are unchanged.

## Validation

| Suite | Result |
| --- | --- |
| Numerical/training engine browser suite | 22 passed |
| `mean-collision-checks.py` | 9 assertions covering 2,232 group-composition/viewport combinations |
| `concept-radio-checks.py` | 1,382 passed |
| `math-popup-format-checks.py` | 217 passed |
| `adaptive-samples-checks.py` | 295 passed |
| `demo2-continuous-checks.py` | 159 passed |
| `training-selection-checks.py` | 131 passed |
| Endpoint-selection and recorded-clock Node suites | Passed |
| Changed JavaScript syntax and `git diff --check` | Passed |

Mean-marker geometry is checked for all 558 binary reward compositions at G = 2–32 at each of widths 1440, 1024, 768 and 390. Checks independently assert no text intersections, no unnecessary gaps, minimal padded gaps when needed, dash-phase continuity and exact arrow-junction endpoints. Explicit examples include means 0, 0.25, 0.5, 0.75, 14/15 ≈ 0.933 and 1. The 0.933 plot has one uninterrupted dashed segment; 0.5 has a minimal tick-label gap. Composition exploration preserves the training snapshot.

Conceptual coverage includes all 20 examples in both tabs, every coefficient individually, all five together and intermediate combinations. Checks include exact genuine response text/deduplication, source associations, full-precision multiplication, displayed precision, actual reward calculations, computed sign colors, selection persistence, Select All states, keyboard focus, training radio configuration mapping and checkpoint highlights. At suitable desktop widths, KL uses five equal columns; length cards align by λ in two response columns. Responsive checks cover widths 1920, 1440, 1280, 1024, 768, 390 and 320.

Visual review and an additional narrow-width probe found that the simple KL penalty relationship overflowed its container by 18 pixels at 320 pixels. It now wraps onto two mathematical lines only when its actual container is narrower than 300 pixels, recalculating on resize. Font sizes are preserved. Final measured client/scroll widths agree: 1054/1054 at 1440, 337/337 at 390 and 271/271 at 320. No conceptual equation requires sideways scrolling in the final responsive checks.

All five Math Details popups render without errors at desktop/mobile widths. Existing playback tests retain genuine measured endpoints, graph comparisons, pause/resume, precise stepping, reset, verifier styles and checkpoint highlighting. Adaptive sample regressions cover all supported group sizes, thousands of samples, current-round highlighting, both displays, resizing, replay and reset.

`git diff` confirms no changes to `reasoning/assets/`, `reasoning/training/`, `model.js`, `training.js`, `app.js`, `playback.js` or `walkthrough-camera.js`. The adaptive renderer and its styling were preserved during this pass. All 1,077 unrelated files still match the preservation snapshot. The Git index is empty.

## Screenshots

| Requested view | Review image |
| --- | --- |
| Continuous mean marker at 14/15 ≈ 0.933 | `/private/tmp/mean-collision-0933.png` |
| Minimal collision gap at mean 0.5 | `/private/tmp/mean-collision-0500.png` |
| Simple coefficient checkboxes | `/private/tmp/refined-checkboxes.png` |
| Two-column length layout, all coefficients | `/private/tmp/refined-C-1440.png` |
| Two-column length layout, two coefficients | `/private/tmp/refined-C-two.png` |
| Simplified five-column KL comparison | `/private/tmp/refined-B-1440.png` |
| Mobile length layout | `/private/tmp/refined-C-390.png` |
| Mobile KL comparison | `/private/tmp/refined-B-390.png` |
| Narrow KL objective at 320 pixels | `/private/tmp/refined-B-320.png` |

Screenshots are temporary review artifacts outside the repository. Mean screenshots use the existing independent group-composition explorer, not invented experimental records.
