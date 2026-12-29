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
    # 2台目：メダル帳（もう1台で10勝ずみ）が届いていても、この端末の勝ちに払う。メダル帳の数が巻きもどっても二重に払わない
    J=lambda n:json.dumps({'version':1,'records':[{'mode':'cpu','p':5,'c':2,'goal':5,'opponent':3}]*n})
    c2,q,e2=await xfertest.mk(b,'u2');await c2.add_init_script("if(!localStorage.getItem('t.s')){localStorage.setItem('t.s','1');localStorage.setItem('ideabox.medal',JSON.stringify({n:100,total:100,chioN:10,chioBeat:[3]}))}")
    await xfertest.enter(q);await q.wait_for_timeout(2500);q2=await c2.new_page();await q2.goto(f"http://localhost:{os.environ.get('IB_PORT','8765')}/games/chioden/credits.html")
    a0=await q.evaluate("IB.medal.get().n");await q2.evaluate("v=>localStorage.setItem('chiouden.gods.r01.v1',v)",J(1));await q.wait_for_timeout(800);a1=await q.evaluate("IB.medal.get().n");assert a1-a0==5,(a0,a1)
    await q.evaluate("()=>{const o=JSON.parse(localStorage.getItem('ideabox.medal'));o.chioN=0;localStorage.setItem('ideabox.medal',JSON.stringify(o))}");await q2.evaluate("v=>localStorage.setItem('chiouden.gods.r01.v1',v+' ')",J(1));await q.wait_for_timeout(900);d=await q.evaluate("(IB.medal.get().day.gp||0)");assert d==5,d;assert not e2,e2;await c2.close()
    # 前の版から来た人（記録2勝・払いずみ2）：版を上げただけではメダルは動かない
    c3,q,e3=await xfertest.mk(b,'u3');await c3.add_init_script("if(!localStorage.getItem('t.s')){localStorage.setItem('t.s','1');localStorage.setItem('ideabox.medal',JSON.stringify({n:100,total:100,chioN:2,chioBeat:[3]}));localStorage.setItem('chiouden.gods.r01.v1',%s)}"%json.dumps(J(2)))
    await xfertest.enter(q);await q.wait_for_timeout(3500);assert not await q.evaluate("(IB.medal.get().day.gp||0)");assert not e3,e3;await c3.close()
    print('papers',(await pg.evaluate("IB.papers(5)")))
    print('medal after',await pg.evaluate("IB.medal.get().n"),'errors',e)
    await pg.screenshot(path=xfertest.OUT+'/integ.png')
    await b.close()
asyncio.run(main())
