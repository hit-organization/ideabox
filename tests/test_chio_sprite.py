# 知王伝：神が一瞬でも消えないこと。画面の時刻（rAF）が少し遅れて届く端末をまねて、答えた瞬間・技の瞬間のコマの位置を全部記録する
import asyncio,json,os
from ibtest import *
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TUG=json.load(open(ROOT+'/games/chioden/tug/tug.json'));ORDER=[1,8,5,11,3,7,10,9,6,2,4,0]
LATE="const R=window.requestAnimationFrame.bind(window);window.requestAnimationFrame=f=>R(t=>f(t-40));"
async def one(b,g):
  c,pg,e=await mk(b,'u1',[]);await c.add_init_script(LATE+"localStorage.setItem('chiouden.nx.v1',JSON.stringify({stage:%d,loop:0,beaten:[],best:0}))"%ORDER.index(g))
  await pg.goto(U.replace('index.html','games/chioden/index.html'));await pg.wait_for_function("window.nxStart&&window.nxState",timeout=30000);await pg.wait_for_timeout(500)
  await pg.evaluate("nxStart()");await pg.wait_for_function("/tug\\//.test((document.getElementById('nxBody')||{style:{}}).style.backgroundImage||'')",timeout=20000)
  await pg.evaluate("""()=>{window.__P=[];for(const el of document.querySelectorAll('.nx-spr'))new MutationObserver(()=>__P.push(parseFloat(el.style.backgroundPosition))).observe(el,{attributes:true,attributeFilter:['style']})}""")
  for k in range(5):   # 正解と不正解をまぜて4問以上（4問目に技が出る）
    if await pg.evaluate("!nxState().m||!!nxState().m.over"):break
    await pg.evaluate("k=>nxAns((nxState().m.q.a+k%2)%4)",k);await pg.wait_for_timeout(350);await pg.evaluate("nxNext()");await pg.wait_for_timeout(350)
  P=await pg.evaluate("__P");assert len(P)>50 and min(P)>=0 and max(P)<=100,(g,len(P),min(P),max(P));
  # 神ごとの綱・ゲージの絵が読めて、綱が手から手まで描けている
  R=await pg.evaluate("""async g=>{const ok=await Promise.all(['p','g'].map(k=>new Promise(r=>{const i=new Image();i.onload=()=>r(i.naturalWidth);i.onerror=()=>r(0);i.src=`tug/${k}_${g}.webp`})));
    const c=document.getElementById('nxRopeC');let n=0;if(c){const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;for(let i=3;i<d.length;i+=4)n+=d[i]>0}return [...ok,c?n:-1]}""",'%02d'%g)
  assert R[0]>0 and R[1]>0 and (R[2]<0 or R[2]>300),(g,R)
  assert not e,e;await c.close();return g,len(P)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();G=[int(k) for k in TUG if k.isdigit() and 'pull' in TUG[k].get('s',{})]
    for i in range(0,len(G),3):print(await asyncio.gather(*[one(b,g) for g in G[i:i+3]]))
    await b.close();print('errors []')
asyncio.run(main())
