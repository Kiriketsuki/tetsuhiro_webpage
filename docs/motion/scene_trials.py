"""Serial Chromium trials for scene, loading, error, and action feedback."""
import json
from pathlib import Path
from statistics import median, quantiles
from sys import argv
from playwright.sync_api import sync_playwright

out = Path(__file__).parent
# Count distinct animation timeline timestamps at which WebGL submitted indexed geometry.
probe = """(() => {
    window.drawTimes = []
    const proto = WebGL2RenderingContext.prototype
    const draw = proto.drawElements
    proto.drawElements = function(...args) {
        const t = document.timeline.currentTime
        if (t !== drawTimes.at(-1)) drawTimes.push(t)
        return draw.apply(this,args)
    }
    window.tasks = []
    new PerformanceObserver(l => tasks.push(...l.getEntries().map(x => x.duration))).observe({type:'longtask'})
})()"""
sample = """async ([action, read, until, max]) => {
    const fn = s => Function('return (' + s + ')')()
    const value = fn(read), ready = fn(until)
    const initial = value()
    const taskIndex = tasks.length, drawIndex = drawTimes.length, start = performance.now()
    fn(action)()
    let first = null
    while(performance.now()-start < max) {
        await new Promise(requestAnimationFrame)
        const t = performance.now()
        if (first === null && value() !== initial) first = t-start
        if (ready()) {
            const frames = drawTimes.slice(drawIndex)
            return [first, t-start, frames.length>1 ? (frames.length-1)*1000/(frames.at(-1)-frames[0]) : null,tasks.length-taskIndex]
        }
    }
    throw Error('Timed out waiting for '+until)
}"""
def stats(values):
    values=[v for v in values if v is not None]
    if not values:return '—'
    if len(values)==1:return str(round(values[0],1))
    a,b,c=quantiles(values,n=4,method='inclusive')
    return f'{median(values):.1f} [{a:.1f}–{c:.1f}]'

rows=[]
def save():
    table=[['Build','Condition','Interaction','Trials','First change ms','Destination ms','WebGL draw frames/s','Long tasks'],['---']*8]
    for build,condition,name,runs in rows:
        table.append([build,condition,name,str(len(runs)),*[stats(a) for a in zip(*runs)]])
    (out/'scene-trials.md').write_text('# Scene and state trials\n\nEach interaction uses the live Vue handlers or browser navigation. Timings start at activation and end at the named observed state. WebGL cadence counts distinct document timeline frames submitting indexed geometry within that interval. Short intervals may contain fewer than two draws. Values show median [Q1–Q3]. Loading tests use sequential warm-cache reloads. The error test aborts the scene chunk.\n\n'+'\n'.join('| '+' | '.join(row)+' |' for row in table)+'\n',encoding='utf8')

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome')
    for label,url in zip(['Baseline','Candidate'],argv[1:3]):
        for phone in [False,True]:
            condition='Phone 4×' if phone else 'Desktop'
            ctx=browser.new_context(viewport={'width':390 if phone else 1280,'height':844 if phone else 800})
            ctx.add_init_script(probe)
            p=ctx.new_page()
            p.set_default_timeout(45000)
            ctx.new_cdp_session(p).send('Emulation.setCPUThrottlingRate',{'rate':4 if phone else 1})
            def collect(name,run):
                res=[]
                for i in range(10):res.append(run(i))
                rows.append((label,condition,name,res))
                save()
                print(label,condition,name,flush=True)
            def gate(i):
                p.goto(url,wait_until='commit')
                p.wait_for_function("document.querySelector('.gate-enter:enabled')")
                return p.evaluate("""() => [performance.getEntriesByName('first-contentful-paint')[0]?.startTime,performance.now(),drawTimes.length>1 ? (drawTimes.length-1)*1000/(drawTimes.at(-1)-drawTimes[0]) : null,tasks.length]""")
            collect('Load to enabled gate',gate)
            def enter(i):
                if i:
                    p.locator('[aria-label="Back to the lantern"]').evaluate('e=>e.click()')
                    p.wait_for_selector('.gate-enter:enabled')
                return p.evaluate(sample,["()=>document.querySelector('.gate-enter').click()","()=>getComputedStyle(document.querySelector('.gate') || document.body).opacity","()=>!document.querySelector('.gate')",6000])
            collect('Enter to gate removed',enter)
            def scroll(i):
                selector = '.welcome' if i%2 else '.contact'
                index = 0 if i%2 else 4
                return p.evaluate(sample,[f"()=>document.querySelectorAll('.nav-item')[{index}].click()",
                    "()=>scrollY",f"()=>Math.abs(document.querySelector('{selector}').getBoundingClientRect().top)<2 && Number(getComputedStyle(document.querySelector('{selector}')).opacity)>.99",15000])
            collect('Nav to settled section during scroll',scroll)
            p.goto(url+'/projects')
            arrow=p.locator('.wall-index a').last
            arrow.wait_for(state='attached')
            def wall(i):
                if i:
                    p.go_back()
                    arrow.wait_for(state='attached')
                return p.evaluate(sample,["()=>Array.from(document.querySelectorAll('.wall-index a')).at(-1).click()","()=>location.search","()=>!!document.querySelector('.index-row')",5000])
            collect('Canvas list link to project rows',wall)
            p.goto(url+'/skills')
            p.locator('.sky-overlay:not([hidden])').wait_for(state='visible')
            def sky(i):
                p.evaluate("document.querySelector('.sky-close')?.click()")
                return p.evaluate(sample,[f"()=>document.querySelectorAll('.sky-name')[{i}].click()","()=>document.querySelector('.sky-card').hidden","()=>!document.querySelector('.sky-card').hidden && !document.querySelector('.sky-card').getAnimations().some(a=>a.playState==='running')",5000])
            collect('Constellation star to settled card',sky)
            p.route('**/assets/scene-*.js',lambda route:route.abort())
            collect('Scene error to enabled gate',gate)
            assert p.locator('.has-error').count()
            ctx.close()
    browser.close()
