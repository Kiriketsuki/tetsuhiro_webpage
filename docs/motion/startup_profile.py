"""Attribute candidate startup long frames with Chromium's Long Animation Frames API."""
from collections import Counter
from pathlib import Path
from sys import argv
from playwright.sync_api import sync_playwright

totals=Counter()
frames=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome')
    ctx=browser.new_context(viewport={'width':390,'height':844})
    ctx.add_init_script("""window.loaf=[]; new PerformanceObserver(list => {
        for(const f of list.getEntries()) loaf.push({duration:f.duration,scripts:f.scripts.map(s=>[s.sourceURL.split('/').pop(),s.invoker,s.duration]),render:f.renderStart>0?f.startTime+f.duration-f.renderStart:0})
    }).observe({type:'long-animation-frame'})""")
    p=ctx.new_page()
    ctx.new_cdp_session(p).send('Emulation.setCPUThrottlingRate',{'rate':4})
    for i in range(10):
        p.goto(argv[1])
        p.locator('.gate-enter:enabled').wait_for(timeout=90000)
        frames.extend(p.evaluate('loaf'))
    browser.close()
for f in frames:
    totals['Rendering phase']+=f['render']
    for source,invoker,dur in f['scripts']:
        totals[(source or '(unattributed script)')+' · '+invoker]+=dur
out=Path(__file__).parent
(out/'startup-profile.md').write_text('# Throttled startup\n\nTen candidate gate loads at 390 × 844 and 4× CPU slowdown. Chrome reported '+str(len(frames))+' long animation frames. The table sums the rendering phase and the longest attributed script categories across those frames. Script entries are individually attributed above the browser reporting threshold. Rendering and script time can overlap.\n\n| Source and invoker | Cumulative ms |\n| --- | --- |\n'+'\n'.join(f'| {k} | {v:.0f} |' for k,v in totals.most_common(12))+'\n',encoding='utf8')
