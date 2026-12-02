"""Compare two production builds serially. Supply baseline and candidate URLs as arguments."""
from pathlib import Path
from statistics import median, quantiles
import sys
from playwright.sync_api import sync_playwright

out = Path(__file__).parent
sample = """async () => {
    const nav = document.querySelector('.nav-strip')
    nav.classList.remove('shown')
    await Promise.all(nav.getAnimations().map(a => a.finished.catch(() => {})))
    await new Promise(requestAnimationFrame)
    const start = performance.now()
    const frames = []
    let first
    nav.classList.add('shown')
    while (performance.now() - start < 5000) {
        await new Promise(requestAnimationFrame)
        const time = performance.now() - start
        const opacity = Number(getComputedStyle(nav).opacity)
        frames.push(time)
        if (opacity > 0 && first == null) first = time
        if (opacity === 1) return [first, time, (frames.length - 1) * 1000 / (time - frames[0])]
    }
    throw Error('Navigation did not settle')
}"""

def summary(values):
    q = quantiles(values, n=4, method='inclusive')
    return f'{median(values):.1f} [{q[0]:.1f}–{q[2]:.1f}]'

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')
    rows = []
    for label, url in zip(['Baseline', 'Candidate'], sys.argv[1:3]):
        for device, width, height, throttle in [('Desktop',1280,800,1), ('Phone',390,844,4)]:
            ctx = browser.new_context(viewport={'width':width,'height':height})
            p = ctx.new_page()
            cdp = ctx.new_cdp_session(p)
            cdp.send('Emulation.setCPUThrottlingRate', {'rate':throttle})
            p.goto(url+'/missing-motion-study')
            p.wait_for_selector('.nav-strip.shown')
            p.evaluate("""() => {
                window.cost = {long:0, shift:0}
                new PerformanceObserver(l => cost.long += l.getEntries().length).observe({type:'longtask'})
                new PerformanceObserver(l => cost.shift += l.getEntries().filter(e=>!e.hadRecentInput).reduce((s,e)=>s+e.value,0)).observe({type:'layout-shift'})
            }""")
            runs = [p.evaluate(sample) for _ in range(10)]
            cost = p.evaluate('window.cost')
            rows.append([label,device,str(throttle),*[summary(series) for series in zip(*runs)],str(cost['long']),str(round(cost['shift'],4))])
            ctx.close()
            print(rows[-1], flush=True)
    header = ['Build','Viewport','CPU slowdown','First change (ms)','Settled (ms)','Frame callbacks/s','Long tasks','Layout shift']
    table = [header,['---']*len(header),*rows]
    (out/'measurements.md').write_text('# Navigation strip reveal\n\nTen class-triggered reveals per condition on the live 404 route with the site canvas mounted. Timing begins at the class change. First change samples computed opacity each animation frame. Values give median [Q1–Q3]. Long tasks and layout shift cover each ten-run window including resets. Phone uses a viewport and CPU emulation.\n\n'+'\n'.join('| '+' | '.join(row)+' |' for row in table)+'\n',encoding='utf8')
    browser.close()
