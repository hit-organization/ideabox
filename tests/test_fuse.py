import asyncio,sys,os,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ibtest as xfertest
from playwright.async_api import async_playwright
MODE=sys.argv[1] if len(sys.argv)>1 else 'ai'
async def main():
  if MODE=='ai': pass
  async with async_playwright() as p:
    b=await p.chromium.launch()
    c,A,ea=await xfertest.mk(b,'uidA');await A.set_viewport_size({'width':390,'height':844})
    if MODE=='noai': await c.route('**/firebase-ai.js',lambda r:r.fulfill(status=404,body='x'))
    await xfertest.enter(A);await A.wait_for_timeout(1500)
    await A.evaluate("location.hash='lab'");await A.wait_for_timeout(1200)
    await A.click('#llamps [data-m=rand]');await A.click('#lever');await A.wait_for_timeout(5200)
    await A.screenshot(path=xfertest.OUT+f'/fuse_{MODE}_0.png')
    await A.wait_for_timeout(2500)
    fai=await A.evaluate("(()=>{const f=document.querySelector('#fsheet .fai');return f?f.className+' | '+f.innerText.slice(0,300):'none'})()")
    print('fai',fai)
    print('calls',await A.evaluate('window.__aiCalls'),'docs',await A.evaluate("[...__MOCK.docs.keys()].filter(k=>k.startsWith('aifuse')).length"))
    await A.evaluate("(document.querySelector('#fsheet .fai')||document.body).scrollIntoView()");await A.wait_for_timeout(300)
    await A.screenshot(path=xfertest.OUT+f'/fuse_{MODE}.png')
    print('saved ai',await A.evaluate("JSON.parse(localStorage.getItem('ideabox.v1')).filter(x=>x.ai).length"))
    print('errs',ea);await b.close()
asyncio.run(main())
