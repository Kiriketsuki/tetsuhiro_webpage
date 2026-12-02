const preference = globalThis.matchMedia?.('(prefers-reduced-motion: reduce)')
export const seconds = {
    feedback: 0.12, exit: 0.16, reveal: 0.24, scene: 0.42,
    title: 1.1, titleLead: 1.4, lantern: 1.2, gateExit: 2, gateFlight: 2.4,
    gateFade: 1, gateDelay: 0.9, artReveal: 0.5, artDelay: 0.6,
    glint: 0.9, twinkle: 2.6, shimmer: 4, drift: 60, orbit: 9,
    dawn: 24, flicker: 3.1, bloom: 1.5, fall: 3.6, nudge: 1.6,
    phaseA: -0.9, phaseB: -1.7, phaseC: -0.4, phaseD: -2.1, skyPhase: -2,
}
export const curves = {
    enter: 'cubic-bezier(0.2, 0.8, 0.2, 1)', fade: 'ease-out', standard: 'ease',
    cycle: 'ease-in-out', uniform: 'linear', bloom: 'cubic-bezier(0.35, 0, 0.6, 1)',
    fall: 'cubic-bezier(0.4, 0, 0.7, 1)', nudge: 'cubic-bezier(0.6, 0, 0.3, 1)',
}
export const duration = (role) => preference?.matches ? 0 : seconds[role]
export const ease = { reveal: 'power2.out', exit: 'power2.in', snap: 'power1.inOut' }

// Underdamped angular response to a push from rest. Frequency is in radians per second.
export const lanternSpring = { damping: 0.26, frequency: 15, amplitude: 7 }
export function lanternFrames(direction) {
    const { damping, frequency, amplitude } = lanternSpring
    return Array.from({ length: 37 }, (_, i) => {
        const time = seconds.lantern * i / 36
        const angle = i === 36 ? 0 : amplitude * Math.exp(-damping * frequency * time) *
            Math.sin(frequency * Math.sqrt(1 - damping ** 2) * time)
        return { transform: `rotate(${direction * angle}deg)` }
    })
}

// Time constant of the pointer follower and the raised pin on the evidence wall.
export const pointerResponse = 0.06
export const decelerate = t => 1 - (1 - t) ** 3
export const meterSpring = 2.4
