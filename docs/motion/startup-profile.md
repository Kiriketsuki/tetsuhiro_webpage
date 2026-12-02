# Throttled startup

Ten candidate gate loads at 390 × 844 and 4× CPU slowdown. Chrome reported 194 long animation frames. The table sums the rendering phase and the longest attributed script categories across those frames. Script entries are individually attributed above the browser reporting threshold. Rendering and script time can overlap.

| Source and invoker | Cumulative ms |
| --- | --- |
| (unattributed script) · TimerHandler:setTimeout | 10919 |
| Rendering phase | 2959 |
| three-DNkC_wnO.js · Worker.onmessage | 2514 |
| three-DNkC_wnO.js · FrameRequestCallback | 2329 |
| scene-DG8Qjl1Z.js · Worker.onmessage | 1613 |
| main-DJzSz043.js · http://localhost:4785/assets/main-DJzSz043.js | 885 |
| scene-DG8Qjl1Z.js · import.then | 729 |
| scene-DG8Qjl1Z.js · Scheduler.yield.then | 684 |
| scene-DG8Qjl1Z.js · http://localhost:4785/assets/scene-DG8Qjl1Z.js | 516 |
| scene-DG8Qjl1Z.js · TimerHandler:setTimeout | 329 |
| three-DNkC_wnO.js · TimerHandler:setTimeout | 198 |
| main-DJzSz043.js · TimerHandler:setTimeout | 57 |
