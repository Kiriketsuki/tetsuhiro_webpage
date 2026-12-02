# Motion study

The baseline recording uses the production build of icon commit `42f7e36` at 1280 × 800. All three clips follow the same interactions. All size budgets passed at capture. The shell stylesheet occupied 7.98 of 8.00 kB gzip.

## Design hypotheses

- Shorten feedback on frequently used controls and reserve slower easing for larger scene changes. Use deceleration for entrances. [IBM Carbon motion guidance](https://carbondesignsystem.com/elements/motion/overview/)
- Use a critically damped response for progress that must stay monotonic and an underdamped response for the swinging lantern. Damping controls overshoot. [Apple, Animate with springs](https://developer.apple.com/videos/play/wwdc2023/10158/)
- Measure first visible feedback separately from settling. Interaction to Next Paint includes input delay, processing and presentation delay. [INP](https://web.dev/articles/inp)
- Keep scroll-linked effects synchronized with scroll progress and avoid main-thread work per scroll event where native timelines suffice. [Chrome scroll-driven animations](https://developer.chrome.com/docs/css-ui/scroll-driven-animations)
- When the user requests reduced motion, present destination states directly and retain focus and selection cues. [W3C animation from interactions](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html)

## Interaction audit

| Surface | Feedback and implementation |
| --- | --- |
| Loading and scene failure | The gate meter follows actual progress with a critically damped spring. Its final approach takes 160–580 ms according to the remaining distance. A failed scene unlocks Enter immediately after the error renders. Reduced motion updates the meter in discrete steps. |
| Gate | The lantern pivots about its original hook. Its damped response uses a 15 rad/s natural frequency and a 0.26 damping ratio. Activation by keyboard and pointer uses the same frames. The gate exit retains its original artwork sequence. |
| Hover, press and keyboard focus | Kiconmaker glyphs rise one CSS pixel on hover and compress to 94% while pressed. The accessible name and target stay fixed. Project rows change fill, action and contact links change color, and the focus ring follows the live motion preference. |
| Navigation | Section controls start fading in as soon as they become available. Labels settle after the short scramble. The home section and route headers use the shared reveal duration. |
| Scroll | The viewport remains the source of the active section. Touch retains native snap. Desktop snap uses the exit and scene durations. The contact links remain available as ordinary links. |
| Project wall, list and case folder | The canvas list note and pins share a frame-rate-independent lift. Keyboard focus also moves the board to keep its target visible. Opening the list, project sheet and case folder uses the reveal token. |
| Constellations | The camera eases into a selected figure over 420 ms. The skill card appears on selection and its text stays available during the move. The star chart uses its existing geometry. |
| 404 | Both the routed and static error page use the brass return link, including its keyboard focus state. Vite writes the motion variables into each HTML entry so the static page gets them on first paint. |
| Reduced motion | CSS variables resolve to zero duration. The gate drops the lantern rotation, the home page skips animated snap on entry, and the camera, text scramble and skill dust consult the preference. |

## Measurement conditions

The reference build is the icon commit `42f7e36`. Tests run against local production builds in one Chrome browser at a time. Desktop is 1280 × 800. Phone is 390 × 844 with a 4× CPU slowdown. These are viewport and CPU simulations on a shared Windows machine. Ten samples per build and condition support the medians and interquartile ranges.

The input table starts its clock at the input event. The navigation-strip table isolates the CSS reveal by changing its state class. Frame-callback rates describe main-thread scheduling. The scene table separately counts frames that submitted indexed WebGL geometry. The renderer intentionally skips draws while the gate is closed, on a static wall and when reduced motion is active. Its ambient scene target is 30 fps. Scroll and camera travel draw while the view moves.

[Navigation reveal](measurements.md) · [Input trials](input-trials.md) · [Scene trials](scene-trials.md) · [Control feedback](controls.md)

## Decisions from the trials

At 4× CPU slowdown, the baseline scroll reached Contact in 960 ms. Waiting for the camera kept the destination text from settling until 4,715 ms. The candidate reveals the destination at the end of scrolling. The section settled in 1,198 ms and its WebGL draw cadence was 179 frames/s over the sampled interval. On desktop, the corresponding settle time fell from 4,643 to 1,168 ms. The shorter sampling interval captures more of the continuous camera movement.

The original nav delayed its entrance by 600 ms. The candidate removes the delay and uses a 240 ms fade. A project row changes color in the same first few frames on either build, but the candidate settled about 60 ms sooner on desktop. The lantern spring settled about two seconds sooner on both viewports. The gate still supplies a complete two-second exit for its artwork in normal motion.

The baseline gate finished its count animation even after the scene failed. Skipping that wait brought the error path from 1,684 to 352 ms on the throttled viewport. Successful loading still includes scene initialization and shader compilation. The shorter final count brought the median ready time from 4,529 to 4,123 ms. [Startup attribution](startup-profile.md)

The case folder, list sheet and star card retained their original composition. On the throttled viewport, their entrance medians fell from 417 to 258 ms, 489 to 284 ms and 371 to 256 ms. The star chart previously continued moving for 815 ms after a drag interrupted a flight. Cancelling the flight on the first drag or zoom input gave the visitor control on the first sampled change, 1.6 ms after dispatch in the drag trial. Icon hover and press now give feedback in 9 and 18 ms respectively on the same viewport.

The project list route mounts many rows in a single update. Its first mounted frame still took around 30 ms on the throttled viewport across both builds. The shorter entrance improves settling. The control and input trials cover open, close, list insertion and removal through the actual wall sheet and case routes. Contact delegates email delivery to the mail client. The site has no submission-success animation.

Chrome recorded 194 long animation frames across ten throttled candidate startups. The attribution identifies scene and Three.js worker-message callbacks, animation-frame callbacks, and rendering work. Its largest bucket was timer work without a source URL, so the trace cannot assign that time to a particular application function. These costs occur while loading the scene. The candidate still recorded a median 18.5 tasks over 50 ms on a successful throttled load, and zero during the measured scroll-to-section interval. The navigation-strip layout-shift observer recorded zero in all four windows. The throttled candidate recorded 20 long tasks across the ten reveal/reset cycles versus 19 in the baseline. The shorter candidate transitions overlapped more of the initial scene setup. These short observation windows do not establish a sustained frame-rate regression.

## Recordings and reproduction

The recordings use the same sequence on both production builds, covering the gate, navigation to Contact, wall drag, list, case, star chart, 404, icon feedback and failed scene load. The reduced-motion recording uses the candidate with Chrome emulating the system preference from document creation. [Before](before.mp4) · [After](after.mp4) · [Reduced motion](reduced.mp4) · [Reduced-motion checks](reduced-motion.md)

Chrome 158.0.8127.91 and Playwright for Python 1.65.2 ran the study. Build each revision with `npm ci` and `npm run check`, then serve its `dist` with Vite preview on a distinct loopback port. Run each script in this folder serially with the baseline and candidate URLs in that order. The startup profiler and reduced-motion check take only the candidate URL. The clip recorder also uses FFmpeg.

The final production check measured 99.63 / 110 kB shell JavaScript, 199.22 / 200 kB scene JavaScript and 7.85 / 8 kB shell CSS, all gzip. Every model, texture and route chunk also passed its existing limit.
