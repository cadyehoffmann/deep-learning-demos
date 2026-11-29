# Visual and usability refinement validation

Local preview: http://127.0.0.1:8765/

## Demo 1

- Response-number labels use the existing periwinkle accent. Arithmetic remains white; reward and advantage colors are unchanged.
- One compact sticky toolbar contains the existing heading, controls, counter and all four stage indicators. It remains bounded to the walkthrough. Mobile uses a compact header/control row and two rows of stage labels.
- Scroll destinations measure the complete toolbar. The Step 3 preceding-card/connector context remains visible. The Step 4 feedback path, clock, easing and return behavior are unchanged; the question destination accounts for the larger toolbar.
- The fixed-question explanation is the exact requested text. Categories, initial 25% probabilities, sampling, cumulative counts and policy updates are unchanged.

## Reward Hacking training

- Two side-by-side verifier buttons replace the dropdown, with the existing blue selected styling and exact requested rule descriptions. Compact conditions come from actual metadata.
- Initial state: no evaluation response, judgment, individual reward, displayed metrics or plotted measurements. Only graph axes and legend appear.
- First Step or Watch Training displays the pretrained evaluation at update 0. Step then visits genuine checkpoints 10, 20, …, 200. Watch waits the existing 2.5 seconds between displayed checkpoints. Pause, Reset and configuration switching cancel stale playback correctly.
- Reset and switching verifiers restore the unloaded display. The Next Evaluation Response control is removed. Each displayed checkpoint still uses an unfiltered recorded response selected by the same outcome-independent hash at matched question indices.
- Metrics are Responses rewarded, True final-answer accuracy, and Reward–accuracy gap. Plot title: Reward versus true accuracy.
- Blue is solid periwinkle at 5.5px, drawn first. Green is 3px with a 9/6 dash pattern, drawn on top at the actual measured coordinates. No offsets or altered measurements distinguish the strict curves.
- Graph height is 330px versus 200px previously (+65%). At laptop/desktop widths the playback counter, response, metrics and graph occupy approximately 694px together. Graph text uses an unscaled 12px SVG coordinate system; response arithmetic remains 34px desktop / 32px mobile.
- Below the graph, the concise disclosure and measured final conclusion are the only default explanatory paragraphs. Experimental details is collapsed initially and retains the full configuration, seeds, normalization, record identifiers, checkpoint hashes, evaluation protocol, per-response verifier explanation and scientific qualifications.
- Strict completion includes exactly: “The curves overlap because the strict verifier rewards only correct final answers. The reward and true final-answer accuracy are therefore aligned.” Strict verification does not certify intermediate reasoning.

## Integrity

All 160 protected training, inference, model, checkpoint, evaluation and curated-example files match their start-of-pass hashes. The approved 20-example manifest, introductory markup, response rendering, navigation rendering and styling remain unchanged. The first three Demo 2 experiments retain their existing behavior and original six checkpoints. No training was rerun and no experiment was modified.

Final rates are still derived from the same full recorded evaluations: loose 98.1% responses rewarded, 85.9% true final-answer accuracy, 12.2 percentage points; strict 97.0%, 97.0%, zero.

## Validation

All eleven relevant suites passed:

- Usability: 140 checks, including all 21 checkpoints per verifier, clean initial/reset states, real response provenance, per-point plotted-rate verification, exact strict overlap, drawing order, widths/dashes, final terminology and explanation, stale playback cancellation, readable unified toolbar at G=4/14/32 and desktop/mobile widths.
- Approved examples: 341 source/order/highlight/display/navigation checks, unchanged.
- Reward Hacking: 338 recorded source, model hash, evaluation and playback checks.
- Presentation: 44 compact-layout, Step/Play, pause, feedback and reduced-motion checks.
- Existing numerical/browser: 22 numerical tests, 62 functional checks.
- Cumulative samples: 41; remaining Demo 2: 72; shared-group/four-stage regression: 114.
- Animation: three complete desktop/mobile rounds; adaptive sample layouts: 18; toolbar following: 12 checks.

Rendered initial state, final loose/strict curves, and the mobile combined toolbar were inspected in Chrome. Layouts were tested at 1440/1366/1280/1024/390/320px as applicable. Blue remains visible between green dashes in the coincident strict curves. No browser errors or missing local assets. `git diff --check` passes.

## Files changed in this pass

- `index.html`, `app.js`, `style.css`: fixed-question explanation, label color, unified sticky toolbar and full-height scroll accounting.
- `reasoning/reward-hacking.js`, `reasoning/reasoning.css`: training-section controls, presentation lifecycle, plot and details.
- `tests/usability-checks.py` (new); existing `approved-examples-checks.py`, `reward-hacking-checks.py`, `presentation-checks.py`, `animation-checks.py`, `follow-checks.py` updated for the requested UI contract.
- Collection `README.md`, `reasoning/README.md`, and this report.

Nothing staged, committed, pushed or deployed. Unrelated local work is preserved.
