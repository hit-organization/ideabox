# 知王伝：記録を小さく保存しても、開き直すと元と同じに戻ること。前の形の保存も消えないこと。負けた画面に答えが出ること
import asyncio,json
from ibtest import *
from playwright.async_api import async_playwright
K='chiouden.gods.r01.v1'
async def op(b,pre=None):
  c,pg,e=await mk(b,'u1',[])
  if pre:await c.add_init_script("if(!sessionStorage.s){sessionStorage.s=1;localStorage.setItem('%s',%s)}"%(K,json.dumps(pre)))
  await pg.goto(U.replace('index.html','games/chioden/index.html'));await pg.wait_for_function("window.nxStart&&window.nxState",timeout=30000);return c,pg,e
SNAP="JSON.stringify([state.history,state.records].map(function f(v){return Array.isArray(v)?v.map(f):v&&typeof v==='object'?Object.fromEntries(Object.keys(v).sort().map(k=>[k,f(v[k])])):v}))"
MAKE="""n=>{const H=[],R=[];for(let g=0;g<n;g++){const log=[];for(let i=0;i<18;i++){const q=DATA.questions[(g*31+i*7)%DATA.questions.length],o=shuffle(q.options),r={...q,options:o,a:o.indexOf(q.options[0]),pick:i%5?0:null,correct:i%2>0,winner:i%2?'player':'cpu',elapsed:i%5?5.123:null,at:1e12+g*1e5+i,matchId:'nx'+g,mode:'cpu'};log.push(r);H.unshift(r)}
  R.unshift({id:'nx'+g,at:1e12+g*1e5,mode:'cpu',p:1,c:0,goal:1,total:18,best:3,player:0,opponent:1,cpu:0,time:10,style:'nx',log})}
  /* 変わった記録：今は無い問題、matchId の無い古い記録、問題文が今と違う記録 */
  const q=DATA.questions[5];H.push({...q,id:'GONE-1',text:'むかしの問題',pick:1,correct:false},{...q,pick:2,correct:false},{...q,text:'前の文',pick:0,correct:true});
  R.push({player:0,cpu:0,mode:'cpu',p:5,c:2,goal:5,opponent:3},{id:'old',player:0,cpu:0,mode:'cpu',p:5,c:2,goal:5,opponent:3,log:[{...q,id:'GONE-2',pick:1,correct:true}]});
  return JSON.stringify({version:1,records:R,history:H,earned:{x:1},rank:3})}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    c,pg,e=await op(b);old=await pg.evaluate(MAKE,60);await c.close()
    c,pg,e=await op(b,old);A=await pg.evaluate(SNAP)
    raw=json.loads(old);assert len(json.loads(A)[0])==len(raw['history']) and json.loads(A)[0]==raw['history'] and json.loads(A)[1]==raw['records'],'前の形の保存が、開いただけで変わった'
    await pg.evaluate("saveTrial()");new=await pg.evaluate("localStorage.getItem('%s')"%K);print('大きさ',len(old),'→',len(new));assert len(new)<len(old)*.3
    await pg.reload();await pg.wait_for_function("window.nxStart&&window.nxState",timeout=30000)
    assert await pg.evaluate(SNAP)==A,'開き直したら、記録が変わった';assert await pg.evaluate("state.rank===3")
    await pg.evaluate("saveTrial()");assert await pg.evaluate("localStorage.getItem('%s')"%K)==new,'2回めの保存で変わった'
    # 本当に1戦して負ける → 結果の画面、開き直しても残る
    n=await pg.evaluate("state.history.length");await pg.evaluate("nxStart()");await pg.wait_for_timeout(1300)
    await pg.evaluate("(()=>{const s=nxState().m;nxAns(s.q.a)})()");await pg.wait_for_timeout(300);await pg.evaluate("(()=>{const s=nxState().m;s.p=-.7})()")
    p0=await pg.evaluate("nxState().m.p");await pg.wait_for_timeout(200);assert await pg.evaluate("nxState().m.phase!=='reveal'||nxState().m.p===-.7"),'答えの表示中に、綱が引かれた'
    await pg.evaluate("nxNext()");await pg.wait_for_timeout(1300);T=await pg.evaluate("(()=>{const s=nxState().m;s.p=.95;nxAns((s.q.a+1)%4);return [s.q.text,s.q.options[s.q.a],s.q.explanation]})()")
    await pg.wait_for_selector('.nx-result.lose',timeout=9000);t=await pg.evaluate("document.querySelector('.nx-result').innerText")
    assert all(x in t for x in T) and 'あと少しで勝てた' in t,(T,t)
    B=await pg.evaluate(SNAP);await pg.reload();await pg.wait_for_function("window.nxStart&&window.nxState",timeout=30000);assert await pg.evaluate(SNAP)==B and await pg.evaluate("state.history.length")==n+2
    for v in ('history','records','museum'):await pg.evaluate("v=>go(v)",v);await pg.wait_for_timeout(150);assert 'undefined' not in await pg.evaluate("document.querySelector('#game').innerText"),v
    await pg.evaluate("state.detailId='nx3';go('history')");print('errors',e);assert not e,e;await b.close()
asyncio.run(main())
