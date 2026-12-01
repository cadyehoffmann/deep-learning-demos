# Final publication verification — 2026-11-30

This record describes the approved version published as **Refine DeepSeek-R1 visualizations and coefficient comparisons**. Earlier validation snapshots document intermediate designs; this file and the current READMEs describe the final behavior.

## Approved implementation

- Demo 1 uses one shared adaptive cumulative-history renderer in the main and Step 4 policy views. Individual marks compress with available width; compact historical strips retain exact counts and separate bright current-round marks. Reset/replay preserve the existing sampling and update semantics.
- The mean marker is continuous unless measured text bounds require a minimal gap, with unchanged dash phase and an exact deviation-arrow endpoint. Advantage bars reserve label space, preserve a symmetric shared scale and retain actual numerical values.
- Conceptual β/λ checkboxes initially select all five coefficients. Select All supports full, partial and empty states. Baseline labels and explanatory notes are retained without forcing selection. Empty states retain genuine responses, questions and navigation.
- KL presents the mechanism before interaction, deduplicates identical recorded responses while retaining their source associations, and shows genuine checkpoint-wide KL estimates and their β-scaled **KL penalty** to four decimals. Multiplication uses original full-precision values; no unavailable per-response losses or total losses are invented. All card content is left-aligned at every width, with calculation labels and subtle result dividers.
- Length examples retain two response columns with matching compact λ cards, left-aligned stacked values, worked substitutions and sign-based final reward colors. Correctness borders remain separate from length-adjusted rewards.
- Recorded training uses single-selection radio controls for the five genuine configurations in each experiment. Graph comparisons, checkpoints, responses and playback remain synchronized. Learning to Reason and Reward Hacking behavior is preserved.
- Math Details retains the precise k3 estimator, derivation, reference policies, two-stage evaluation averaging and nats/token definitions. Both collection READMEs reflect the final controls and layouts.

## Final checks

| Browser suite | Result |
| --- | --- |
| `adaptive-samples-checks.py` | 295 adaptive sample checks |
| `baseline-controls-checks.py` | 107 optional-baseline/empty-selection checks |
| `comparison-card-format-checks.py` | 231 comparison card formatting checks |
| `mean-collision-checks.py` | 9 mean collision checks (2232 compositions) |
| `concept-radio-checks.py` | 1382 conceptual multiselect checks |
| `math-popup-format-checks.py` | 217 math-popup and response-format checks |
| `demo2-continuous-checks.py` | 159 continuous playback checks |
| `advantage-intro-checks.py` | 122 advantage/introduction checks |
| `training-selection-checks.py` | 131 training selection checks |
| `next-round-checks.py` | 28 next-round checks |
| `shared-interval-checks.py` | 1334 shared interval and layout checks |
| `step4-fit-checks.py` | 42 Step 4 fit checks |

The browser engine suite also passed all **22 numerical tests**. Four standalone Node suites passed: endpoint selection, continuous recorded clock, evaluation sampling and automatic inspection holds. Changed JavaScript and all Python test files passed syntax checks. `git diff --check` passed.

The shared-interval suite initially exposed an internal attribute collision between the coefficient-control cache marker and tab navigation's `data-experiment`. The private marker now uses `data-coefficient-experiment`. The full 1,334-check shared-interval rerun passed, along with the expanded 107-check selection suite asserting that only the four navigation buttons carry the tab attribute. No training data or mathematical implementation changed to resolve this.

Coverage includes all 20 curated sets, every individual coefficient, multi-selection and empty states; all 32 selection states and checkbox/Select All transitions; baseline optionality; genuine calculations and source rows; layout resizing; negative/zero rewards; all G = 2–32 with large histories; replay/reset; 2,232 mean-line composition/viewport cases; imbalanced advantage groups; all four tabs, both verifiers, evaluation intervals, graph playback and mathematical rendering. Walkthrough framing and consecutive-round tests also passed. Video-free temporary runners were used where necessary, without changing assertions. Screenshots, recordings, test logs and caches are not part of this publication.

## Assets, scope and preservation

No model weights, checkpoint/evaluation data, training scripts, categorical model mathematics, optimization state machine, camera implementation or homepage are changed. All existing collection assets remain available. Every collection file is below GitHub's 100 MiB limit; the largest is `reasoning/assets/base.pt` at 419,555 bytes.

The committed root README already has the correct DeepSeek paper description and live link. Its unrelated local additions are excluded entirely. A preservation snapshot protects **1,077 unrelated local files**, including the unfinished homepage and demonstrations. No repository/branch/worktree is created, and no history is rewritten.

GitHub Pages deployment and public UI/source-byte verification are performed after the push and reported with the final commit hash in the publication response.

## Complete committed-file manifest

All paths below are relative to `deepseek-r1/`:

- `README.md`
- `group-comparison.js`
- `policy-visualization.js`
- `reasoning/README.md`
- `reasoning/math-details.js`
- `reasoning/strategy-labs.css`
- `reasoning/strategy-labs.js`
- `style.css`
- `tests/adaptive-multiselect-validation.md`
- `tests/adaptive-samples-checks.py`
- `tests/advantage-intro-checks.py`
- `tests/advantage-intro-validation.md`
- `tests/baseline-controls-checks.py`
- `tests/comparison-card-format-checks.py`
- `tests/comparison-card-format-validation.md`
- `tests/concept-radio-checks.py`
- `tests/concept-radio-validation.md`
- `tests/cumulative-checks.py`
- `tests/demo2-continuous-checks.py`
- `tests/kl-card-alignment-checks.py`
- `tests/mean-collision-checks.py`
- `tests/mean-responsive-checks.py`
- `tests/presentation-refinements-validation.md`
- `tests/release-validation.md`
- `tests/shared-interval-checks.py`
- `tests/training-selection-checks.py`
