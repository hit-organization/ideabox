import os,sys,asyncio
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ibtest as xfertest
from playwright.async_api import async_playwright
MOCK=xfertest.MOCK
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();errs=[]
    ctx=await b.new_context(**p.devices['iPhone 13'])
    async def route_fb(route):
      await asyncio.sleep(.8);await route.fulfill(path=MOCK+route.request.url.split('/')[-1],content_type='text/javascript')
    await ctx.route('https://www.gstatic.com/firebasejs/**',route_fb)
    await ctx.route('**/config.js',lambda r:r.fulfill(body="window.IB_FB={apiKey:'test',projectId:'test'};",content_type='text/javascript'))
    pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto('http://localhost:8765/index.html');await pg.click('.gate.way .sub',timeout=15000);await pg.wait_for_selector('.gate input',timeout=15000)
    await pg.fill('.gate input',xfertest.WORD)
    # 「入る」を押して、すぐに同じ場所と保管庫の札をタップ（連打のまね）
    bb=await pg.locator('.gate button').bounding_box()
    await pg.click('.gate button')
    for k in range(4):
      await pg.wait_for_timeout(180);await pg.mouse.click(bb['x']+20,bb['y']+bb['height']/2)
    await pg.wait_for_timeout(300)
    vb=await pg.evaluate("(()=>{const r=document.querySelector('.fbtn[data-room=vault]').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()")
    await pg.mouse.click(*vb);await pg.wait_for_timeout(900)
    print('after rapid taps hash:',repr(await pg.evaluate('location.hash')))
    # 少し待ってから押すと、ちゃんと保管庫へ行く
    await pg.wait_for_timeout(600);await pg.mouse.click(*vb);await pg.wait_for_timeout(900)
    print('normal tap hash:',repr(await pg.evaluate('location.hash')))
    await pg.reload();await pg.wait_for_timeout(1500)
    print('after reload hash:',repr(await pg.evaluate('location.hash')),'vault on:',await pg.evaluate("document.querySelector('#vault').classList.contains('on')"))
    pg2=await ctx.new_page();await pg2.goto('http://localhost:8765/index.html#club');await pg2.wait_for_timeout(1500)
    print('direct #club link -> club on:',await pg2.evaluate("document.querySelector('#club').classList.contains('on')"))
    print('ERRORS',errs);await b.close()
asyncio.run(main())
