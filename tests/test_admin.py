import asyncio,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ibtest as xfertest
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    c,A,ea=await xfertest.mk(b,'uidA');await A.set_viewport_size({'width':390,'height':844})
    await xfertest.enter(A);await A.wait_for_timeout(1500)
    await A.evaluate("location.hash='kanri'");await A.wait_for_timeout(900)
    await A.fill('#axW','wrong');await A.click('#axGo');await A.wait_for_timeout(400)
    print('admin after wrong',await A.evaluate("IBS.isAdmin()"))
    await A.fill('#axW','kanri');await A.click('#axGo');await A.wait_for_timeout(800)
    print('admin',await A.evaluate("IBS.isAdmin()"))
    await A.screenshot(path=xfertest.OUT+'/adm1.png')
    await A.fill('#axN','12/20の部会で発表します');await A.click('#axNOn');await A.wait_for_timeout(800)
    await A.click('#axAI');await A.wait_for_timeout(800)
    print('adm',await A.evaluate("JSON.stringify(IBS.adm)"))
    # second member sees notice; maintenance
    await A.click('#axMOn');await A.wait_for_timeout(400);await A.click('#askY');await A.wait_for_timeout(800)
    print('admin maint overlay',await A.evaluate("!!document.querySelector('#maint')"),await A.evaluate("document.querySelector('#admtag')?.textContent"))
    import json
    st=json.loads(await A.evaluate("JSON.stringify([...__MOCK.docs.entries()])"))
    await A.click('#axX')
    c2,B,eb=await xfertest.mk(b,'uidB',docs=st);await xfertest.enter(B);await B.wait_for_timeout(2500)
    print('B maint',await B.evaluate("!!document.querySelector('#maint')"),'notice',await B.evaluate("!!document.querySelector('#annb')"),eb)
    await B.screenshot(path=xfertest.OUT+'/adm2.png')
    # unmaint -> B sees notice
    st=[x for x in st if x[0]!='meta/admin']+[['meta/admin',{'notice':{'on':True,'text':'12/20の部会で発表します','t':1},'maint':{'on':False}}]]
    c3,C,ec=await xfertest.mk(b,'uidC',docs=st);await xfertest.enter(C);await C.wait_for_timeout(2500)
    await C.screenshot(path=xfertest.OUT+'/adm3.png');print('C notice',await C.evaluate("!!document.querySelector('#annb')"),ec)
    await b.close()
    print(ea)
asyncio.run(main())
