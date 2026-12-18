import asyncio,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ibtest as xfertest
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    c,pg,e=await xfertest.mk(b,'u1')
    await pg.add_init_script("localStorage.setItem('ideabox.shop',JSON.stringify({own:['th_xmas','fu_gramo','fu_fish','fu_neon'],eq:{theme:'th_xmas'},furn:['fu_gramo','fu_fish','fu_neon']}));window.__raf=0;const _r=requestAnimationFrame;window.requestAnimationFrame=f=>{window.__raf++;return _r(f)}")
    await xfertest.enter(pg);await pg.wait_for_timeout(3000)
    cdp=await c.new_cdp_session(pg);await cdp.send('Performance.enable')
    async def meas(tag,sec=4):
      r0=await pg.evaluate('__raf');m1={x['name']:x['value'] for x in (await cdp.send('Performance.getMetrics'))['metrics']};await pg.wait_for_timeout(sec*1000)
      m2={x['name']:x['value'] for x in (await cdp.send('Performance.getMetrics'))['metrics']};r1=await pg.evaluate('__raf')
      print(f"{tag:22s} CPU {100*(m2['TaskDuration']-m1['TaskDuration'])/sec:5.1f}%  style {round((m2['RecalcStyleCount']-m1['RecalcStyleCount'])/sec):4d}/s  rAF {round((r1-r0)/sec):3d}/s")
    await meas('home+xmas')
    await pg.wait_for_timeout(26000);await meas('home idle 30s')
    await pg.mouse.click(5,400)
    for h,t in [('vault','vault'),('club','club board'),('lab','lab')]:
      await pg.evaluate(f"location.hash='{h}'");await pg.wait_for_timeout(1500);await meas(t)
    await pg.evaluate("location.hash='club'");await pg.wait_for_timeout(800);await pg.click('#ctabs [data-t=m]');await pg.wait_for_timeout(1500);await meas('AI部員の部屋')
    await pg.evaluate("location.hash='arcade'");await pg.wait_for_timeout(1500);await meas('ゲーム広場')
    await pg.click('#aplay');await pg.wait_for_timeout(2500)
    fr=pg.frame_locator('#gview iframe');await fr.locator('#start').click();await pg.wait_for_timeout(800);await meas('ことばのかけら 実行中')
    await b.close()
asyncio.run(main())
