# KL comparison section validation

Tab B now has a third section, **Comparing KL Regularization Strengths**, below the complete existing training section and its Math Details button. Both full-width graphs load all recorded data immediately on entering the tab, independently of its selected training coefficient, checkpoint or playback state.

## Sources and rendering

The five primary configurations are `strict` (β=0), `beta025`, `beta050`, `beta075`, and `beta1`. Their original `assets/runs.json` frames supply checkpoint metrics. The strict control also has genuine every-ten-update evaluations in `assets/reward-hacking-checkpoints.json`; the comparison merges those with the original schedule, retaining update 25, checking duplicated checkpoints agree, and sorting by actual update. The result is 22 control points and six points for each other configuration: **46 measured checkpoints per graph**. The original training playback still uses its original six checkpoints.

The plots use the saved `metrics.kl` in nats/token and `metrics.accuracy` on a 0–100% scale. Straight SVG polyline segments connect actual measurements. There is no smoothing, extrapolation, interpolation of experimental results, retraining, or data modification. The different checkpoint densities are explicitly disclosed.

A sequential light-cyan → blue → violet palette identifies β consistently in both graphs. All five curves are shown initially. Clicking a legend button toggles that coefficient in both graphs, with keyboard activation and pressed-state semantics. Axis ranges remain fixed when curves are hidden. Each actual checkpoint provides a hover/focus tooltip containing β, update, and measured value; Escape dismisses it. A late-loading control manifest cannot override a newer tab selection.

The explanation derives endpoint results from the records: β=0 reaches KL 0.292 nats/token and 97.0% accuracy; β=1 reaches KL 0.042 and 79.5%. It explains the policy-departure/correctness trade-off while explicitly avoiding a monotonicity claim at every checkpoint and retaining the single-seed, in-distribution qualification.

## Validation

- **137 comparison checks passed:** recorded accuracy from source rows, every plotted checkpoint and exact value, straight segments, consistent colors, hover/focus tooltips, keyboard dismissal/toggling, hidden/restored curves, fixed axes, playback/reset/slider independence, delayed tab switching, Math Details, and responsive layouts at 1440/1024/390/320 pixels.
- **608 existing four-tab checks passed.** Their section-count assertion now expects three visible sections only in B, with two in A and C.
- **49 inference/prefix checks passed**, including GitHub Pages path handling and original/new checkpoint parity; maximum logit error 0.0000022167. No missing local assets or browser exceptions.
- All **199 experimental assets**, Demo 1, training engines, original TinyGPT inference, curated completions and Reward Hacking controller match their starting SHA-256 values.
- Desktop/mobile graphs were visually inspected, including legends, all measured markers, readable axes, and responsive tooltips.

Changes are confined to the new comparison module, localized styles, a small optional extension to the existing SVG renderer, activation integration, tests and collection documentation. Existing individual-training graphs retain their defaults and metric colors. No staging, commit, push or deployment was performed.

![Desktop comparison graphs](validation/kl-comparison-desktop.png)

![Mobile comparison graphs](validation/kl-comparison-mobile.png)
