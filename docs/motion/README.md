# Motion study

The baseline recording shows the production build of 42f7e36 at 1280 × 800. Enter activates the lantern gate. All size budgets passed at capture. The shell stylesheet occupied 7.98 of 8.00 kB gzip.

## Design hypotheses

- Shorten feedback on frequently used controls and reserve slower easing for larger scene changes. Use deceleration for entrances. [IBM Carbon motion guidance](https://carbondesignsystem.com/elements/motion/overview/)
- Test a critically damped icon return. Damping controls overshoot and stiffness controls the response speed for a given mass. [Apple, Animate with springs](https://developer.apple.com/videos/play/wwdc2023/10158/)
- Measure first visible feedback separately from settling. Interaction to Next Paint includes input delay, processing and presentation delay. [INP](https://web.dev/articles/inp)
- Keep scroll-linked effects synchronized with scroll progress and avoid main-thread work per scroll event where native timelines suffice. [Chrome scroll-driven animations](https://developer.chrome.com/docs/css-ui/scroll-driven-animations)
- When the user requests reduced motion, present destination states directly and retain focus and selection cues. [W3C animation from interactions](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html)
