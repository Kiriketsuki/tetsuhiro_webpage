"""Run serial input trials against two production URLs. Requires Playwright and Chrome."""
from pathlib import Path
from statistics import median, quantiles
from sys import argv
from playwright.sync_api import sync_playwright

out = Path(__file__).parent
# Arm before sending input. Read the actual target style or scroll offset on the next frames.
arm = """({selector, event, field, target, quiet}) => {
    const el = document.querySelector(selector)
    const view = target ? document.querySelector(target) : el
    const read = () => field === 'scroll' ? scrollY : field === 'text' ? view.textContent : getComputedStyle(view)[field]
    const initial = read()
    window.trial = new Promise(resolve => document.addEventListener(event, e => {
        const start = e.timeStamp
        let first, last = start, previous = initial, frames = 0, frameStart
        const tick = () => {
            const t = performance.now()
            frameStart ??= t
            frames++
            const value = read()
            if (value !== previous) { first ??= t; last = t; previous = value }
            if ((first && t-last > quiet) || t-start > 4000) {
                resolve([first ? first-start : null, first ? last-start : null, 1000*(frames-1)/(t-frameStart)])
            } else requestAnimationFrame(tick)
        }
        requestAnimationFrame(tick)
    }, {once:true,capture:true}))
}"""

def fmt(nums):
    nums = [x for x in nums if x is not None]
    if not nums:
        return 'No change'
    q = quantiles(nums,n=4,method='inclusive')
    return f'{median(nums):.1f} [{q[0]:.1f}–{q[2]:.1f}]'

table = [['Build','Viewport','Input and observed property','Responses / 10','First change, ms','Last change, ms','Frame callbacks/s'],['---']*7]
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')
    for label,url in zip(['Baseline','Candidate'],argv[1:3]):
        for phone in [False,True]:
            ctx=browser.new_context(viewport={'width':390 if phone else 1280,'height':844 if phone else 800})
            page=ctx.new_page()
            page.set_default_timeout(12000)
            cdp=ctx.new_cdp_session(page)
            cdp.send('Emulation.setCPUThrottlingRate',{'rate':4 if phone else 1})
            def collect(name,selector,event,field,prepare,act,target=None,quiet=140):
                runs=[]
                for i in range(10):
                    prepare()
                    page.evaluate(arm,dict(selector=selector,event=event,field=field,target=target,quiet=quiet))
                    act()
                    runs.append(page.evaluate("Promise.race([window.trial,new Promise((_,reject)=>setTimeout(()=>reject(Error('input event missing')),6000))])"))
                table.append([label,'Phone 4×' if phone else 'Desktop',name,str(sum(x[0] is not None for x in runs)),*[fmt(s) for s in zip(*runs)]])
                print(table[-1],flush=True)
                (out/'input-trials.md').write_text('# Browser input trials\n\nTen trusted inputs per row. Chrome samples the indicated style, text or scroll offset at animation frames from the event timestamp. Last change precedes a quiet observation window. Frame callbacks approximate main-thread cadence. Phone denotes a 390 × 844 viewport with 4× CPU slowdown and the same input device. Values show median [Q1–Q3].\n\n'+'\n'.join('| '+' | '.join(row)+' |' for row in table)+'\n',encoding='utf8')
            page.goto(url+'/missing-motion-study')
            link=page.locator('.action').first
            reset=lambda: (page.mouse.move(2,2),page.wait_for_timeout(250))
            collect('404 return link hover / color','.action','pointerover','color',reset,link.hover)
            nav='.nav-item:nth-child(1)'
            item=page.locator(nav).first
            collect('Nav focus / label',nav,'focus','text',lambda:(page.evaluate('document.activeElement.blur()'),page.wait_for_timeout(650)),item.focus,nav+' .word',250)
            page.goto(url+'/projects?list')
            page.locator('.wall-page').wait_for(state='attached',timeout=45000)
            row=page.locator('.index-row.linked').first
            collect('Project row hover / background','.index-row.linked','pointerover','backgroundColor',reset,row.hover)
            page.goto(url)
            page.locator('.gate-enter:enabled').wait_for(timeout=90000)
            # Space activates the lantern without first triggering hover.
            page.evaluate("document.querySelector('.gate-lantern').focus()")
            collect('Lantern activation / rotation','.gate-lantern','click','transform',lambda:page.wait_for_timeout(80),lambda:page.keyboard.press('Space'),'.ga-nudge',150)
            page.locator('.gate-enter').click()
            page.wait_for_timeout(2600)
            def reset_scroll():
                page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
                page.wait_for_timeout(700)
            collect('Navigation to contact / scroll','body','keydown','scroll',reset_scroll,lambda:page.keyboard.press('5'),quiet=220)
            ctx.close()
    browser.close()
