"""Record the same keyboard sequence on both production builds and with reduced motion."""
from pathlib import Path
from sys import argv
from tempfile import TemporaryDirectory
from subprocess import run
from playwright.sync_api import sync_playwright

out=Path(__file__).parent
with sync_playwright() as pw, TemporaryDirectory() as tmp:
    browser=pw.chromium.launch(channel='chrome')
    for name,url,motion in [('before',argv[1],'no-preference'),('after',argv[2],'no-preference'),('reduced',argv[2],'reduce')]:
        ctx=browser.new_context(viewport={'width':1280,'height':800},reduced_motion=motion,record_video_dir=tmp,record_video_size={'width':960,'height':600})
        p=ctx.new_page()
        p.goto(url)
        p.locator('.gate-enter:enabled').wait_for(timeout=90000)
        assert p.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches") == (motion=='reduce')
        p.locator('.gate-lantern').focus()
        p.keyboard.press('Space')
        p.wait_for_timeout(1500)
        p.locator('.gate-enter').click()
        p.wait_for_timeout(2700)
        p.keyboard.press('5')
        p.wait_for_timeout(2700)
        contact=p.locator('.contact a.text-link').first
        contact.hover()
        p.wait_for_timeout(350)
        p.goto(url+'/projects')
        arrow=p.locator('.wall-index a').last
        arrow.wait_for(state='attached',timeout=45000)
        p.mouse.move(550,330)
        p.mouse.down()
        p.mouse.move(625,345,steps=12)
        p.mouse.up()
        p.keyboard.press('Tab')
        arrow.focus()
        p.wait_for_timeout(550)
        p.keyboard.press('Enter')
        row=p.locator('.list-sheet .index-row.linked').first
        row.hover(timeout=20000)
        p.wait_for_timeout(400)
        p.keyboard.press('Escape')
        case=p.locator('.wall-index a[href="/projects/aerie"]')
        case.focus()
        p.keyboard.press('Enter')
        p.locator('.case').wait_for(state='attached')
        p.wait_for_timeout(650)
        p.keyboard.press('Escape')
        p.goto(url+'/skills')
        star=p.locator('.sky-name').first
        p.locator('.sky-overlay:not([hidden])').wait_for(timeout=45000)
        p.wait_for_timeout(1500)
        star.evaluate('e=>e.click()')
        p.wait_for_timeout(1000)
        p.keyboard.press('Escape')
        p.goto(url+'/invalid-motion-study-page')
        p.locator('.action').hover()
        nav=p.locator('button[aria-label="Back to the lantern"]')
        nav.hover()
        p.mouse.down()
        p.wait_for_timeout(250)
        p.mouse.move(2,2)
        p.mouse.up()
        p.route('**/assets/scene-*.js',lambda route:route.abort())
        p.goto(url)
        p.locator('.has-error').wait_for()
        p.wait_for_timeout(1600)
        video=p.video
        ctx.close()
        run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(video.path()),'-an','-c:v','libx264','-threads','2','-crf','26','-movflags','+faststart',str(out/(name+'.mp4'))],check=True)
    browser.close()
