# Conceptual comparisons, discrete controls and reward-mean line validation

> Historical validation snapshot. Some controls and terminology were refined afterward. See [the final publication verification](release-validation.md) for the final implementation and checks. Screenshot paths below identify local review artifacts; these images are not published.

Validated locally on 2026-11-30 with Chrome through Playwright. No training, checkpoint, evaluation or curated-example assets were changed. Nothing was staged, committed or deployed.

## Changes and integrity boundary

- The Demo 1 reward mean marker skips the tick-label band and ends at the shared deviation-arrow height. Dot positions, statistics, deviations and plot dimensions are unchanged. The same renderer serves actual sampled groups and composition exploration.
- KL conceptual responses are deduplicated by exact recorded completion. Each displayed response retains all of its coefficient associations; the full source list remains in Math Details. Different recorded responses are retained rather than replaced with one synthetic common response.
- The preserved examples contain checkpoint-wide evaluation KL, not per-response policy-gradient contributions or per-response KL. Following the user's clarification, the comparison displays the genuine evaluation mean and its coefficient-weighted value. The training loss relationship remains symbolic and explicitly distinguishes training-batch KL from evaluation KL. No numerical policy-gradient or total loss was invented.
- Length examples retain their direct and scratchpad responses, correctness annotations and termination-inclusive token counts. Worked calculations use the existing `shapedReward` implementation, including negative results. Separate calculations clearly identify their corresponding responses.
- Native radio inputs select the five genuine configurations in conceptual and training sections. Groups have independent names/state, fieldset legends, whole-label targets, standard keyboard navigation and responsive wrapping. Training selection continues through the existing reset path.
- Collection/Demo 2 README descriptions and the length Math Details control wording reflect radio inputs.

## Results

| Validation | Result |
| --- | --- |
| Numerical/training engine browser suite | 22 tests passed |
| `concept-radio-checks.py` | 276 checks passed |
| `mean-responsive-checks.py` | 253 checks passed |
| `demo2-continuous-checks.py` | 159 checks passed |
| `training-selection-checks.py` | 131 checks passed |
| `shared-interval-checks.py` | 1,334 checks passed |
| Endpoint-selection and recorded-clock Node suites | Passed |
| Changed JavaScript syntax; `git diff --check` | Passed |

The concept suite checks all 20 examples in each modified tab at every coefficient (200 combinations), exact displayed responses, deduplication, numerical costs/results, completed MathJax rendering, all ten run selections, endpoint highlighting and native keyboard navigation. Layout checks span widths 1920, 1440, 1280, 1024, 768, 390 and 320 CSS pixels. Final screenshots were visually inspected.

The walkthrough matrix uses G = 4, 8, 16, 24 and 32, each after 25 real training rounds. Screen/zoom-equivalent profiles are 1920×1080/100%, 1440×900/100%, 1366×768/125%, 1280×720/150%, 768×1024/100% and 390×844/100%. Zoom equivalence is emulated with CSS viewport dimensions and device-pixel scaling through Chrome DevTools; it is not an assertion that browser-chrome zoom controls were exercised. The mean marker is checked against actual SVG text bounding boxes. Exploration also checks all 558 binary reward compositions for G = 2–32, including means 0 and 1 and zero-variance groups.

After the watched update, both policy views contain exactly 26×G individual sample markers, each representing one real sample. Backward/forward review preserves the complete training snapshot. Intentional scrolling within sample history remains available. Large stages stay in normal page flow on small/short screens; all four policy categories are framed together in the tested normal desktop views.

Playback regressions cover all four tabs, comparison toggles, actual measured graph points, parameter selection, pauses/resumes, discrete stepping, resets and both Reward Hacking verifiers. The continuous-playback assertions were run from a temporary copy that omitted video recording; assertions were unchanged.

## Reproduced responsive issue and correction

Visual inspection of the first mobile screenshots found overly long length-reward equation chains requiring sideways scrolling within their equation containers, despite no horizontal page overflow. The general reward rule and token definition are now separate, and the worked substitution uses the already-defined final-reward symbol. All conceptual equation containers now fit without horizontal scrolling down to 320 CSS pixels, without reducing typography. No other layout/camera regression was reproduced, so no camera changes were made.

## Review screenshots

- KL: `/private/tmp/concept-B-1440-section.png`, `/private/tmp/concept-B-390-section.png`.
- Length: `/private/tmp/concept-C-1440-section.png`, `/private/tmp/concept-C-390-section.png`.

Screenshots and test logs are temporary review artifacts outside the repository. All 1,077 unrelated local files matched the existing preservation snapshot, including the unpublished root README and unfinished demonstrations. The Git index remains unchanged.
