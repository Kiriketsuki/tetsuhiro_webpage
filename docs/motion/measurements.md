# Navigation strip reveal

Ten class-triggered reveals per condition on the live 404 route with the site canvas mounted. Timing begins at the class change. First change samples computed opacity each animation frame. Values give median [Q1–Q3]. Long tasks and layout shift cover each ten-run window including resets. Phone uses a viewport and CPU emulation.

| Build | Viewport | CPU slowdown | First change (ms) | Settled (ms) | Frame callbacks/s | Long tasks | Layout shift |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | Desktop | 1 | 600.0 [600.0–600.0] | 1400.0 [1400.0–1400.0] | 180.0 [180.0–180.0] | 5 | 0 |
| Baseline | Phone | 4 | 603.7 [600.0–605.5] | 1400.0 [1399.9–1400.0] | 180.0 [180.0–180.0] | 19 | 0 |
| Candidate | Desktop | 1 | 5.5 [5.5–5.6] | 244.5 [244.4–244.5] | 180.0 [161.1–180.0] | 1 | 0 |
| Candidate | Phone | 4 | 5.5 [5.4–9.2] | 245.0 [244.4–295.7] | 113.1 [89.1–179.9] | 18 | 0 |
