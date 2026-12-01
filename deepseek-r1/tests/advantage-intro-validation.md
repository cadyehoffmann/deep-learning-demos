# Advantage label gutters and mechanism-first introductions

> Historical validation snapshot. Some controls and terminology were refined afterward. See [the final publication verification](release-validation.md) for the final implementation and checks. Screenshot paths below identify local review artifacts; these images are not published.

Validated locally on 2026-11-30. Nothing staged, committed, pushed or deployed.

## Implementation

- The learning-signal chart reserves a dedicated label gutter using measured response-label widths, with a canvas-font measurement fallback when the SVG is hidden. Both plot endpoints move inward by the same amount. The zero position is unchanged, the two halves share one linear scale, and every numerical advantage remains unchanged. Row spacing remains 25 SVG units. Labels have at least 18 pixels of clearance in the tested layouts.
- The KL introduction, general objective and penalty relationship now appear after “Compare KL coefficients” and before the checkboxes. The purpose explanation appears once. A short sampled-estimate clarification remains directly beside the numerical cards. There is no longer a large explanatory block between responses and their comparison cards.
- The length introduction now explains the per-token cost and length/correctness tradeoff before interaction. Its general equation labels the length penalty with an underbrace, then defines λ and T and explains comparison of fixed recorded responses. All appear before the checkboxes. The concluding sentence explains how length-adjusted rewards enter group-relative advantages without repeating the introduction.
- Formula helpers preserve narrow-screen wrapping using actual container widths. The existing two-column length layout, five-column KL layout, understated checkboxes, selection state and data remain unchanged. README descriptions reflect the new order.

## Validation results

| Suite | Result |
| --- | --- |
| Browser numerical/training engine suite | 22 passed |
| `advantage-intro-checks.py` | 122 passed |
| `concept-radio-checks.py` | 1,382 passed |
| `demo2-continuous-checks.py` | 159 passed |
| JavaScript syntax and `git diff --check` | Passed |
| Endpoint-selection and recorded-clock Node suites | Passed |

Advantage checks cover G = 2, 4, 8, 16, 24 and 32, with one correct response, one incorrect response, all-correct and all-incorrect reward vectors, at viewport widths 1440, 1024, 768 and 390. These are controlled test reward fixtures using the existing transient reward-edit API, not new experimental records. Tests assert actual label bounding-box clearance, equal positive/negative scale, proportional bar lengths, preserved signed numerical labels, right-label clearance and consistent row spacing. No optimizer updates are applied to the fixtures.

Introduction checks cover widths 1440, 1024, 768, 390 and 320. DOM-order assertions verify the mechanism and formulas precede coefficient selection and the question/responses follow it. Formula nodes are unique, the KL sampled-estimate clarification stays next to the comparison, and no intro formula requires horizontal scrolling. MathJax reports no errors.

The conceptual suite retains all 20 examples in both tabs across single, multiple and all-coefficient selections. It checks genuine response text and deduplication, source associations, full-precision KL multiplication with four-decimal display, actual length reward calculations, sign colors, aligned λ cards, responsive layout, native checkbox behavior, persistence, minimum selection and training radio configuration mapping. The continuous suite covers genuine graph measurements, comparisons, automatic playback, manual stepping, pause/resume, reset and verifier line styles across all four tabs.

Source checks confirm no changes to `reasoning/assets/`, `reasoning/training/`, `model.js`, `training.js`, `app.js`, `playback.js` or `walkthrough-camera.js`. The adaptive sample renderer and corrected dashed mean-line implementation were not modified during this pass. All 1,077 unrelated files match the existing preservation snapshot, and Git's index remains empty.

## Review screenshots

| View | Desktop | Mobile |
| --- | --- | --- |
| G = 32 advantage label spacing | `/private/tmp/advantage-gutter-1440.png` | `/private/tmp/advantage-gutter-390.png` |
| KL introduction and interactive section | `/private/tmp/intro-B-1440.png` | `/private/tmp/intro-B-390.png` |
| Length introduction and interactive section | `/private/tmp/intro-C-1440.png` | `/private/tmp/intro-C-390.png` |

The G = 32 images show the actual rendered chart component in isolation so every row is visible without the walkthrough camera's viewport mask. The production camera behavior is unchanged. All images are temporary review artifacts outside the repository.
