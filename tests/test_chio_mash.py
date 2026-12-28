# 知王伝：問題を読まずに連打しても勝てないこと。読んで答えれば勝てること
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
async def start(b,stage):
  c,pg,e=await mk(b,'u1',[]);await c.add_init_script("localStorage.setItem('chiouden.nx.v1',JSON.stringify({stage:%d,loop:0,beaten:[],best:0}))"%stage)
  await pg.goto(U.replace('index.html','games/chioden/index.html'));await pg.wait_for_function("window.nxStart&&window.nxState",timeout=30000);await pg.evaluate("nxStart()");await pg.wait_for_selector('.nx-opt');return c,pg,e
async def mash(b,stage,k):
  """本物のボタンを、休まず連打する（結果の画面も、すぐとばす）"""
  c,pg,e=await start(b,stage)
  r=await pg.evaluate("""k=>new Promise(ok=>{const t=setInterval(()=>{const s=nxState().m;if(!s||s.over){clearInterval(t);return ok(s?s.win:null)}
    if(s.phase==='reveal')nxNext();else document.querySelectorAll('.nx-opt')[k]?.click()},60)})""",k)
  assert not e,e;await c.close();return r
async def rules(b):
  c,pg,e=await start(b,0)
  # 1回押して、綱がどれだけ動いたか（引きつづける神の分は入らない）
  T="""([wait,ok])=>new Promise(R=>{setTimeout(()=>{const s=nxState().m,p=s.p;nxAns((s.q.a+(ok?0:1))%4);const d=s.p-p,ph=s.phase;nxNext();R([d,ph])},wait)})"""
  early=await pg.evaluate("(()=>{nxNext();const s=nxState().m;s.t0=performance.now();nxAns(s.q.a);return s.phase})()");assert early=='answer','出てすぐの押しが数えられた'
  good=(await pg.evaluate(T,[1300,True]))[0];hasty=(await pg.evaluate(T,[500,True]))[0];good2=(await pg.evaluate(T,[1300,True]))[0]
  await pg.evaluate("nxState().m.p=0;nxState().m.turn=0");W=[(await pg.evaluate(T,[1300,False]))[0] for _ in range(2)]
  print('当たり',good,'読む前の当たり',hasty,'外れ',W);assert good<-.25 and -.25<hasty<-.05 and W[1]>W[0]*1.4;assert not e,e;await c.close()
async def read(b,stage):
  """2.5秒で読んで、5問に4問当てる"""
  c,pg,e=await start(b,stage)
  for n in range(16):
    await pg.wait_for_timeout(2500);r=await pg.evaluate("n=>{const s=nxState().m;if(!s||s.over)return s?s.win:0;nxAns((s.q.a+(n%5===2?1:0))%4);return null}",n)
    if r is not None:break
    await pg.wait_for_timeout(700)
    if await pg.evaluate("!nxState().m||nxState().m.over"):r=await pg.evaluate("nxState().m.win");break
    await pg.evaluate("nxNext()")
  await c.close();return r
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await rules(b)
    M=await asyncio.gather(*[mash(b,s,k) for s in (0,6) for k in range(4)]);print('連打の勝ち',M);assert not any(M),M
    R=await asyncio.gather(read(b,0),read(b,11));print('読んで答える',R);assert all(R),R
    await b.close();print('errors []')
asyncio.run(main())
