# DeepSeek-R1 interactive collection

A standalone HTML/CSS/JavaScript companion to [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](https://arxiv.org/abs/2501.12948). **Learning from Relative Rewards** and **How Rewards Shape Reasoning** are implemented. Demo 2 uses genuine recorded TinyGPT training and live, local autoregressive inference; see [its implementation notes and results](reasoning/README.md).

## Preview

Run from the authoritative directory:

```bash
cd "/Users/cadyhoffmann/Desktop/DEEP LEARNING/DEMOS/deep-learning-demos/deepseek-r1"
python3 -m http.server 8000 --bind 127.0.0.1
```

Open <http://127.0.0.1:8000/>. JavaScript modules require a server. No build, backend, framework, or package manager is needed. MathJax loads from jsDelivr; numerical training also works without it, with equations shown as TeX.

## Main interaction

The compact panel shows one question and four possible complete responses, with large probability bars. All bars share one color. The collection uses a shared dark navy theme with reusable CSS tokens for page/panel surfaces, text, borders, accents, positive/negative states, and connectors; future demonstrations inherit the same palette. A compact visual legend identifies the solid current-probability bar and dashed initial 25% marker; each row explicitly shows the current probability, its initial probability, and a signed change written in full as percentage points. Green/red changes compare with the initial distribution, rather than with the preceding round.

The three metrics are actual completed updates, total probability of producing a correct response, and exact categorical KL divergence from the initial policy. Numerical readouts report computed policy states. Only the visual bar widths interpolate between these states during animation; no observations or training data are fabricated.

- **Watch 1 round** reveals the existing connected computation and automatically advances through exactly one fresh group: sampling, verification, group statistics, advantages, update, and feedback. Pause/Resume and Step appear only while this round is in progress. Selecting a response pauses the explanation and shows its advantage calculation. Completion leaves the explanation available for inspection; watching again starts a fresh round from the updated policy.
- **Train 25 rounds** hides the computation and performs exactly 25 real stochastic updates, animating the policy bars over successive computed distributions. It uses the same training instance as Watch, without replaying or optimizing completed groups.
- **Reset** cancels both animation mechanisms, clears history, and restores the initial policy and internal seed. Current group size and KL coefficient are retained.
- **Group size (G)** controls independent draws per group, from 2 to 32; the default is 4.
- **KL coefficient (β)** controls the penalty for moving away from the frozen starting policy, from 0 to 5; the default is 0.04.

Learning rate is fixed at **0.3**. There are no seed, learning-rate, speed, playback-mode, history, or advanced-setting controls. History records remain internal. The unused SVG history helper remains in the collection, but the page does not import it or display any charts.

One activity controller owns training at a time. Watch and Train buttons and parameter sliders are disabled during an active operation, including a paused watched round. Reset remains available and invalidates pending callbacks. The presentation clock cannot advance a watched round beyond its feedback stage. The Mathematical Details dialog pauses a watched animation without modifying its state; it stays paused on dismissal. Its button is disabled during the short accelerated batch.

## Watch animation

Watch allocates space for the response group, reward labels, mean/standard-deviation equations, advantage calculation, and update before playback begins. Response cards are reused across stages, and completed equations remain visible. Each sample card starts with a neutral 4-pixel outline; verification animates the entire outline to green or red using the presentation clock. Checkmarks/crosses remain. Small groups keep the prominent 22px/20px response text and large values. Medium/large groups use measured compact sizing with bold text at least 14px, while preserving every response number, answer, correctness label, reward, advantage, and contribution cue. For groups above 8, nonzero cues shorten to “↑ Encourage” or “↓ Discourage.” Cards use full Reward and Advantage labels, followed by an encourage/discourage cue based on the computed advantage. Zero advantages show “No relative learning signal.” The cue describes the reward-gradient contribution, not a guaranteed final probability change after KL and normalization. Empty reserved reward/advantage slots are hidden until their computation; miniature placeholder marks and in-card bars are absent. The captured round size and available width determine the sample columns, card size, fonts, padding, spacing, and reserved reward-pool height. Small groups (2–4) retain large cards; 5–8 target one row; 9–16 target two balanced rows; larger groups use the fewest readable balanced rows. At 1440px, tested layouts are 8 in one row, 14 as 7+7, 16 as 8+8, and 32 as four rows of eight. Narrower widths use more rows rather than unreadably small text. Layout calculations use the current round’s captured parameters, so changing settings cannot rearrange an active round. Resizing the browser intentionally adapts the layout. The stage explanation and optional playback controls keep a constant footprint.

MathJax renders into an offscreen container at the destination width and commits the completed rendering atomically into fixed calculation slots. It never exposes raw TeX during normal rendering. Stale requests are discarded, including after reset. The retained statistics fade in before the individual advantages; shared connector rails and short row buses carry sampling/reward/comparison signals around the cards and between rows, with no lines through card interiors. The statistics flow back to the responses before the update. A prominent Assign rewards explanation, connected to the sample cards, describes the same final-answer rule for direct and worked responses. Group comparison explains the shared average, and a dynamic paragraph derives the group’s actual above/below-average gaps and advantage magnitudes, including unequal groups and zero variation. The floating group-size micro-label is removed. The existing update node now gives a concise encourage/discourage explanation, the selected response’s actual probability change for this round, and an emphasized reminder that the next group uses these updated probabilities. The text-based operation chain and detailed logit values are removed from this view; logit-update and softmax equations remain in Mathematical Details. The main bar labels continue to compare with the initial policy. Bars stay fixed during sampling, verification, and comparison, then move during the update. The batch status briefly explains how each fresh group uses the latest policy and produces another update. Smoothstep easing, token motion, highlights, connector signals, and bar interpolation all use the same pausable presentation clock. Stage transitions paint the incoming stage at progress zero, avoiding a completed-frame flash. Resume after a completed Step continues to the next stage instead of hiding and replaying the revealed computation. The default sequence takes about 13.4 seconds, with more time for group comparison and advantages. Reduced motion shows the stage contents without spatial animation.

The initial Watch reveal remains the only automatic scroll. There is no scrolling at subsequent stages. The simplified layout and controls remain in place; the targeted label, card, and causal-explanation refinements preserve batch training and the numerical engine.

## Suggested experiment

Use **G = 8**, reset and train 25 rounds with **β = 0**, then reset and repeat with **β = 2**. The fixed learning rate is 0.3. Compare the bars with their dashed markers and compare KL. In numerical validation with seeds 42, 1, 7, 19, and 99, the stronger penalty produced lower final KL in every pair. This bounded comparison is a regression test, not a promise of a particular random trajectory.

## Mathematics

The question is `3 + 8 + 6 = ?`. Candidates are `17`, `16`, `3 + 8 = 11; 11 + 6 = 17`, and `3 + 8 = 11; 11 + 6 = 18`. Final answer 17 earns reward 1; otherwise the reward is 0. Direct answers and answers with working earn the same reward when correct. This model samples whole responses, rather than generating language-model tokens.

Four zero-initialized logits produce a uniform categorical softmax policy and a frozen uniform reference. Seeded draws are independent with replacement. Group mean and population standard deviation give `A_i = (r_i - mean)/std`; if standard deviation is below 1e-12, all advantages are explicitly zero.

For fixed sampled outcomes and advantages, each round takes one analytically differentiated gradient step:

```text
L = -(1/G) sum_i A_i log p[outcome_i] + beta * KL
KL = sum_j p[j] log(p[j]/ref[j])
dL_PG/dz[j] = p[j] * mean(A) - (1/G) sum_{i:outcome_i=j} A_i
dKL/dz[j] = p[j] * (log(p[j]/ref[j]) - KL)
z'[j] = z[j] - 0.3 * (dL_PG/dz[j] + beta*dKL/dz[j])
```

Duplicates contribute separately. Identical rewards remove the reward gradient, while KL may still act. Sampled group rewards need not rise monotonically, and correct responses need not all change in the same direction on every update.

The optional Mathematical Details dialog explains the simplified objective, KL, and differences from the paper's full GRPO: a clipped probability-ratio objective, sampled KL, token-level optimization, and potentially repeated optimization on a group. This demonstration has no tokens, clipping, format rewards, critic, or benchmark reproduction. Displayed equations use actual group values and mark rounded substitutions as approximate.

## Architecture and validation

- `model.js`: stable softmax, seeded sampling, verifier, statistics, loss, gradients, and metrics.
- `training.js`: authoritative training state, saved rounds, replay, parameter capture, and genuine fast-forward.
- `playback.js`: cancellable computational-stage presentation clock.
- `app.js`: mutually exclusive watch/batch activities, policy rendering, optional diagram, reset, and dialog events.
- `math.js`: serialized MathJax rendering with stale-request protection.
- `index.html`, `style.css`: compact panel, responsive layout, optional computation, and mathematical reference.

Open <http://127.0.0.1:8000/tests/> for 22 browser-native numerical/state tests, including finite-difference gradient checks and the tested KL comparison. Internal controlled groups, reward edits, historical inspection, and replay remain covered without exposing controls in the page.

The optional browser suite uses Python Playwright and installed Chrome:

```bash
/private/tmp/deepseek-browser-env/bin/python tests/browser-checks.py
```

It starts and stops its own temporary server under a GitHub Pages-style path. It checks actual engine equivalence, exactly 25 updates, shared state across modes, rapid clicks, pause/step boundaries, reset cancellation, modal safety, numerical readouts, responsiveness, reduced motion, and JavaScript/MathJax errors. Review screenshots are written to `/private/tmp/` only.

Validation on 2026-11-28: **22/22 numerical tests and 61/61 browser checks passed**, with no JavaScript or MathJax errors. A focused final check also verified the 900-pixel desktop fit, Watch scrolling into view, the final mobile layout, and a 25-round batch followed by exactly one watched round. Desktop and mobile screenshots were reviewed.

Changes are confined to `deepseek-r1/`. No staging, commit, push, merge, deployment, or Demo 2 implementation is included. Human visual/teaching review remains pending.

Animation refinement validation: three complete normal-speed rounds at 1440, 1024, and 390 pixels showed **0 px movement** of all four measured anchors (question, response grid, comparison, update), **0 px container-height change**, and **0 px unexpected scroll** after the initial reveal. Stage screenshots were reviewed. Run `/private/tmp/deepseek-browser-env/bin/python tests/animation-checks.py` for additional frame-by-frame layout, pause, retained-equation, and single-update regressions at desktop and large-group mobile sizes.

Adaptive-layout validation: `tests/sample-layout-checks.py` covers group sizes **2, 4, 8, 14, 16, and 32** at **1440, 1024, and 390px** (18 cases). It verifies balanced rows, the desktop targets, legible unclipped content, connector clearance, unchanged geometry within each round, one genuine update, and the dark theme. Screenshots are temporary review artifacts in `/private/tmp/`.

The transition “What happens when we train a real language model?” connects Demo 1’s four trainable logits to Demo 2’s 102,912-parameter token generator. Its link scrolls smoothly and focuses the second lesson, with immediate navigation for reduced motion. The flow diagram now uses centered reward/advantage connections for single rows, side rails only for multiple rows, larger vertical corridors and more visible strokes. Local whale markers still share the probability bars’ animation.

Demo 1 now separates four numbered visual stages: sampling, verification, group comparison/advantages, and policy update. The sampling heading and independence explanation sit directly above the original cards. The verifier has a reserved box below them, so its reveal leaves sampled-card positions unchanged. Rewards flow onward to group statistics; advantages return around the verifier to the same cards. Demo 2 shows its actual fixed training conditions before playback and separate training/evaluation counts. Its explicit playback controls traverse saved models at a readable 2.5-second cadence, and each experiment ends with a measured conclusion in the existing observation area.
