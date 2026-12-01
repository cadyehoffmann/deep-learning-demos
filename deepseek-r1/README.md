# DeepSeek-R1 interactive collection

An educational companion to [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](https://arxiv.org/abs/2501.12948), with two complementary demonstrations:

- **Learning from Relative Rewards:** how a categorical policy learns from group-relative rewards.
- **How Rewards Shape Reasoning:** how rewards and regularization shape a small transformer’s generated responses.

[Open the live collection](https://cadyehoffmann.github.io/deep-learning-demos/deepseek-r1/). The live site reflects the latest deployment; local refinements appear there only after publication.

The collection uses plain HTML, CSS and JavaScript. Demo 1 performs actual numerical training in the browser. Demo 2 plays genuine recorded training checkpoints and evaluations from a homework-based TinyGPT implementation. It does not train a language model or generate fresh completions during playback. Neither demonstration reproduces the paper’s models, benchmarks, or full clipped GRPO objective.

## Demo 1 — Learning from Relative Rewards

### Categories, samples and group size

The categorical policy has exactly **four fixed response categories** and **four trainable logits, one per category**:

| Response category | Fixed response text | Reward |
| --- | --- | ---: |
| Direct — correct | `17` | 1 |
| Direct — incorrect | `16` | 0 |
| Scratchpad — correct | `3 + 8 = 11; 11 + 6 = 17` | 1 |
| Scratchpad — incorrect | `3 + 8 = 11; 11 + 6 = 18` | 0 |

All answer the question `3 + 8 + 6 = ?`. A **sampled response** is one independent draw, with replacement, from this four-category policy. A category can occur several times in the same round. **Group size G is the number of sampled responses per round**, not the number of categories or trainable logits.

All four logits begin at zero, so softmax assigns each category 25%, independently of G. The reference remains that initial uniform distribution. Whale bars show current probabilities, dashed initial markers, and percentage-point changes **from the initial policy**. Sample marks/counts show actual cumulative draws, independently of policy probabilities. Current watched-round samples are highlighted. Histories adapt to available width: individual markers retain one sample each, markers compress gradually, and large histories use a labeled solid green/red strip with the exact count. Newly sampled responses remain separate bright individual markers beside compact historical strips. Both policy displays share this renderer, recalculate on resize, and never use horizontal history scrolling. Counts come from round snapshots, not strip widths or policy probabilities. The total counts completed-round samples; a pending watched group is labeled separately until its update completes, after which its highlighted samples are included in the total. The primary metrics are completed training rounds, total probability of a correct response, and exact categorical KL divergence from the reference.

### Controls and defaults

| Control or parameter | Behavior |
| --- | --- |
| Watch 1 round | Opens a paused walkthrough; choose automatic or manual playback. |
| Train 25 rounds | Performs 25 genuine stochastic updates using the same learned policy and sample history. |
| Group size G | Default **4**, range **2–32**. |
| KL coefficient β | Default **0.04**, range **0–5**, step **0.01**. |
| Learning rate η | Fixed **0.3**; not editable. |
| Reset | Clears policy learning, rounds and sample counts, restores the initial RNG state, and retains the selected G and β. |

Fresh page loads explicitly initialize G and β; preferences are not saved to local storage. Sliders capture parameters for the next round and are disabled during an active walkthrough or batch operation.

### Five-stage walkthrough

1. **Sample responses** from the current category probabilities.
2. **Assign rewards** by checking the final answer against 17.
3. **Group comparison:** calculate mean reward, population standard deviation and every sampled response’s advantage. Reward-distribution and learning-signal plots use the actual group. Explore group composition is an independent illustration that never changes training.
4. **Update the policy:** progressively reveal the policy-gradient loss, KL penalty, combined loss, logit update and softmax, then compare all four categories’ previous and updated probabilities. The comparison uses the actual round snapshots and shared cumulative sample history.
5. **Return to the question:** trace the feedback connector without sampling or optimizing again.

Previous step, Play/Pause, Next step and Reset round remain in a toolbar bounded by the walkthrough section. Manual navigation is disabled during automatic playback. Automatic playback holds the fully revealed Step 4 for **2.5 seconds**, then completes Step 5. Manual playback waits indefinitely for Next step. Replay and backward review reuse saved samples and updates without incrementing training or sample counts.

After completion, **Next Round →** prepares a fresh, unsampled round from the learned policy and restores the automatic/manual choice. It does not inherit playback mode or perform the next update early. Reset round rewinds the current presentation; it does not reset the learned policy.

The walkthrough camera yields to manual scrolling and respects reduced motion. What to Notice, the transition article and Demo 2 are removed from layout during the active walkthrough and restored afterward. The final return frames the walkthrough toolbar and question, with the main policy panel above the viewport.

### Mathematical foundations

Let z contain four logits, p their softmax probabilities, and p_ref the frozen uniform reference. In a group of G sampled responses, response i belongs to category c_i and receives reward r_i. The mean reward is μ; the population standard deviation is σ.

```text
p[k] = exp(z[k]) / sum_j exp(z[j])             (four categories)
mu = (1/G) sum_i r[i]
sigma = sqrt((1/G) sum_i (r[i] - mu)^2)
A[i] = (r[i] - mu)/sigma                     if sigma >= 1e-12
A[i] = 0                                    otherwise
L_PG = -(1/G) sum_i A[i] log p[c[i]]
KL = sum_k p[k] log(p[k]/p_ref[k])
L = L_PG + beta * KL
z'[k] = z[k] - 0.3 * dL/dz[k]
```

Sampled categories and advantages are fixed while differentiating. Repeated samples contribute separately. For the exact derivatives implemented in [model.js](model.js):

```text
dL_PG/dz[k] = p[k] * mean(A) - (1/G) sum_{i:c[i]=k} A[i]
dKL/dz[k] = p[k] * (log(p[k]/p_ref[k]) - KL)
```

Softmax of the updated logits determines the next round’s sampling distribution. A positive advantage is an encouraging contribution, not a guarantee of a net probability increase after the complete group and KL terms are combined. Identical rewards give zero reward advantages, while KL may still act.

## Demo 2 — How Rewards Shape Reasoning

A **102,912-parameter**, two-layer causal transformer generates character tokens. All recorded runs start from the same pretrained model; the reference is frozen. Reinforcement learning uses AdamW at **3 × 10⁻⁴**, 200 optimizer updates, and 32 question groups × 8 responses per update. Evaluation uses **1,000 question draws**, one completion per draw, at every five updates from 0 through 200.

| Tab | Experiment | Available training configurations |
| --- | --- | --- |
| A | Learning to Reason | Strict correctness reward, β = 0, λ = 0; inspect Direct, Scratchpad or Both. |
| B | KL Regularization | β = **0, 0.25, 0.50, 0.75, 1.00**, with strict correctness reward. |
| C | Penalizing Length | λ = **0, 0.05, 0.10, 0.15, 0.20**, with strict correctness minus token cost. |
| D | Reward Hacking | Loose substring verifier or strict final-answer verifier; β = λ = 0. |

Initial training selections use β = 0, λ = 0, and the loose verifier. The separate conceptual length checkboxes initially compare all five coefficients on fixed examples; they do not select or retrain a model.

Watch Training renders the initial response and smoothly focuses the controls before automatic playback starts. A complete run takes approximately 50 seconds. One shared **5/10/25/50-update** selector defaults to **10** and filters genuine checkpoints, not optimizer updates. Pause freezes the shared visual clock, Step advances discretely, and Reset restores the initial display. Before Training/After Training highlighting follows the displayed checkpoint.

Unfiltered response selection is uniform over the checkpoint’s genuine evaluation rows. New sessions use fresh random choices; revisits within a session retain them. **Show false positives defaults on for loose verification**, is hidden for strict verification, and restricts displayed examples to loose reward 1 / strict reward 0. Reset restores that default. The filter never changes measurements, graphs or training progression.

Aggregate graphs use all 1,000 recorded evaluation responses. Animation interpolates only visual presentation between measured endpoints; numeric metrics and tooltips remain measured values. In tabs B/C, synchronized Compare All controls show the selected run or all five configurations. The selected coefficient accuracy curve and pink true-accuracy curve measure the same correctness rate and intentionally overlap. Length-adjusted reward is a separate quantity.

### Discrete coefficient controls and conceptual comparisons

Conceptual comparisons use independent checkboxes, with all five coefficients selected initially. KL options are 0, 0.25, 0.50, 0.75 and 1.00. Length options are 0, 0.05, 0.10, 0.15 and 0.20. Select All reflects full, partial or empty selection. Deselecting it clears every coefficient. An empty selection preserves the question, responses and navigation and displays “Select one or more coefficients to compare.” Selecting an individual coefficient selects only that option, and the last option can be deselected. The baseline remains optional and is never automatically selected. Selections persist between examples and are independent for the two tabs. KL cards appear in ascending coefficient order, with five columns where desktop space permits and responsive wrapping at narrower widths. Length examples use equal-width direct and scratchpad columns: each original response header appears above its compact, vertically stacked coefficient calculations. Matching λ cards align across columns. On narrow screens, each response is followed by its own calculations. Positive/negative/zero length-adjusted rewards use green/red/neutral text, independently of final-answer correctness and response borders. The conceptual checkboxes are understated native controls without individual button backgrounds. Recorded training retains single-selection native radio buttons, initially at coefficient 0; its graph Compare All controls remain separate. Demo 1 retains its live-optimization sliders.

KL examples display each distinct recorded completion once, preserving all source associations. The KL mechanism and general objective are introduced once before the conceptual coefficient controls. A brief sampled-estimate clarification stays beside the numerical comparison cards. Each selected coefficient’s card shows its recorded **checkpoint-wide mean KL divergence** and KL penalty to four decimal places; multiplication uses the original unrounded values internally. These are sampled evaluation estimates, not per-response KL or a numerical training-batch loss. The precise k3 estimator, its derivation, per-completion token averaging, subsequent evaluation-completion averaging, and nats/token units remain in Math Details. Numerical policy-gradient contributions and total losses were not preserved for these examples and are not displayed. Selecting β compares separate trained policies, rather than holding a per-response KL value fixed.

All comparison-card content is left-aligned at every width. “Compute KL penalty” and “Compute final reward” labels sit directly above their rendered substitutions. Muted labels, closely stacked values and subtle result dividers distinguish inputs, calculations and final results without changing the comparison grids.

The length-penalty introduction explains the per-token cost and correctness tradeoff before the controls, with a labeled reward equation, coefficient/token definitions and a fixed-response comparison explanation. Length examples display the genuine direct and scratchpad responses once each, with correctness reward and original generated token count. Compact cards beneath each response associate every selected λ with its token cost, worked reward substitution and signed final reward, including negative rewards. Fixed correctness and token-count labels appear only in the original response headers. This penalty modifies rewards before advantage computation. No generated response or recorded measurement is changed by conceptual re-scoring.

See [Demo 2 documentation](reasoning/README.md) for architecture, training procedures, equations, final results, provenance, filtering semantics and reproducibility records.

## Experimental limitations and interpretation

- Demo 1 learns among four fixed response categories; it does not generate text.
- Demo 2 uses synthetic three-digit addition and a single training seed. Evaluations draw from the same task, not disjoint unseen questions.
- Both response formats are taught during pretraining. Increased scratchpad usage does not establish that reasoning emerged from scratch or that scratchpads causally improve accuracy.
- Strict verification checks only final answers; it does not certify intermediate reasoning. Curated examples and filtered false positives are illustrations, not frequency estimates.
- Demo 1 uses population spread and exact categorical KL with plain gradient descent. Demo 2 uses sample spread plus 10⁻⁴, token-normalized log-probabilities, a sampled KL estimator and AdamW. Matching β values need not have equivalent effects.
- These simplified GRPO-style objectives omit the paper’s clipped probability-ratio objective and are not benchmark reproductions.

## Local setup and validation

From the **repository root**:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Open <http://127.0.0.1:8000/deepseek-r1/>. No frontend build, backend service, model installation or API is required. JavaScript modules need an HTTP server. MathJax is loaded from jsDelivr; numerical calculations do not depend on it.

The browser-native [numerical test page](tests/index.html) runs 22 categorical mathematics/state tests, including finite-difference gradient checks. For optional browser regression tests, use Python with Playwright and installed Google Chrome:

```bash
cd deepseek-r1
python3 -m venv .venv
. .venv/bin/activate
python -m pip install playwright
python tests/overview-navigation-checks.py
python tests/toolbar-return-checks.py
python tests/step4-fit-checks.py
python tests/next-round-checks.py
python tests/math-popup-format-checks.py
python tests/evaluation-selection-checks.py
python tests/false-positive-default-checks.py
python tests/concept-radio-checks.py
python tests/adaptive-samples-checks.py
python tests/advantage-intro-checks.py
python tests/mean-collision-checks.py
python tests/mean-responsive-checks.py
python tests/demo2-continuous-checks.py
```

The scripts start their own local servers. Optional presentation/sampling unit tests can be run with a modern Node.js installation:

```bash
node tests/playback-hold-checks.mjs
node tests/recorded-clock-checks.mjs
node tests/evaluation-samples-checks.mjs
```

PyTorch is needed only for the separate recording and model-validation utilities, not to view the demos. See [Demo 2’s validation instructions](reasoning/README.md#validation-and-reproducibility). Historical validation reports remain available there; their dated screenshots and test counts describe the versions they tested.

## Source map and disclosure

- [model.js](model.js), [training.js](training.js): categorical mathematics, authoritative state and round snapshots.
- [app.js](app.js), [playback.js](playback.js), [walkthrough-camera.js](walkthrough-camera.js): interaction, presentation clock and bounded camera.
- [group-comparison.js](group-comparison.js), [policy-update.js](policy-update.js), [policy-visualization.js](policy-visualization.js): sampled-group calculations and category probability displays.
- [reasoning/](reasoning/): recorded transformer experiments and validated inference utilities.
- [Mathematical audit](reasoning/math-audit.md): implementation checks, notation, notebook verification and provenance limitations.

ChatGPT and Codex assisted with interface development, explanations, implementation and validation tooling. Development included iterative human review, mathematical checks against the preserved homework implementation and completed notebook, and numerical/browser testing. Recorded model weights, measurements and completions come from actual experiments; AI assistance does not make these toy experiments a reproduction of DeepSeek-R1’s results.
