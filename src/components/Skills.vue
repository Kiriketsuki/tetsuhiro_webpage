<template>
    <div class="stop" :data-side="sideOf('skills')">
        <article class="frame frame-violet flex w-full max-w-[24rem] flex-col gap-5 p-6 sm:p-8">
            <span class="frame-legend">04 / out to the telescope</span>
            <h2 class="font-slab text-[clamp(2.25rem,4vw,3.25rem)] leading-none text-text-strong">
                Star chart
            </h2>
            <p class="hidden font-body text-sm text-text-body sm:block sm:text-[0.95rem]">
                What I reach for as of November 2026. Mostly web and 3D, with Python and Go
                behind them, from the database to the agents.
            </p>
            <!-- A phone keeps the card short, so the telescope above it stays in view. -->
            <p class="font-body text-sm text-text-body sm:hidden">
                {{ skills.length }} skills in {{ branches.length }} groups, from the web to the agents,
                each one a star in the sky.
            </p>
            <dl class="rows hidden text-sm sm:grid">
                <template v-for="branch in branches" :key="branch.id">
                    <dt class="branch" :style="{ '--branch': `var(--color-${branch.color})` }">
                        {{ branch.label }}
                    </dt>
                    <dd>{{ names(branch.id) }}</dd>
                </template>
            </dl>
            <router-link v-slot="{ href, navigate }" to="/skills" custom>
                <a :href="href" class="action stellar" @click="launch($event, navigate)">
                    <span class="stellar-text">Plot my stellar skills</span>
                    <span v-for="n in 5" :key="n" class="twinkle" aria-hidden="true"><span class="ki ki-star" aria-hidden="true"></span></span>
                </a>
            </router-link>
        </article>
    </div>
</template>

<script setup>
import { duration } from '../motion.js'
import { branches, skills } from '../data/skills.js'
import { sideOf, useWaypoints } from '../composables/useWaypoints.js'

const { reducedMotion } = useWaypoints()

// A press throws a little star dust in the constellation colours, then opens the sky once
// the dust has flown. Reduced motion and a new-tab click go straight through.
const DUST = ['--color-teal', '--color-violet', '--color-amber', '--color-rose', '--color-moss', '--color-sand']


function launch(e, navigate) {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return
    e.preventDefault()
    if (reducedMotion.value) {
        navigate()
        return
    }
    const link = e.currentTarget
    const box = link.getBoundingClientRect()
    const x = e.clientX ? e.clientX - box.left : box.width / 2
    const y = e.clientY ? e.clientY - box.top : box.height / 2
    DUST.concat(DUST, DUST).forEach((color, i) => {
        const angle = (i / 18) * Math.PI * 2
        const reach = 26 + (i % 3) * 12
        const mote = document.createElement('span')
        mote.className = 'dust'
        mote.setAttribute('aria-hidden', 'true')
        mote.style.cssText = `left:${x}px;top:${y}px;--c:var(${color});--dx:${Math.cos(angle) * reach}px;--dy:${Math.sin(angle) * reach}px`
        mote.addEventListener('animationend', () => mote.remove())
        link.append(mote)
    })
    setTimeout(navigate, duration('exit') * 1000)
}

const names = (id) =>
    skills
        .filter((skill) => skill.branch === id)
        .map((skill) => skill.name)
        .join(', ')
</script>

<style scoped>
/*
 * The link to the skill sky has a little sparkle: small stars in the constellation colours
 * twinkle around it, and a hover or a focus makes them glint. Reduced motion keeps them still.
 */
.stellar {
    position: relative;
}

.stellar-text {
    text-shadow: 0 0 0.6rem rgb(251 177 60 / 0.45);
}

.twinkle {
    position: absolute;
    color: var(--star);
    font-size: 0.85rem;
    line-height: 1;
    text-shadow: 0 0 0.5rem var(--star), 0 0 0.15rem #fff;
    pointer-events: none;
    animation: twinkle var(--twinkle) var(--ease-cycle) infinite;
}

.twinkle:nth-of-type(2) {
    --star: var(--color-violet);
    top: -0.75rem;
    left: -0.8rem;
}

.twinkle:nth-of-type(3) {
    --star: var(--color-amber);
    top: -0.95rem;
    right: 2.4rem;
    font-size: 0.6rem;
    animation-delay: var(--phaseA);
}

.twinkle:nth-of-type(4) {
    --star: var(--color-teal);
    right: -1.2rem;
    bottom: 0;
    font-size: 0.7rem;
    animation-delay: var(--phaseB);
}

.twinkle:nth-of-type(5) {
    --star: var(--color-rose);
    top: -0.65rem;
    left: 42%;
    font-size: 0.5rem;
    animation-delay: var(--phaseC);
}

.twinkle:nth-of-type(6) {
    --star: var(--color-sand);
    bottom: -0.55rem;
    left: 28%;
    font-size: 0.45rem;
    animation-delay: var(--phaseD);
}

@keyframes twinkle {
    0%,
    100% {
        opacity: 0.25;
        transform: scale(0.6) rotate(0deg);
    }
    50% {
        opacity: 1;
        transform: scale(1.1) rotate(45deg);
    }
}

.stellar:hover .twinkle,
.stellar:focus-visible .twinkle {
    animation-duration: var(--glint);
}

.stellar :deep(.dust) {
    position: absolute;
    width: 5px;
    height: 5px;
    margin: -2.5px 0 0 -2.5px;
    border-radius: 50%;
    background: var(--c);
    box-shadow: 0 0 8px var(--c), 0 0 2px #fff;
    pointer-events: none;
    animation: dust var(--scene) var(--ease-fade) forwards;
}

@keyframes dust {
    to {
        opacity: 0;
        transform: translate(var(--dx), var(--dy)) scale(0.3);
    }
}

@media (prefers-reduced-motion: reduce) {
    .twinkle {
        opacity: 0.8;
        animation: none;
    }
}

/* A coloured tick at the start of each branch row. */
.branch {
    border-left: 3px solid var(--branch);
    padding-left: 0.6rem;
}
</style>
