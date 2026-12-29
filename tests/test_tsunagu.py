# 端末をつなぐ（星空の見た目）：出したコードが読めるか（2026-12-29、黒地に黒い字で読めなかった）。出したら入れる欄はしまい、開き直すと戻る
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
C="""s=>{const L=c=>{const v=c.match(/[\\d.]+/g).slice(0,3).map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]};const e=document.querySelector(s);let n=e;while(n&&!/^rgb\\(/.test(getComputedStyle(n).backgroundColor))n=n.parentElement;const a=L(getComputedStyle(e).color),b=L(getComputedStyle(n).backgroundColor),r=e.getBoundingClientRect(),p=e.parentElement.getBoundingClientRect();return [(Math.max(a,b)+.05)/(Math.min(a,b)+.05),r.left>=p.left&&r.right<=p.right,e.getClientRects().length>0]}"""
V="s=>!!document.querySelector(s).getClientRects().length"
async def one(b,vp):
  c,pg,e=await mk(b,'u1',vp=vp,box=True);await enter(pg);await pg.wait_for_timeout(2500);ev=pg.evaluate
  await ev("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'));document.querySelector('#xfOpen').click()");await pg.wait_for_timeout(300)
  assert await ev(V,'#lkMake') and await ev(V,'#lkIn') and not await ev(V,'.xseg') and not await ev(V,'#lkTk')
  await pg.click('#lkMake');await pg.wait_for_function("document.querySelector('#lkCode').textContent.length>7");await pg.wait_for_timeout(500)
  for s in ('#lkCode','#lkTk small','#lkLeft'):
    r=await ev(C,s);assert r[0]>=4.5 and r[1] and r[2],(vp,s,r)
  assert not await ev(V,'#lkIn')
  await pg.click('#xMove');await pg.click('#xMake');await pg.wait_for_function("document.querySelector('#xCode').textContent.length>7");await pg.wait_for_timeout(500);r=await ev(C,'#xCode');assert r[0]>=4.5 and r[1] and r[2],(vp,r)
  await pg.click('.xseg [data-x=take]');assert await ev(V,'#xIn');await pg.click('#xClose')
  await ev("document.querySelector('#xfOpen').click()");assert await ev(V,'#lkIn') and not await ev(V,'#lkTk')
  assert not e,e;await c.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(*[one(b,v) for v in ((390,844),(320,568),(1366,768))]);await b.close();print('ok')
asyncio.run(main())
