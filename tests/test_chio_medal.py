import asyncio,sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ibtest as xfertest
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    c,pg,e=await xfertest.mk(b,'u1');await xfertest.enter(pg);await pg.wait_for_timeout(2000)
    m0=await pg.evaluate("IB.medal.get().n")
    # chio: baseline then a win from another page
    pg2=await c.new_page();await pg2.goto(f"http://localhost:{os.environ.get('IB_PORT','8765')}/games/chioden/credits.html")
    await pg2.evaluate("localStorage.setItem('chiouden.gods.r01.v1',JSON.stringify({version:1,records:[{mode:'cpu',p:5,c:2,goal:5,opponent:3}]}))");await pg.wait_for_timeout(800)
    m1=await pg.evaluate("IB.medal.get().n")
    await pg2.evaluate("localStorage.setItem('chiouden.gods.r01.v1',JSON.stringify({version:1,records:[{mode:'cpu',p:5,c:2,goal:5,opponent:3},{mode:'cpu',p:5,c:2,goal:5,opponent:3},{mode:'cpu',p:1,c:5,goal:5,opponent:4}]}))");await pg.wait_for_timeout(800)
    m2=await pg.evaluate("IB.medal.get().n");print('medals',m0,m1,m2,await pg.evaluate("document.querySelector('#toast').textContent"));assert (m1-m0,m2-m1)==(20,5)  # はじめての神 5+15、2回目 5
    print('papers',(await pg.evaluate("IB.papers(5)")))
    print('medal after',await pg.evaluate("IB.medal.get().n"),'errors',e)
    await pg.screenshot(path=xfertest.OUT+'/integ.png')
    await b.close()
asyncio.run(main())
