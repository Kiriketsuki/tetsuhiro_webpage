import { duration, meterSpring } from '../motion.js'
// The gate meter: the load share the lantern shows. Name.vue feeds it the real share, and it
// drives the art with Web Animations on transform and opacity only. The compositor runs those,
// so the meter keeps moving while the main thread downloads, parses, builds or compiles.
//
// Each plan replaces the running animations with one long animation that starts at the value
// and the speed shown now. The value follows a goal like a critically damped spring, so a new
// share changes the speed and never the value. The goal never falls below the real share, and
// while work is pending it creeps on past it, toward CAP and no further, so the lamp keeps
// brightening through a long download or compile. The goal carries over from plan to plan:
// a plan that started the creep again from the value made a meter that planned often crawl.
// The value never moves backwards. Only finish() takes it to 1.

// The most the meter shows before the load is done.
const CAP = 0.96
// How far past the real share the goal heads, and the time constant of that lead in seconds.
const LEAD = 0.15
const LEAD_S = 5
// The time constant, in seconds, of the drift toward CAP that keeps a goal ahead of the real
// share creeping on. A shorter drift ran the meter well ahead of a slow 3G load: at 12 s the
// meter reached 90 percent at 42 s and then held near 95 percent for 20 s.
const DRIFT_S = 90
// The spring stiffness, 1/s. A larger value follows the goal more closely. The spring trails a
// steady goal by 2 / STIFFNESS seconds.
const STIFFNESS = meterSpring
// One plan covers this long. A new share or the refresh in Name.vue plans again long before.
const HORIZON_S = 90
// Keyframes per plan. They crowd at the start, where the speed changes most.
const KEYS = 72
const STEP_S = 1 / 240
// The longest the run to 1 waits for a frame, in milliseconds.
const FRAME_WAIT_MS = 250

// The value, its speed per second and the goal of a plan at a time on the document timeline.
const sample = (plan, time) => {
    const tau = Math.max(0, (time - plan.start) / 1000)
    const { times, values, goals = values } = plan
    const last = times.length - 1
    if (tau >= times[last]) return { value: values[last], speed: 0, goal: goals[last] }
    let i = 1
    while (times[i] < tau) i++
    const k = (tau - times[i - 1]) / (times[i] - times[i - 1])
    const speed = (values[i] - values[i - 1]) / (times[i] - times[i - 1])
    return { value: values[i - 1] + k * (values[i] - values[i - 1]), speed, goal: goals[i - 1] + k * (goals[i] - goals[i - 1]) }
}

// Key times from 0 to the horizon, close together at the start.
const keyTimes = (horizon) => Array.from({ length: KEYS + 1 }, (_, i) => horizon * (i / KEYS) ** 2)

// Integrates the creeping goal and the spring that follows it, and keeps the value monotonic
// and under CAP. The goal moves by its own rule at each step, so how often the meter plans
// does not change how fast it creeps.
function follow(from, speed, goalNow, real) {
    const start = Math.max(from, goalNow, Math.min(real, CAP))
    const times = keyTimes(HORIZON_S)
    const values = [from]
    const goals = [start]
    let x = from
    let v = Math.max(0, speed)
    let tau = 0
    let g = start
    for (let i = 1; i < times.length; i++) {
        while (tau < times[i]) {
            g += Math.max((Math.min(CAP, real + LEAD) - g) / LEAD_S, (CAP - g) / DRIFT_S) * STEP_S
            // The value cannot go back, so the speed stays at zero or above. A value past the
            // goal then waits for the goal, and starts again from rest.
            v = Math.max(0, v + (STIFFNESS * STIFFNESS * (g - x) - 2 * STIFFNESS * v) * STEP_S)
            x = Math.min(CAP, x + v * STEP_S)
            tau += STEP_S
        }
        values.push(x)
        goals.push(g)
    }
    return { times, values, goals }
}

// A cubic from the value and speed now to 1 at rest.
const finishDuration = from => duration('exit') + duration('scene') * (1 - from)

function finishCurve(from, speed) {
    const duration = finishDuration(from)
    if (duration === 0) return { times: [0], values: [1] }
    const times = Array.from({ length: 25 }, (_, i) => (duration * i) / 24)
    const m = Math.max(0, speed) * duration
    let last = from
    const values = times.map((t) => {
        const s = t / duration
        const h = (2 * s ** 3 - 3 * s ** 2 + 1) * from + (s ** 3 - 2 * s ** 2 + s) * m + (-2 * s ** 3 + 3 * s ** 2)
        last = Math.min(1, Math.max(last, h))
        return last
    })
    return { times, values }
}

// Keyframes for a track that shows whole steps, such as the count drum. Each step holds until
// the value reaches the next one, so the drum shows one number at a time and never two halves.
// A plan holds a few dozen linear pieces, so the crossings come from those pieces.
function stepKeys(next, frame, steps) {
    const { times, values } = next
    const total = times[times.length - 1]
    let n = Math.floor(values[0] * steps + 1e-6)
    if (!total) return [frame(n / steps), frame(n / steps)]
    const keys = [{ ...frame(n / steps), offset: 0, easing: 'step-end' }]
    for (let i = 1; i < values.length; i++) {
        const [v0, v1] = [values[i - 1], values[i]]
        while (v1 > v0 && (n + 1) / steps <= v1 + 1e-9) {
            n += 1
            // The slack on v1 can put a crossing a hair past the piece. The clamp keeps the
            // offsets in order, which animate() requires.
            const k = Math.min(1, Math.max(0, (n / steps - v0) / (v1 - v0)))
            const t = times[i - 1] + k * (times[i] - times[i - 1])
            keys.push({ ...frame(n / steps), offset: Math.min(1, t / total), easing: 'step-end' })
        }
    }
    keys.push({ ...frame(n / steps), offset: 1 })
    return keys
}

// Reads the plan that the art's own CSS animation runs before this bundle loads, from its
// keyframes. Those keyframes are linear, as a plan's are. A busy main thread on a slow phone
// can leave the dawn waiting to start when the meter takes over. The plan then starts now, so
// the meter still sets off at the dawn's speed and not from rest.
function cssPlan(probe) {
    const css = probe?.getAnimations().find((a) => a.animationName === 'ga-dawn-lit')
    const timing = css?.effect?.getTiming()
    if (!css || !timing?.duration) return null
    const seconds = timing.duration / 1000
    const frames = css.effect.getKeyframes()
    return {
        start: css.startTime === null ? performance.now() : css.startTime + (timing.delay ?? 0),
        times: frames.map((f) => f.computedOffset * seconds),
        values: frames.map((f) => Number(f.opacity)),
    }
}

/**
 * @param {{ el: Element, frame: (p: number) => Keyframe, steps?: number }[]} tracks Each element and
 *   its look at share p. A track with steps shows only whole steps of 1 / steps.
 * @param {Element | null} probe The element whose dawn animation index.html starts.
 */
export function createGateMeter(tracks, probe = null) {
    const live = tracks.filter((track) => track.el)
    let plan = cssPlan(probe) ?? { start: 0, times: [0], values: [0] }
    let running = []
    let done = false

    // The time now, on the document timeline's clock. The timeline itself holds the time of the
    // last frame, which a long task leaves far behind: a plan made late in a long task then
    // started in the past, and the run to 1 was over before its first frame. A plan that starts
    // now lies a little ahead of the timeline, and fills backwards until the timeline gets there.
    const now = () => performance.now()

    // Starts every track on the same plan, then drops the old animations in the same task, so
    // no frame shows the base style between them. The first plan also drops the dawn: Chrome
    // keeps a script animation off the compositor while a CSS animation runs on the same
    // property of the same element, and the meter then froze in every long task.
    const play = (next) => {
        const duration = next.times[next.times.length - 1] * 1000
        const old = running
        running = live.map(({ el, frame, steps }) => {
            const keys = steps ? stepKeys(next, frame, steps) : next.values.map((value, i) => ({ ...frame(value), offset: duration ? (next.times[i] * 1000) / duration : 1 }))
            const animation = el.animate(keys.length > 1 ? keys : [keys[0], keys[0]], { duration: Math.max(1, duration), fill: 'both' })
            animation.startTime = next.start
            return animation
        })
        old.forEach((animation) => animation.cancel())
        if (!old.length) live.forEach(({ el }) => el.getAnimations().forEach((a) => a.animationName?.startsWith('ga-dawn') && a.cancel()))
        plan = next
    }

    return {
        // The value the meter shows now, 0 to 1.
        shown: () => sample(plan, now()).value,
        // Plans from the value shown now toward the real share.
        update(real) {
            if (done) return
            const time = now()
            const { value, speed, goal } = sample(plan, time)
            if (!duration('reveal')) {
                play({ start: time, times: [0], values: [Math.max(value, Math.min(CAP, real))] })
                return
            }
            play({ start: time, ...follow(value, speed, goal, real) })
        },
        // Runs to 1 and resolves when the meter shows it. Instant when nothing shows yet, as on a
        // second greeting.
        finish({ instant = false } = {}) {
            done = true
            const run = () => {
                const time = now()
                const { value, speed } = sample(plan, time)
                play({ start: time, ...(instant ? { times: [0], values: [1] } : finishCurve(value, speed)) })
                return Promise.all(running.map((animation) => animation.finished.catch(() => {}))).then(() => {})
            }
            if (instant) return run()
            // The run to 1 starts in a frame callback, so the frame that follows hands it to the
            // compositor. New animations reach the compositor only with a frame, so a long task
            // between the call and the next frame kept the run off the screen until it was
            // over, and the meter jumped to 1. A hidden tab has no frames, so a timer stands in.
            return new Promise((resolve) => {
                let started = false
                const go = () => {
                    if (started) return
                    started = true
                    run().then(resolve)
                }
                requestAnimationFrame(go)
                setTimeout(go, FRAME_WAIT_MS)
            })
        },
        stop() {
            done = true
        },
    }
}
