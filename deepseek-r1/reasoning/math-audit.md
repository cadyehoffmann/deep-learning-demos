# Mathematical Details review

This review covers Demo 1 and all four Demo 2 Mathematical Details popups. It changes explanations and presentation only. Training code, model weights, recorded evaluations, original completions, correctness annotations, verifier definitions, and playback calculations remain unchanged.

## Implementation checks and corrections

| Topic | Verified behavior and explanatory correction |
| --- | --- |
| Demo 1 policy | Four zero-initialized logits give four initial probabilities of 25%. The reference remains this frozen initial distribution. The number of logits does not depend on group size. |
| Demo 1 advantages | [model.js](../model.js) uses population standard deviation with denominator G. Advantages are zero when the standard deviation is below 10⁻¹². Otherwise they divide by the standard deviation without adding epsilon. The popup now states the exact threshold rather than implying an epsilon-adjusted formula. |
| Demo 1 objective | The loss is the negative mean advantage-weighted log-probability of sampled responses plus beta times exact categorical KL from the current policy to the initial reference. Computed advantages and sampled choices stay fixed during differentiation. |
| Demo 1 update | [app.js](../app.js) supplies learning rate 0.3 to the actual update. The generic model default is overridden. Four logits receive a plain gradient-descent update followed by softmax. Individual advantages do not guarantee net probability changes. |
| Demo 2 advantages | [homework.py](training/homework.py), `group_advantages`, uses sample standard deviation with denominator G−1 and adds 10⁻⁴ to that standard deviation. This differs from Demo 1. Identical rewards produce zero advantages. |
| Token normalization | `grpo_loss` first averages completion log-probabilities and KL terms over non-padding generated tokens within each response. It then averages responses equally. Equal group sizes also give equal group weighting. It does not pool all tokens into one length-weighted mean. |
| Sampled KL | The log-ratio is reference log-probability minus current log-probability. The estimator is exp(d)−d−1. Its expectation over next tokens from the current policy at a fixed context is the conditional current-to-reference KL. Recorded evaluation averages token estimates within each response, then responses equally. This is a sampled nats/token quantity, not exact whole-sequence KL. |
| Zero-beta evaluation | Training skips its KL computation at beta zero. [record.py](training/record.py), `measure`, still measures evaluation KL, using the mathematically equivalent `expm1(d)−d` expression. A zero training diagnostic does not mean the evaluated policy has zero divergence. |
| Reward parsing | The strict verifier examines the digit-only final field after the last equals sign, before the first period. A direct response uses its whole response body. A terminating period is not required. Loose verification searches for the correct answer's digit sequence anywhere before the first period. Neither verifier checks intermediate arithmetic. |
| Length penalty | Training reward is correctness reward minus lambda times non-padding generated character count. The count excludes the question and includes a generated terminating period. Advantages use this shaped reward. The conceptual slider re-scores fixed responses while the training selector chooses a recorded trained configuration. |
| Reward–accuracy gap | The gap compares mean binary verifier reward and true final-answer accuracy on the same evaluation responses. Both are fractions internally. Their displayed percentage difference is in percentage points. Strict verification aligns final-answer acceptance and accuracy, not reasoning correctness. |
| Optimizer | Demo 2 reinforcement learning uses AdamW at 3 × 10⁻⁴ with zero weight decay and gradient-norm clipping at 1. Pretraining uses AdamW at 10⁻³ with weight decay 0.01. Gradient-norm clipping is distinct from clipping a probability ratio. |

## Notation and organization

The loose-verifier string/subset notation was replaced by a readable LaTeX piecewise reward definition. Strict verification also uses a piecewise definition. Each applicable reward equation appears once per popup.

Undefined overbars and the unexplained expectation were replaced by explicit token means and finite response/group sums. The text defines indices, policy parameters, reference policy, lengths, log-ratio, estimator, loss contributions, and regularization coefficients next to their equations. It explains why the reference stays frozen and why matching beta values across demos does not imply matching regularization strengths.

The shared Demo 2 training explanation has one reusable definition. Experiment-specific sections describe correctness rewards, KL regularization, length penalties, or verifier mismatch. Detailed source records and reproducibility notes remain available under **Experimental Details & Example Sources**, collapsed initially. Original completions and token counts remain available there, including visually omitted termination periods.

Demo 1 is a categorical policy illustration. Demo 2 implements a simplified advantage-weighted policy-gradient loss with sampled KL. Neither is presented as implementing the full clipped probability-ratio GRPO objective in the [DeepSeek-R1 paper](https://arxiv.org/html/2501.12948v1#S2.SS2.SSS1).

## Completed-notebook verification and file-identity limitation

The preserved [notebook provenance record](training/notebook-provenance.json) identifies a completed notebook with SHA-256:

`57791f0894be6aa5af8ebcd9d5e68c91e215b036821324a5b6ce0ee00713e4f9`

The local `HW_5_1_RLVR_From_Scratch.ipynb` inspected during the initial review was a template containing unimplemented exercise functions. Its historical SHA-256 is:

`2a092644c454e6520861adfa667d2c8a5760501a83dfb092096b270ffe333f10`

Its supplied training loop agreed with the reinforcement learning rate, optimizer, and gradient-norm clipping reported above. The initial review therefore used the preserved completed Python extract and actual recording/evaluation code to verify the completed exercise functions.

An additional completed notebook, `HW_5_1_RLVR_From_Scratch (1).ipynb`, was subsequently inspected. Its SHA-256 is:

`edb7f412ad1a885f35d703b2f7c1fa6b314a1773c8c274af6f49f28ce06ecc55`

Comparing the parsed Python syntax trees, ignoring comments and docstrings, confirmed exact matches with the preserved [training extract](training/homework.py) for all five core functions:

- Answer parser: `extract_answer`.
- Reward function: `reward_fn`.
- Token log-probabilities: `completion_logprobs`.
- Advantage normalization: `group_advantages`.
- GRPO loss: `grpo_loss`.

The completed notebook also independently confirms AdamW, a reinforcement learning rate of 3 × 10⁻⁴, and gradient-norm clipping at 1. The core mathematical implementation is therefore independently corroborated by this completed notebook.

The completed notebook's file hash differs from the archived provenance hash, so exact notebook file identity remains unverified. Matching these functions does not establish identity of the whole notebook or reproduce the recorded training runs. The original provenance record and historical hashes remain unchanged. No retraining was performed.

## Validation

- All five popups reviewed with MathJax in Chromium at desktop and 390px/320px mobile widths.
- Curated A/D responses checked against their original source records. Intermediate-error styling is color-only, equals signs remain white, and verifier matches retain precedence.
- Approved-example suite: 341 checks passed.
- Intermediate-reasoning suite: 203 checks passed.
- Popup and arithmetic-format suite: 172 checks passed.
- Numerical KL aggregation checks passed against the actual training and evaluation functions.
- File hashes checked against the pre-edit snapshot to protect training code, recorded assets, annotations, mathematical engines, and camera/playback code.

No new training was required or performed. No measurements were fabricated, interpolated, or changed.

## Final symbol-definition audit

- All five popups define each symbol, index, and named function before or alongside its first equation. Each box is independently readable. Input question q, ground-truth answer a, and generated response y use the same meanings throughout.
- Learning to Reason now uses Acc_d and Acc_s for within-format accuracy, reserving a for the answer. Format shares u_d and u_s, and the direct/scratchpad subscripts, are defined before the weighted overall-accuracy equation. Empty-format contributions remain zero without inventing a conditional accuracy measurement.
- Parser functions are explicitly defined. Demo 1’s F_1 follows its fixed-response final-integer parser; Demo 2’s F uses the digit-only final field before the first period. Strict and loose reward equations use q and y consistently. Neither checks intermediate arithmetic.
- Definitions precede categorical logits/probabilities/reference vectors, group means and spreads, sampled-category indices, advantages, token/context indices, log-probabilities, reference log-ratios, k3 estimates, response means, loss contributions, regularization coefficients, and learning rates. The 3 in k3 names the estimator rather than a token index.
- No additional discrepancy was found between the displayed objective formulas and the preserved implementations. The earlier a-notation conflict and definitions appearing after first use were explanatory issues. Population versus sample standard deviation, the different zero-spread rules, equal-per-response token normalization, KL direction and reference policies, and plain gradient descent versus AdamW remain distinct and correct. Neither demo implements the paper’s clipped probability-ratio objective.

Training code, weights, evaluations, historical provenance records and notebook hashes are unchanged. Randomized display sampling and the optional false-positive inspection filter affect only which genuine recorded example is shown, never the evaluation formulas or aggregates.
