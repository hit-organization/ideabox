# あずけ先との同期：返事が届く直前に端末で変えた分も必ず届く／変わっていないときは何度も書きこまない（無料枠を守る）
import asyncio,json,ibtest
from playwright.async_api import async_playwright
ITEMS=[{'id':'u%d'%i,'genre':'ideal','mode':'text','text':'紙%d'%i,'ar':1.3,'date':'2026.12.%02d'%(i+1),'t':1700000000000+i} for i in range(6)]
PV="JSON.stringify([...__MOCK.docs.entries()].filter(([k])=>/^pv\\/[^/]+\\/i\\//.test(k)).sort((a,b)=>a[0]<b[0]?-1:1))"
MED="(()=>{const e=[...__MOCK.docs.entries()].find(([k])=>/\\/_medal$/.test(k));return e?JSON.parse(e[1].ij).n:null})()"
async def dev(b,docs=None):
    c,pg,e=await ibtest.mk(b,'pvA',docs=docs,box=True)
    if docs is None:await c.add_init_script("if(!localStorage.getItem('t.set')){localStorage.setItem('t.set','1');localStorage.setItem('ideabox.v1',%s)}"%json.dumps(json.dumps(ITEMS)))
    await ibtest.enter(pg);await pg.wait_for_function('window.IBS&&IBS.pvReady',timeout=20000);await pg.wait_for_timeout(2500);return c,pg,e
async def shizuka(pg,name,bad):   # 何もしていないのに書きこみが続かないか
    await pg.evaluate("IBS.pvPush()");await pg.wait_for_timeout(1200);a=await pg.evaluate(PV)
    for _ in range(3):await pg.evaluate("IBS.pvPush()");await pg.wait_for_timeout(500)
    if a!=await pg.evaluate(PV):bad.append(name+'：変わっていないのに預け直した')
    return a
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();bad=[]
    c,A,e=await dev(b);a=await shizuka(A,'A',bad)
    if a.count('紙')!=6:bad.append(('紙が届いていない',a[:300]))
    # 預けた直後（返事が届く前）に、もう一度変える
    n=await A.evaluate("()=>{const k='ideabox.medal',g=()=>JSON.parse(localStorage[k]),s=o=>localStorage.setItem(k,JSON.stringify(o));let o=g();o.n+=5;o.total+=5;s(o);IBS.pvPush();o=g();o.n+=7;o.total+=7;s(o);return o.n}")
    await A.wait_for_timeout(1500);await A.evaluate("IBS.pvPush()");await A.wait_for_timeout(1200)
    if await A.evaluate(MED)!=n:bad.append(('直後に変えたメダルが届いていない',n,await A.evaluate(MED)))
    await shizuka(A,'A2',bad)
    docs=await A.evaluate("[...__MOCK.docs.entries()]")
    c2,B,e2=await dev(b,docs=docs);await shizuka(B,'B',bad)
    if await B.evaluate("JSON.parse(localStorage['ideabox.medal']).n")!=n:bad.append('別の端末でメダルが合わない')
    if await B.evaluate("JSON.parse(localStorage['ideabox.v1']).length")!=6:bad.append('別の端末で紙がそろわない')
    print('errors',bad+e+e2);await b.close()
    assert not bad,bad
asyncio.run(main())
