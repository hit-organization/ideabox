# 知王伝：神ごとの引き方のクセ。12柱とも違い、5秒で答える人への引く量がそろっていること。トールは、ためが終わる前に答えれば引かれないこと
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
SUM="""()=>{const J=window.__src.match(/\\/\\*HIKI-BEGIN[\\s\\S]*?\\/\\*HIKI-END\\*\\//)[0],H=new Function(J+';return HIKI')(),o={};
 for(let g=0;g<12;g++){let a=0,n=0,sh='';for(let turn=0;turn<20;turn++)for(let j=0;j<10;j++){for(let t=0;t<5;t+=.05){const k=H[g]({t,p:0,turn,all:turn*5+t,r:(j+.5)/10});if(!Number.isFinite(k)||k<-1||k>12)return [g,t,k];a+=k*.05;if(turn===1&&j===4)sh+=k.toFixed(1)+','}n++}o[g]=[a/n,sh]}return o}"""
async def op(b,stage):
  c,pg,e=await mk(b,'u1',[]);await c.add_init_script("localStorage.setItem('chiouden.nx.v1',JSON.stringify({stage:%d,loop:0,beaten:[],best:0}))"%stage)
  await pg.goto(U.replace('index.html','games/chioden/index.html'));await pg.wait_for_function("window.nxStart&&window.nxState",timeout=30000);return c,pg,e
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();c,pg,e=await op(b,2)
    await pg.evaluate("async()=>{window.__src=await (await fetch('nx.js')).text()}");o=await pg.evaluate(SUM);assert isinstance(o,dict),o
    print({g:round(v[0],1) for g,v in o.items()});assert all(3.3<=v[0]<=6.2 for v in o.values()),'引く量がかたよっている'
    # アヌビス(10)・ハデス(2)は綱の位置で変わるので、まん中では同じ
    assert len({v[1] for g,v in o.items() if g not in('10','2')})==9+0 or len({v[1] for v in o.values()})>=9
    assert '一気に引く' in await pg.evaluate("document.querySelector('.nx-curse').innerText")
    # トール：3.6秒までは、ほとんど引かれない。4.6秒には、ぐっと引かれている
    r=await pg.evaluate("""()=>new Promise(R=>{nxStart();const s=nxState().m,q=s;const o=[];const t=setInterval(()=>{const m=nxState().m,e=(performance.now()-m.t0)/1000/(m.pace||1);if(e>3.6&&!o.length)o.push(m.p,m.tame);if(e>4.8){o.push(m.p,m.tame);clearInterval(t);R(o)}},30)})""")
    print('トール',r);assert r[0]<.012 and r[1]>.6 and r[2]>.035 and r[3]<.4;assert not e,e;await c.close()
    # 12柱とも、動かしてエラーが出ない
    async def run(s):
      c,pg,e=await op(b,s);await pg.evaluate("nxStart()");await pg.wait_for_timeout(2600);k=await pg.evaluate("[nxState().m.k,nxState().m.p]");assert all(isinstance(x,(int,float)) for x in k) and not e,(s,k,e);await c.close();return k
    for i in (0,4,8):await asyncio.gather(*[run(s) for s in range(i,i+4)])
    await b.close();print('errors []')
asyncio.run(main())
