# Viewport and Math Details validation

The subsequent, stronger overview animation and expanded experiment runs are documented in [the current validation report](expanded-configurations-validation.md).

The previous walkthrough framed section tops with stage-specific offsets, reserved excessive preceding content, and used scrolling separate from the playback clock. This could cut off the active comparison panel and disconnect the transition from its incoming connector.

`walkthrough-camera.js` measures the actual active panel, incoming SVG connector, preceding panel, viewport, and sticky toolbar. It prioritizes the whole active panel, uses spare height for context, and applies subtle flow-only scaling and movement on the existing playback clock. The toolbar is not transformed. Typesetting and responsive layout changes invalidate measurements. A readability floor prevents excessive shrinking; tall layouts use normal document scrolling. Step 4 retains its explanation and update animation before the exclusive feedback-arrow return begins. Pause, reset, and replay cancel or freeze presentation state without additional training.

All four Demo 2 tabs now have the same Math Details modal. Tab-specific equations are followed by the original shared mathematical material and the complete current experimental methodology. The separate Experimental Details accordion is removed. Native close, Escape, and backdrop interactions remain available. Equations are typeset after opening at the actual modal width.

## Browser verification

Actual Chrome playback and resting screenshots cover every step at 1440×900/G4, 1366×768/G14, 1024×700/G32, 390×844/G4, and 320×900/G32. Screenshots are saved outside the repository under `/private/tmp/deepseek-framed-*-step*.png`. Desktop comparison panels fit completely, including their bottom explanations. Tall sample grids and mobile comparison panels use the readable scrolling fallback. Connector endpoints are checked against transformed panel positions.

`tests/camera-modal-checks.py` covers 139 checks: framing, readability, stationary toolbar, connectors, pause, reset, replay, automatic playback, reduced motion, exact update counts, every tab's mathematical content and dismissal methods, and the mobile modal. Existing numerical, animation, adaptive-layout, presentation, cumulative-sampling, inference, approved-example, reward-hacking, four-tab, refinement, and usability suites were also exercised. The browser verification test now waits for the verification animation to complete rather than assuming its former fixed duration.

SHA-256 comparison against the task's starting snapshot confirms 163 protected training, inference, model, data, checkpoint, and asset files are unchanged. No mathematical engine, experimental measurement, verifier definition, or curated completion changed. No staging, commit, push, or deployment was performed.
