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

- **Watch 1 round** opens a paused five-stage walkthrough: sampling, reward assignment, group comparison/advantages, one policy update, and the return to the updated policy. Previous step, Play/Pause, Next step, and Reset round stay available in the sticky toolbar. Manual navigation is disabled during automatic playback. Manual playback holds Step 4 for unlimited inspection after its progressive reveals. Automatic playback keeps the fully revealed update visible for five seconds, then continues through Step 5 and stops after the return loop. The return stage never samples or optimizes. Fresh page loads explicitly initialize G = 4 and β = 0.04, overriding browser-restored form values. Slider changes remain in memory for the current page, and Reset retains those chosen values. Backward review and replay use the same stored round without another training update. Watching again after completion starts a fresh group from the updated policy.
- **Train 25 rounds** hides the computation and performs exactly 25 real stochastic updates, animating the policy bars over successive computed distributions. It uses the same training instance as Watch, without replaying or optimizing completed groups.
- **Reset** cancels both animation mechanisms, clears history, and restores the initial policy and internal seed. Current group size and KL coefficient are retained.
- **Group size (G)** controls independent draws per group, from 2 to 32; the default is 4.
- **KL coefficient (β)** controls the penalty for moving away from the frozen starting policy, from 0 to 5; the default is 0.04.

Learning rate is fixed at **0.3**. There are no seed, learning-rate, speed, playback-mode, history, or advanced-setting controls. History records remain internal. The unused SVG history helper remains in the collection, but the page does not import it or display any charts.

One activity controller owns training at a time. Watch and Train buttons and parameter sliders are disabled during an active operation, including a paused watched round. Reset remains available and invalidates pending callbacks. The numerical engine retains its original internal stages, while the interface combines statistics and advantages into a five-stage explanation. What to Notice, Mathematical Details, the transition article, and Demo 2 are removed from the active walkthrough layout and restored on completion or exit.

## Watch animation

Watch allocates space for the response group, reward labels, mean/standard-deviation equations, advantage calculation, and update before playback begins. Response cards are reused across stages, and completed equations remain visible. Each sample card starts with a neutral 4-pixel outline; verification animates the entire outline to green or red using the presentation clock. Checkmarks/crosses remain. Small groups keep the prominent 22px/20px response text and large values. Medium/large groups use measured compact sizing with bold text at least 14px, while preserving every response number, answer, correctness label, reward, advantage, and contribution cue. For groups above 8, nonzero cues shorten to “↑ Encourage” or “↓ Discourage.” Cards use full Reward and Advantage labels, followed by an encourage/discourage cue based on the computed advantage. Zero advantages show “No relative learning signal.” The cue describes the reward-gradient contribution, not a guaranteed final probability change after KL and normalization. Empty reserved reward/advantage slots are hidden until their computation; miniature placeholder marks and in-card bars are absent. The captured round size and available width determine the sample columns, card size, fonts, padding, spacing, and reserved reward-pool height. Small groups (2–4) retain large cards; 5–8 target one row; 9–16 target two balanced rows; larger groups use the fewest readable balanced rows. At 1440px, tested layouts are 8 in one row, 14 as 7+7, 16 as 8+8, and 32 as four rows of eight. Narrower widths use more rows rather than unreadably small text. Layout calculations use the current round’s captured parameters, so changing settings cannot rearrange an active round. Resizing the browser intentionally adapts the layout. The stage explanation and optional playback controls keep a constant footprint.

MathJax renders into an offscreen container at the destination width and commits the completed rendering atomically into fixed calculation slots. It never exposes raw TeX during normal rendering. Stale requests are discarded, including after reset. The retained statistics fade in before the individual advantages; shared connector rails and short row buses carry sampling/reward/comparison signals around the cards and between rows, with no lines through card interiors. The statistics flow back to the responses before the update. A prominent Assign rewards explanation, connected to the sample cards, describes the same final-answer rule for direct and worked responses. Group comparison explains the shared average, and a dynamic paragraph derives the group’s actual above/below-average gaps and advantage magnitudes, including unequal groups and zero variation. The floating group-size micro-label is removed. Step 4 progressively reveals the policy-gradient loss, KL penalty and selected beta, combined loss, logit update, softmax, and before/after whale probability bars. Previous probabilities appear first, followed by the animated updated bars and actual signed changes. Its 18-second presentation clock is shared by manual and automatic playback, followed by an inspection pause. The main bar labels continue to compare with the initial policy. Bars stay fixed during sampling, verification, and comparison, then move during the update. The batch status briefly explains how each fresh group uses the latest policy and produces another update. Smoothstep easing, token motion, highlights, connector signals, and bar interpolation all use the same pausable presentation clock. Stage transitions paint the incoming stage at progress zero, avoiding a completed-frame flash. Resume after a completed Step continues to the next stage instead of hiding and replaying the revealed computation. Reduced motion shows the stage contents without spatial animation.

Play or Start smoothly focuses the walkthrough toolbar. Steps 1 and 2 retain the canvas positions. Later camera transitions use the existing zoom-out, pan, and zoom-in sequence inside a bounded viewport. Wheel, touch, keyboard, and scrollbar input yield camera following to the reader until an explicit playback or navigation action resumes guidance. The original Step 5 return loop remains available after inspecting Step 4. Parameters can be explored independently.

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

Demo 1 now separates five numbered visual stages: sampling, verification, group comparison/advantages, policy update, and returning to the updated policy. The sampling heading and independence explanation sit directly above the original cards. The verifier has a reserved box below them, so its reveal leaves sampled-card positions unchanged. Rewards flow onward to group statistics; advantages return around the verifier to the same cards. Demo 2 shows its actual fixed training conditions before playback and separate training/evaluation counts. Its explicit playback controls traverse saved models at a readable 2.5-second cadence, and each experiment ends with a measured conclusion in the existing observation area.

Solid green/red marks below each probability track show actual cumulative samples from `training.rounds`, independently of policy probabilities. Historical marks are muted and the current watched group is brighter, with exact totals and “+N this round.” Every mark represents one response, and larger histories can scroll horizontally. Step 4 reuses the same sample-history component. Playback and replay never increment sample counters. Full Reset clears the round records and totals.

Reset round rewinds the current presentation cursor while preserving `reached`, sampled outcomes, RNG, learned logits, and completed history. Replaying an already committed round shows that round’s before/after policy and is explicitly labeled read-only in the status; it cannot optimize or resample the group again. Full-policy Reset remains separate. Tests cover resetting at all stages, every supported group size 2–32, and 18 representative responsive layouts.

The walkthrough playback toolbar stays within its section and follows the active stage when necessary. Stage-follow scrolling respects reduced motion and never runs during batch training.

Reward Hacking now separates a 20-example verifier lesson from recorded training playback. See [the experiment documentation](reasoning/README.md#reward-hacking-refinement-and-reproduction) for provenance and the additional every-ten-update checkpoints.

Presentation refinement: Group comparison retains the preceding verifier’s bottom edge and incoming connector by using the measured sticky-toolbar height plus a context margin. Step 4 holds the policy update for inspection, and the separate fifth stage traces the feedback arrow and returns to the original question and policy visualization. Return scrolling is driven by the same pausable clock and path progress; it cannot sample or optimize. Reduced motion returns without spatial animation after the update. Demo 2’s response, metrics and graph are compacted into one desktop viewport; supporting notes remain below the plot.

The Demo 1 sticky toolbar now contains both playback controls and all five stage indicators; its measured full height is used for stage and feedback scrolling. Response-number labels use the periwinkle accent while generated arithmetic remains white. The policy introduction explicitly explains why this experiment uses one fixed question. Reward Hacking training now has an empty initial graph, verifier buttons, a larger graph and collapsed experimental details; the approved example lesson remains independent.

Watch One Round now fits the active computation using rendered panel and connector bounds, responsive dimensions, and the measured sticky toolbar. Camera movement shares the playback clock. Oversized content retains normal readable scrolling. Demo 2 uses a tab-specific Math Details popup in all four tabs. See [validation details](reasoning/viewport-modal-validation.md).

Watch opens paused. Play or Start focuses the toolbar, and the first two stages retain their existing canvas positions while revealing responses and rewards. Subsequent camera transitions preserve their 500 ms zoom-out, 600 ms pan, and 650 ms zoom-in. Demo 2 has five genuinely trained settings each for KL and length penalties, numerical sliders, and consistent aggregate metric colors. See [experiment results and validation](reasoning/expanded-configurations-validation.md).

Fixed learning rates are disclosed without sliders: Demo 1 uses η = 0.3; Demo 2 uses RL 3 × 10⁻⁴ across all configurations. Its Math Details also identify pretraining 10⁻³ and AdamW. See [camera and rate validation](tests/camera-rate-validation.md).

Step 1 → Step 2 keeps the camera stationary while allowing normal page scrolling. Other transitions retain their existing phases. Demo 2’s training KL graph now reveals all five coefficient trajectories together through the current optimizer update. See [validation](tests/synchronized-kl-camera-validation.md).

Current validation covers free scrolling and camera boundaries, progressive Step 4 reveals, snapshot-only review/replay, curated response formatting, all four shared evaluation intervals, and Mathematical Details at desktop and mobile widths. See [the mathematical audit](reasoning/math-audit.md) for implementation checks and completed-notebook verification, including the remaining file-identity limitation.
