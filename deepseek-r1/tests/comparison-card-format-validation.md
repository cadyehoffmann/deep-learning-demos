# Conceptual comparison card hierarchy

> Historical validation snapshot. Some controls and terminology were refined afterward. See [the final publication verification](release-validation.md) for the final implementation and checks. Screenshot paths below identify local review artifacts; these images are not published.

Validated locally on 2026-11-30. No staging, committing, pushing or deployment.

- Added one shared presentation helper that groups “Compute KL penalty” or “Compute final reward” with its existing rendered LaTeX substitution. Mathematical inputs and expressions are unchanged.
- Both card types now use consistent muted labels, tightly stacked values and a subtle top border separating the final result.
- KL keeps its width-based container-query alignment. The computation label follows the formula: centered in narrow cards and left-aligned in wide cards.
- Length labels, values and formulas are left-aligned. Matching λ rows remain aligned across direct/scratchpad columns. Positive, negative and zero colors are preserved. Compact padding and spacing limit the new height to 197 pixels in the tested layouts; KL cards measure 222 pixels. Final values retain their 26-pixel prominence.

## Validation

- `comparison-card-format-checks.py`: **231 checks passed** for all five selection counts in both tabs at widths 1440, 1024, 768, 600, 390 and 320, including resizing back to desktop while selected.
- `concept-radio-checks.py`: **1,382 conceptual regression checks passed**, covering all 20 examples in both tabs, genuine responses, source associations, original numerical calculations, full-precision KL values, reward colors, coefficient controls and responsive layouts.
- JavaScript syntax and `git diff --check`: passed.

Formatting checks assert the exact requested child order, close label/value grouping, label/formula alignment, rendered mathematics, compact heights, equal card dimensions, aligned λ rows, no horizontal overflow, consistent label colors, subtle dividers and prominent result values. Screenshots were visually inspected on desktop and mobile.

Training/control implementations, experimental assets, response strings and comparison grids are unchanged. The older alignment test was updated to recognize the newly requested left-aligned length formatting. Unrelated local files remain unchanged and Git's index remains empty.

| Section | Desktop | Mobile |
| --- | --- | --- |
| KL Regularization | `/private/tmp/grouped-cards-B-1440.png` | `/private/tmp/grouped-cards-B-390.png` |
| Penalizing Length | `/private/tmp/grouped-cards-C-1440.png` | `/private/tmp/grouped-cards-C-390.png` |

Screenshots and logs are temporary review artifacts outside the repository.
