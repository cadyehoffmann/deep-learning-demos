# Synchronized KL comparison and stationary reward verification

## Demo 2

The existing training-section KL graph is now **KL divergence over training**, with all five configurations β = 0, 0.25, 0.50, 0.75, 1.00 displayed together. It reuses the coefficient colors and verified checkpoint sources from the existing comparison module. One shared, fixed y-axis covers all five complete runs; the x-axis stays at 0–200 optimizer updates. The chart is 400px tall on desktop and 340px on mobile, full-width, with a five-coefficient legend and measured-point markers.

At a displayed update, each series includes only genuine checkpoints at or before that update. The β=0 control includes its additional ten-update evaluations and update 25; the other coefficients use their six recorded checkpoints. All 46 saved points are present at update 200. Straight segments connect measurements; no points are fabricated, smoothed or extrapolated. Before Training and Reset show the actual update-0 baselines. After Training shows complete trajectories. Pause freezes all five series together.

The selected coefficient has a 4.5px stroke and bold legend label, drawn last; the other four keep 3px strokes and full visibility. Selection still controls the response, strategy usage and individual accuracy. The earlier full-comparison section and its toggles remain independent; toggling those curves cannot hide a training comparison curve. No single-configuration KL graph was added or retained elsewhere.

## Demo 1

Only the Step 1 → Step 2 transition can skip camera movement. The predicate measures the actual sampling heading/cards, verifier, horizontal viewport and sticky toolbar bottom. If both steps are already fully visible, the camera makes **no scroll, scale or translation writes**, and reward verification begins on its original 2,300ms computation clock without the unused 1,750ms camera prefix.

If either panel does not fit, the existing transition remains in use. Initial direct positioning, viewport-fitting code, zoom intensity, 500/600/650ms phase timings, easing and return-loop implementation are unchanged. Resizing continues to permit the existing readable fit. Actual browser checks exercise stationary 1440×1200/G4 and 1440×1000/G4 views, plus fallback 1366×768/G4 and 1024×700/G14 views. Later transitions and exactly one policy update per round are verified in every case.

## Verification

The combined suite checks every plotted value against the original records at every training checkpoint for every selected coefficient; shared axis mapping; five-curve visibility; highlight width; selected-model accuracy; Before/After/Reset; automatic playback and pause/resume; independent legends; 1440/1024/390/320px graph layouts; and camera motion traces in fitting/fallback configurations.

Visual review includes measured updates 100 and 200, highlighted β=0.50, desktop/mobile legends and graph rendering, and stationary/fallback full walkthroughs. All 199 experimental assets, numerical engines, Math Details and Reward Hacking code match the task’s starting snapshot. Camera fitting, transition phases and the return-loop code are also preserved verbatim.

No staging, commit, push or deployment was performed.

![Training comparison at update 100](../reasoning/validation/synchronized-kl-update100.png)

![Complete trajectories at update 200](../reasoning/validation/synchronized-kl-update200.png)

Final results: **349** synchronized graph/camera checks, **139** camera/modal checks, **137** independent-comparison checks, **608** four-tab checks, **22** numerical tests and **62** functional checks passed. No JavaScript or MathJax errors were reported. All source syntax and whitespace checks passed.
