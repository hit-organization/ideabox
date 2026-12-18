import os,sys,asyncio
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ibtest as xfertest
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();errs=[];ctx=await b.new_context(viewport={'width':390,'height':844})
    await ctx.route('**/config.js',lambda r:r.fulfill(body='window.IB_FB=null;',content_type='text/javascript'))
    pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto('http://localhost:8765/index.html#arcade');await pg.wait_for_timeout(1200)
    for k in range(1): await pg.keyboard.press('ArrowRight');await pg.wait_for_timeout(700)
    await pg.screenshot(path=xfertest.OUT+'/chio2_cab.png')
    await pg.click('#aplay');await pg.wait_for_timeout(7000)
    fr=pg.frames[1]
    vis=await fr.evaluate("[...document.querySelectorAll('button,a,[role=button]')].filter(b=>/開発用/.test(b.textContent)&&b.offsetParent!==null).length")
    allb=await fr.evaluate("[...document.querySelectorAll('button')].filter(b=>b.offsetParent!==null).map(b=>b.textContent.trim()).slice(0,30)")
    print('dev buttons visible:',vis);print('buttons:',allb)
    print('credits button visible:',await pg.evaluate("!document.querySelector('.gcred').hidden"))
    await pg.screenshot(path=xfertest.OUT+'/chio2_game.png')
    async with ctx.expect_page() as np:
      await pg.click('.gcred')
    cp=await np.value;await cp.wait_for_load_state();await cp.screenshot(path=xfertest.OUT+'/chio2_cred.png',full_page=False)
    print('credits title:',await cp.title())
    print('ERRORS',errs);await b.close()
asyncio.run(main())
