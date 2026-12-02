# Scene and state trials

Each interaction uses the live Vue handlers or browser navigation. Timings start at activation and end at the named observed state. WebGL cadence counts distinct document timeline frames submitting indexed geometry within that interval. Short intervals may contain fewer than two draws. Values show median [Q1–Q3]. Loading tests use sequential warm-cache reloads. The error test aborts the scene chunk.

An early star-card run could start while the overlay was still hidden. This produced a 4.2 ms desktop candidate median. The visible-card rerun waits for the overlay to become visible and resolves the actual CSS animation. Use that row for the card decision. [Visible-card trials](controls.md)

| Build | Condition | Interaction | Trials | First change ms | Destination ms | WebGL draw frames/s | Long tasks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | Desktop | Load to enabled gate | 10 | 32.0 [28.0–54.0] | 2408.3 [2381.9–2425.1] | 7.1 [7.0–7.2] | 1.5 [1.0–2.0] |
| Baseline | Desktop | Enter to gate removed | 10 | 33.3 [33.0–33.6] | 2006.0 [2005.5–2009.0] | 180.0 [180.0–180.0] | 0.0 [0.0–0.0] |
| Baseline | Desktop | Nav to settled section during scroll | 10 | 15.3 [15.0–15.4] | 4643.0 [4637.0–4648.6] | 146.9 [146.8–147.2] | 0.0 [0.0–0.0] |
| Baseline | Desktop | Canvas list link to project rows | 10 | 5.0 [4.7–7.5] | 5.0 [4.7–7.5] | — | 0.0 [0.0–0.0] |
| Baseline | Desktop | Constellation star to settled card | 10 | 2.0 [1.8–3.5] | 358.2 [353.3–363.2] | 179.9 [141.8–180.0] | 0.0 [0.0–0.0] |
| Baseline | Desktop | Scene error to enabled gate | 10 | 40.0 [36.0–44.0] | 1438.4 [1432.7–1441.6] | — | 0.0 [0.0–0.0] |
| Baseline | Phone 4× | Load to enabled gate | 10 | 188.0 [175.0–212.0] | 4528.6 [4462.5–4577.8] | 3.8 [3.6–3.9] | 19.0 [18.0–19.8] |
| Baseline | Phone 4× | Enter to gate removed | 10 | 28.3 [27.3–29.5] | 2008.6 [2008.1–2009.3] | 177.8 [177.0–178.5] | 0.0 [0.0–0.0] |
| Baseline | Phone 4× | Nav to settled section during scroll | 10 | 14.9 [13.2–16.1] | 4714.9 [4693.3–4736.6] | 147.0 [146.4–147.2] | 0.0 [0.0–0.0] |
| Baseline | Phone 4× | Canvas list link to project rows | 10 | 32.4 [29.4–38.8] | 32.4 [29.4–38.8] | — | 0.0 [0.0–0.0] |
| Baseline | Phone 4× | Constellation star to settled card | 10 | 7.9 [7.4–9.4] | 377.0 [371.0–417.7] | 57.2 [35.9–75.3] | 1.5 [0.2–2.0] |
| Baseline | Phone 4× | Scene error to enabled gate | 10 | 102.0 [100.0–198.0] | 1684.5 [1670.6–1696.6] | — | 1.0 [1.0–1.8] |
| Candidate | Desktop | Load to enabled gate | 10 | 32.0 [28.0–35.0] | 1921.5 [1906.4–1951.2] | 7.1 [6.9–7.3] | 2.0 [2.0–2.0] |
| Candidate | Desktop | Enter to gate removed | 10 | 17.6 [16.8–17.9] | 2006.6 [2005.7–2007.1] | 180.0 [180.0–180.0] | 0.0 [0.0–0.0] |
| Candidate | Desktop | Nav to settled section during scroll | 10 | 15.5 [15.5–15.6] | 1168.2 [1165.5–1171.0] | 180.0 [180.0–180.0] | 0.0 [0.0–0.0] |
| Candidate | Desktop | Canvas list link to project rows | 10 | 4.5 [4.2–5.1] | 4.5 [4.2–5.1] | — | 0.0 [0.0–0.0] |
| Candidate | Desktop | Constellation star to settled card | 10 | 4.2 [2.2–4.2] | 4.2 [4.2–249.1] | 155.9 [117.3–159.8] | 0.0 [0.0–0.0] |
| Candidate | Desktop | Scene error to enabled gate | 10 | 36.0 [36.0–37.0] | 75.8 [74.8–78.5] | — | 0.0 [0.0–0.0] |
| Candidate | Phone 4× | Load to enabled gate | 10 | 188.0 [188.0–192.0] | 4122.9 [4097.4–4146.2] | 3.9 [3.9–4.0] | 18.5 [18.0–19.8] |
| Candidate | Phone 4× | Enter to gate removed | 10 | 22.0 [20.4–22.8] | 2007.2 [2006.2–2008.9] | 178.5 [178.1–179.0] | 0.0 [0.0–0.0] |
| Candidate | Phone 4× | Nav to settled section during scroll | 10 | 20.5 [20.0–20.9] | 1198.4 [1198.1–1203.3] | 179.2 [178.3–180.0] | 0.0 [0.0–0.0] |
| Candidate | Phone 4× | Canvas list link to project rows | 10 | 30.6 [29.1–31.1] | 30.6 [29.1–31.1] | — | 0.0 [0.0–0.0] |
| Candidate | Phone 4× | Constellation star to settled card | 10 | 8.5 [8.3–10.4] | 261.3 [256.1–313.1] | 58.7 [42.9–69.3] | 1.0 [1.0–1.0] |
| Candidate | Phone 4× | Scene error to enabled gate | 10 | 100.0 [96.0–159.0] | 351.8 [341.5–406.1] | — | 1.0 [1.0–1.0] |
