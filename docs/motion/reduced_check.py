"""Check computed reduced-motion states and keep the results beside the recording."""
from pathlib import Path
from sys import argv
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome')
    ctx=browser.new_context(reduced_motion='reduce',viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    p=ctx.new_page()
    p.goto(argv[1])
    p.locator('.gate-enter:enabled').wait_for(timeout=90000)
    p.locator('.gate-lantern').tap()
    motion=p.evaluate("""() => ({
        systemPreference:matchMedia('(prefers-reduced-motion: reduce)').matches,
        feedback:getComputedStyle(document.documentElement).getPropertyValue('--feedback'),
        swing:getComputedStyle(document.querySelector('.ga-nudge')).transform,
        running:document.querySelector('.ga-nudge').getAnimations().filter(a=>a.playState==='running').length
    })""")
    assert motion==dict(systemPreference=True,feedback='0s',swing='none',running=0),motion
    p.locator('.gate-enter').tap()
    p.wait_for_selector('.gate',state='detached')
    p.keyboard.press('5')
    p.locator('.contact a.text-link').first.wait_for(state='visible')
    check=p.evaluate("""() => ({
        nav:getComputedStyle(document.querySelector('.nav-strip')).transitionDuration,
        contact:Math.round(document.querySelector('.contact').getBoundingClientRect().top),
        opacity:getComputedStyle(document.querySelector('.contact')).opacity
    })""")
    assert check['contact']==0 and float(check['opacity'])==1,check
    assert all(x.strip()=='0s' for x in check['nav'].split(',')),check
    p.goto(argv[1]+'/404.html')
    static=p.locator('.action').evaluate('e=>getComputedStyle(e).transitionDuration')
    assert static=='0s'
    p.emulate_media(reduced_motion='no-preference')
    restored=p.locator('.action').evaluate('e=>getComputedStyle(e).transitionDuration')
    assert restored=='0.12s'
    browser.close()
(Path(__file__).parent/'reduced-motion.md').write_text('# Reduced motion\n\nChrome emulated a touch phone at 390 × 844 with the system preference enabled before loading. Tapping the lantern produced zero rotational animations and its computed transform stayed `none`. The gate activated, the nav used a zero-second transition and section five reached the viewport origin with full opacity. The standalone 404 link computed a zero-second transition. Switching the preference back restored its 120 ms feedback without a reload. [Recording](reduced.mp4)\n',encoding='utf8')
