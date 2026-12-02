# Browser input trials

Ten trusted inputs per row. Chrome samples the indicated style, text or scroll offset at animation frames from the event timestamp. Last change precedes a quiet observation window. Frame callbacks approximate main-thread cadence. Phone denotes a 390 × 844 viewport with 4× CPU slowdown and the same input device. Values show median [Q1–Q3].

| Build | Viewport | Input and observed property | Responses / 10 | First change, ms | Last change, ms | Frame callbacks/s |
| --- | --- | --- | --- | --- | --- | --- |
| Baseline | Desktop | 404 return link hover / color | 10 | 4.6 [3.6–4.7] | 205.4 [204.2–208.4] | 180.2 [173.7–180.2] |
| Baseline | Desktop | Nav focus / label | 10 | 13.6 [13.4–14.2] | 497.0 [496.6–497.5] | 180.0 [180.0–180.0] |
| Baseline | Desktop | Project row hover / background | 10 | 14.6 [12.6–20.4] | 167.1 [163.3–170.9] | 180.2 [180.2–180.3] |
| Baseline | Desktop | Lantern activation / rotation | 10 | 3.4 [2.3–3.5] | 3203.5 [3202.4–3208.8] | 180.0 [180.0–180.0] |
| Baseline | Desktop | Navigation to contact / scroll | 10 | 21.1 [21.1–25.0] | 937.8 [937.7–941.5] | 180.0 [180.0–180.0] |
| Baseline | Phone 4× | 404 return link hover / color | 10 | 5.6 [4.6–8.7] | 203.8 [203.0–210.4] | 154.0 [95.8–180.8] |
| Baseline | Phone 4× | Nav focus / label | 10 | 11.4 [10.8–13.2] | 494.4 [494.0–496.4] | 180.2 [180.0–180.2] |
| Baseline | Phone 4× | Project row hover / background | 10 | 14.0 [12.7–14.4] | 164.1 [163.2–191.0] | 180.3 [87.1–181.3] |
| Baseline | Phone 4× | Lantern activation / rotation | 10 | 2.3 [1.7–3.5] | 3202.4 [3202.0–3207.5] | 179.8 [178.8–180.0] |
| Baseline | Phone 4× | Navigation to contact / scroll | 10 | 21.2 [20.4–23.6] | 959.7 [959.3–962.6] | 177.6 [177.4–177.9] |
| Candidate | Desktop | 404 return link hover / color | 10 | 4.6 [4.5–4.8] | 126.7 [126.5–126.9] | 180.2 [157.1–180.2] |
| Candidate | Desktop | Nav focus / label | 10 | 13.0 [11.4–14.4] | 203.7 [203.2–205.4] | 180.0 [180.0–180.1] |
| Candidate | Desktop | Project row hover / background | 10 | 15.4 [15.3–15.5] | 104.4 [104.2–104.4] | 180.4 [180.3–180.4] |
| Candidate | Desktop | Lantern activation / rotation | 10 | 2.1 [1.7–2.5] | 1202.2 [1201.8–1202.5] | 180.0 [180.0–180.0] |
| Candidate | Desktop | Navigation to contact / scroll | 10 | 20.5 [18.6–21.0] | 937.2 [935.1–937.7] | 180.0 [180.0–180.0] |
| Candidate | Phone 4× | 404 return link hover / color | 10 | 5.6 [4.6–8.4] | 125.8 [125.3–170.0] | 154.0 [85.2–180.9] |
| Candidate | Phone 4× | Nav focus / label | 10 | 14.3 [13.4–14.8] | 203.1 [202.2–203.7] | 180.0 [180.0–180.0] |
| Candidate | Phone 4× | Project row hover / background | 10 | 14.2 [13.5–17.8] | 104.3 [102.5–136.8] | 181.6 [107.0–182.1] |
| Candidate | Phone 4× | Lantern activation / rotation | 10 | 2.5 [1.8–3.5] | 1203.3 [1202.3–1205.5] | 180.0 [180.0–180.0] |
| Candidate | Phone 4× | Navigation to contact / scroll | 10 | 20.9 [20.5–21.2] | 959.7 [959.2–961.5] | 178.3 [177.5–178.3] |
