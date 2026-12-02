# Navigation strip reveal

Ten class-triggered reveals per condition on the live 404 route with the site canvas mounted. Timing begins at the class change. First change samples computed opacity each animation frame. Values give median [Q1–Q3]. Long tasks and layout shift cover each ten-run window including resets. Phone uses a viewport and CPU emulation.

| Build | Viewport | CPU slowdown | First change (ms) | Settled (ms) | Frame callbacks/s | Long tasks | Layout shift |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | Desktop | 1 | 602.8 [599.9–605.5] | 1399.9 [1399.9–1400.0] | 180.0 [180.0–180.0] | 3 | 0 |
| Baseline | Phone | 4 | 600.0 [600.0–604.1] | 1400.0 [1399.9–1400.1] | 180.0 [180.0–180.0] | 19 | 0 |
| Candidate | Desktop | 1 | 5.5 [5.5–5.6] | 244.4 [244.4–244.4] | 180.0 [167.4–180.1] | 1 | 0 |
| Candidate | Phone | 4 | 5.5 [5.4–6.3] | 244.5 [244.3–258.2] | 110.9 [99.0–180.0] | 20 | 0 |
