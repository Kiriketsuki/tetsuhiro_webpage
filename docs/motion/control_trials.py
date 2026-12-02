"""Measure pointer press and keyboard activation on the icon and contact controls."""
from pathlib import Path
from statistics import median, quantiles
from sys import argv
from playwright.sync_api import sync_playwright

def describe(series):
    values=[x for x in series if x is not None]
    if len(values)<2: return 'No visual change'
    q=quantiles(values,n=4,method='inclusive')
    return f'{median(values):.1f} [{q[0]:.1f}–{q[2]:.1f}]'

arm="""([selector,subject,event,prop]) => {
    const control=document.querySelector(selector), el=document.querySelector(subject)
    const read=()=>getComputedStyle(el)[prop]
    const initial=read()
    window.result=new Promise(resolve=>control.addEventListener(event,e=>{
        let first=null,last=null
        const start=e.timeStamp
        function tick() {
            const t=performance.now()-start
            if(first===null && read()!==initial) first=t
            if(first!==null && el.getAnimations().length===0) return resolve([first,t])
            if(t>450) return resolve([first,last])
            requestAnimationFrame(tick)
        }
        requestAnimationFrame(tick)
    },{once:true}))
}"""
table=[['Build','Viewport','Interaction','First change ms','Settled ms'],['---']*5]
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome')
    for name,url in zip(['Baseline','Candidate'],argv[1:3]):
        for phone in [False,True]:
            ctx=browser.new_context(viewport={'width':390 if phone else 1280,'height':844 if phone else 800})
            p=ctx.new_page()
            ctx.new_cdp_session(p).send('Emulation.setCPUThrottlingRate',{'rate':4 if phone else 1})
            p.goto(url+'/missing-motion-study')
            nav='button[aria-label="Back to the lantern"]'
            icon=nav+' .ki'
            ctl=p.locator(nav)
            for press in [False,True]:
                runs=[]
                for i in range(10):
                    p.mouse.move(2,2)
                    if press:ctl.hover()
                    p.wait_for_timeout(250)
                    p.evaluate(arm,[nav,icon,'pointerdown' if press else 'pointerover','transform'])
                    if press:p.mouse.down()
                    else:ctl.hover()
                    runs.append(p.evaluate('window.result'))
                    if press:
                        p.mouse.move(2,2)
                        p.mouse.up()
                table.append([name,'Phone 4×' if phone else 'Desktop','Icon press' if press else 'Icon hover',*[describe(col) for col in zip(*runs)]])
            p.goto(url)
            p.locator('.gate-enter:enabled').wait_for(timeout=90000)
            p.locator('.gate-enter').click()
            p.wait_for_timeout(2300)
            p.keyboard.press('5')
            target='.contact a.text-link'
            p.locator(target).first.wait_for(timeout=30000)
            runs=[]
            for i in range(10):
                p.mouse.move(2,2)
                p.wait_for_timeout(250)
                p.evaluate(arm,[target,target,'pointerover','borderBottomColor'])
                p.locator(target).first.hover()
                runs.append(p.evaluate('window.result'))
            table.append([name,'Phone 4×' if phone else 'Desktop','Contact link hover',*[describe(col) for col in zip(*runs)]])
            p.goto(url+'/projects')
            p.locator('.wall-index a').first.wait_for(state='attached')
            for link, destination, title in [
                ('.wall-index li:last-child a[href*="?list"]','.list-sheet','Wall list sheet'),
                ('.wall-index a[href="/projects/aerie"]','.case','Project case folder')]:
                runs=[]
                for i in range(10):
                    runs.append(p.evaluate("""async ([link,dest]) => {
                        const start=performance.now()
                        document.querySelector(link).click()
                        let first
                        while(performance.now()-start<5000) {
                            await new Promise(requestAnimationFrame)
                            const el=document.querySelector(dest)
                            if(!el) continue
                            first ??= performance.now()-start
                            if(!el.getAnimations({subtree:true}).some(a=>a.playState==='running' && a.effect.getTiming().iterations!==Infinity))
                                return [first,performance.now()-start]
                        }
                        throw Error('Route animation did not settle: '+dest)
                    }""",[link,destination]))
                    p.go_back()
                    p.locator(destination).wait_for(state='detached')
                table.append([name,'Phone 4×' if phone else 'Desktop',title,*[describe(col) for col in zip(*runs)]])
            p.goto(url+'/skills')
            p.locator('.sky-overlay:not([hidden])').wait_for(state='visible')
            p.wait_for_timeout(1600)
            runs=[]
            for i in range(10):
                runs.append(p.evaluate("""async i => {
                    document.querySelector('.sky-close')?.click()
                    await new Promise(requestAnimationFrame)
                    const start=performance.now()
                    document.querySelectorAll('.sky-name')[i].click()
                    const card=document.querySelector('.sky-card')
                    await new Promise(requestAnimationFrame)
                    const first=performance.now()-start
                    if(!card.checkVisibility()) throw Error('Card obscured')
                    await Promise.all(card.getAnimations().map(a=>a.finished))
                    return [first,performance.now()-start]
                }""",i))
            table.append([name,'Phone 4×' if phone else 'Desktop','Visible constellation card',*[describe(col) for col in zip(*runs)]])
            runs=[]
            for i in range(10):
                runs.append(p.evaluate("""async i => {
                    const names=document.querySelectorAll('.sky-name'), pad=document.querySelector('.explore-pad')
                    names[i%2 ? 0 : names.length-1].click()
                    await new Promise(r=>setTimeout(r,70))
                    const drag=(type,x)=>pad.dispatchEvent(new PointerEvent(type,{pointerId:7,pointerType:'touch',clientX:x,clientY:300,bubbles:true}))
                    const start=performance.now(), el=names[0]
                    let prev=el.style.transform, first=null, last=start
                    drag('pointerdown',100)
                    drag('pointermove',140)
                    drag('pointerup',140)
                    while(performance.now()-start<1500) {
                        await new Promise(requestAnimationFrame)
                        const now=performance.now()
                        if(el.style.transform!==prev){first??=now;last=now;prev=el.style.transform}
                        if(first && now-last>150) break
                    }
                    return [first===null?null:first-start,first===null?null:last-start]
                }""",i))
            table.append([name,'Phone 4×' if phone else 'Desktop','Drag interrupts star flight',*[describe(col) for col in zip(*runs)]])
            ctx.close()
    browser.close()
(Path(__file__).parent/'controls.md').write_text('# Control feedback\n\nTen trials per row. The wall and case rows activate the live route link and sample the first mounted frame and the end of its entrance animations. First sampled transform or border color change and first frame with no active transition, measured from the event timestamp. Values show median [Q1–Q3]. Chrome used the same pointer in both viewports. The baseline icon had no transform feedback.\n\n'+'\n'.join('| '+' | '.join(row)+' |' for row in table)+'\n',encoding='utf8')
