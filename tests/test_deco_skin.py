# 季節の着せ替え（クリスマス・お正月）：ホームの機械の絵がまるごと替わり、ボタンなどの位置がずれないか
import asyncio,ibtest
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();errs=[]
    for th in ['xmas','ny','sakura','natsu','hallo','star']:
      for vp in [(390,844),(1280,720)]:
        c,pg,e=await ibtest.mk(b,'u'+th,vp=vp)
        await c.add_init_script("localStorage.setItem('ideabox.shop',JSON.stringify({own:['th_%s'],eq:{theme:'th_%s'}}))"%(th,th))
        await ibtest.enter(pg);await pg.wait_for_timeout(2500)
        src=await pg.evaluate("[document.querySelector('#pimg').getAttribute('src'),document.querySelector('#deco').hidden,document.querySelector('#flap').style.backgroundImage]")
        print(th,vp,src)
        if th not in src[0] or not src[1] or th not in src[2]:errs.append((th,vp,src))
        await pg.screenshot(path=ibtest.OUT+f'/deco_{th}_{vp[0]}.png');errs+=e;await c.close()
    print('errors',errs)
    await b.close()
asyncio.run(main())
