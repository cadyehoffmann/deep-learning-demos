# Camera refinements and fixed learning-rate disclosure

The existing flow-only camera, three phases, easing, pausable clock, toolbar and final return-loop implementation are retained. Overview calibration uses panel-center distance, so framing adjustments cannot deepen the zoom. Overview depth is multiplied by 0.88: a previous focused-scale fraction of 0.50–0.65 becomes approximately 0.56–0.692. Only the initial sampling stage uses a direct 650 ms focus transition, without overview zoom. Watch smoothly prepares this focus while remaining paused and unsampled; the sampling heading is visible, and Play/Step still controls genuine sampling.

Resting framing biases the focused view 15% toward the current position, within the interval that fits the whole active panel beneath the measured toolbar and above the viewport bottom. Spare space includes the complete preceding panel when possible; a fit adjustment no larger than 3% can retain its heading. Readability remains the priority for oversized layouts. The first bend of the existing return connector is measured and included in the final framing. Connector geometry is prepared before fitting, without painting a completed animation frame. No hardcoded stage scroll offsets were added. The return-loop method is byte-identical to its starting implementation.

## Verified rates

- Demo 1 displays **Learning rate: η = 0.3** beside G and β. It derives its readout from the unchanged `LEARNING_RATE` constant; there is no input or slider.
- The original homework notebook at `ASSIGNMENTS/Hw5/HW_5_1_RLVR_From_Scratch.ipynb`, code cell 17, defines `rlvr_train(..., lr=3e-4, ...)` and constructs AdamW with that rate. Code cell 11 defines `pretrain(..., lr=1e-3, ...)` with AdamW.
- The actual collection recording pipeline independently confirms AdamW `lr=3e-4` for RL (`reasoning/training/record.py`) and `lr=1e-3` for pretraining. Saved training metadata remains 0.0003.
- All four Demo 2 tabs display **Learning rate: 3 × 10⁻⁴** alongside shared conditions. Each Math Details popup includes the requested HW 5.1 explanation, and its configuration identifies pretraining **10⁻³ (AdamW)**.

## Browser validation

Real Chrome playback is inspected at each resting step, particularly Steps 2 and 3, with a recorded requestAnimationFrame trace for first-entry scale, consecutive overview scale, stationary toolbar and one-update return. Desktop and mobile fixed-parameter layouts were inspected. Additional multi-viewport, pause/reset/replay, reduced-motion and numerical regressions are recorded in the final test summary.

All 199 experimental assets, numerical training engines, original homework/recording scripts and Demo 2 comparison module remain unchanged. No training hyperparameter, weight, measurement, mathematical explanation or verifier was modified. All work is local; nothing was staged, committed, pushed or deployed.

## Final results

- **33** final camera/rate checks and **139** final multi-viewport camera/modal checks passed. Observed minimum scales on the real-time 1366×768/G4 run: Step 1 **1.000**, Step 2 **0.692**, Steps 3 and 4 **0.667927** (their focused comparison scale is about 0.965).
- **22** numerical tests and **62** functional checks passed. Stable animation geometry, frozen pause and exactly one update per round passed at the existing three desktop/mobile configurations.
- **140** usability, **43** expanded-feature and **608** four-tab regression checks passed. No browser or MathJax errors were reported.
- Resting screenshots cover all four steps at 1440×900/G4, 1366×768/G14, 1024×700/G32, 390×844/G4 and 320×900/G32. The 1440px Step 3 view retains the preceding reward-verification heading and the complete comparison panel. Oversized mobile content keeps the existing readable scrolling fallback.
- First entry, Steps 2/3, final update/return, and desktop/mobile learning-rate placement were visually inspected in Chrome. Screenshots remain in `/private/tmp/deepseek-camera-rate-*.png`, `/private/tmp/deepseek-framed-*.png` and `/private/tmp/deepseek-learning-rate-panel-*.png`.

[Machine-readable results](camera-rate-results.json). All source syntax and whitespace checks passed. No experimental asset or training hyperparameter changed.
