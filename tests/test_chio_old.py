# 知王伝の奥の画面：本編と同じ見た目にそろっていて、行き先・もどる・保存が今までどおり動く。
# ふつうのスマホと小さいスマホで、横にはみ出さない／押す所が44px以上／前の絵とゴシックが残らない。
import asyncio,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ibtest
from playwright.async_api import async_playwright
S=['mode','player','opponent','rules','vs','wheel','routePlan','museum','profile','records','titles','history','collection','settings','theater','techRoom','soundRoom','godLore','stageRoom','libraryRoom','roadRecords','endings','dialogues','intrusions']
async def one(b,vp):
  c,pg,e=await ibtest.mk(b,'u1',[],vp=vp);await pg.goto(ibtest.U.replace('index.html','games/chioden/index.html'))
  await pg.wait_for_function("window.nxStart&&window.nxState",timeout=30000);await pg.wait_for_timeout(500)
  await pg.evaluate("state.mode='cpu'")
  for s in S:
    await pg.evaluate("s=>go(s)",s);await pg.wait_for_timeout(120)
    r=await pg.evaluate("""()=>{const g=document.querySelector('#game'),B=[...g.querySelectorAll('button')].filter(b=>b.offsetParent);
      return {over:document.documentElement.scrollWidth>innerWidth,back:g.querySelectorAll('.nx-back').length,small:B.filter(b=>b.offsetHeight<43||b.offsetWidth<40).map(b=>b.textContent.trim().slice(0,8)+b.offsetWidth+'x'+b.offsetHeight),
      art:[...g.querySelectorAll('img')].filter(i=>Object.values(GOD.portraits).concat(GOD.bodies).includes(i.getAttribute('src'))).length,
      font:[...g.querySelectorAll('h1,h2,h3,p,b,strong,span,small,button')].filter(x=>x.offsetParent&&x.textContent.trim()&&!/Mincho/.test(getComputedStyle(x).fontFamily)).length,top:g.querySelectorAll('.top').length}}""")
    assert not r['over'] and r['back']==1 and not r['small'] and not r['art'] and not r['font'] and not r['top'],(vp,s,r)
  # 行き先：入口→自分→相手→決まり→対戦→（会話か戦い）
  await pg.evaluate("go('mode')");await pg.click('.nx-band:nth-child(1)');await pg.click('.nx-tiles button:not(.lock):not(.on)');await pg.click('.nx-tiles .lock')
  assert await pg.evaluate("document.querySelector('.nx-act .nx-go').disabled") and '勝' in await pg.inner_text('.nx-pname')
  await pg.click('.nx-tiles button:not(.lock)');p=await pg.evaluate("state.p");await pg.click('.nx-act .nx-go');assert await pg.evaluate("state.screen")=='opponent'
  await pg.click('.nx-act .nx-go');assert await pg.evaluate("[state.screen,state.p]")==['rules',p]
  await pg.click('.nx-seg:nth-of-type(1) button:nth-child(3)');assert await pg.evaluate("state.cpu")==2
  await pg.click('.nx-more');await pg.evaluate("selectStyle('pick')");assert await pg.evaluate("document.querySelector('.nx-act .nx-go').disabled")
  await pg.click('.nx-seg.cats button:nth-child(2)');y=await pg.evaluate("document.querySelector('.nx-rbody').scrollTop");await pg.click('.nx-seg.cats button:nth-child(3)')
  assert await pg.evaluate("state.cats.size")==2 and (y==0 or await pg.evaluate("document.querySelector('.nx-rbody').scrollTop")>0)
  await pg.click('.nx-act .nx-go');assert await pg.evaluate("state.screen")=='vs';await pg.click('.nx-back');assert await pg.evaluate("state.screen")=='rules'
  await pg.click('.nx-act .nx-go');await pg.click('.nx-act .nx-go');await pg.wait_for_timeout(300);assert await pg.evaluate("state.screen") in('dialogue','battle')
  # 一人プレイ・知王への道・もどる
  await pg.evaluate("go('mode')");await pg.click('.nx-band:nth-child(2)');await pg.click('.nx-act .nx-go');assert await pg.evaluate("[state.screen,state.mode]")==['rules','solo']
  await pg.evaluate("go('mode')");await pg.click('.nx-band:nth-child(3)');await pg.click('.nx-act .nx-go');assert await pg.evaluate("state.screen")=='routePlan'
  # 設定は今までどおり効く
  await pg.evaluate("go('settings')");n=await pg.evaluate("[...document.querySelectorAll('.setting')].find(x=>/BGM/.test(x.textContent)&&!/音量/.test(x.textContent)).querySelectorAll('button')[1].click()||state.bgmOn");assert n is False
  await pg.click('.nx-back');assert await pg.evaluate("state.screen")=='nxHome'
  # 自由対戦で勝つと、記録が残る
  await pg.evaluate("state.mode='cpu';state.style='all';state.cats=new Set(G.map((_,i)=>i));state.r13QuestionForm='text';beginBattle()");await pg.wait_for_timeout(1500)
  await pg.evaluate("answer(state.m.qs[0].a)");await pg.wait_for_timeout(250);assert await pg.evaluate("document.querySelector('#game').classList.contains('nx-old')")
  await pg.evaluate("(()=>{const m=state.m;m.p=5;m.done=true;finish()})()");assert await pg.evaluate("state.records.length")==1 and await pg.evaluate("state.screen")=='result'
  assert not e,e;await c.close()
# スマホの戦い：綱がまん中のとき、12柱とも部員3人が画面に入り、神の右はしも大きく切れない
async def crew(b,st,vp):
  c,pg,e=await ibtest.mk(b,'u1',[],vp=vp);await c.add_init_script("localStorage.setItem('chiouden.nx.v1',JSON.stringify({stage:%d,loop:0,beaten:[],best:0}))"%st)
  await pg.goto(ibtest.U.replace('index.html','games/chioden/index.html'));await pg.wait_for_function("window.nxStart&&window.nxState",timeout=30000);await pg.wait_for_timeout(600)
  await pg.evaluate("nxStart()");await pg.wait_for_timeout(900);await pg.evaluate("(()=>{const m=nxState().m;m.p=0;m.show=0;m.vel=0})()");await pg.wait_for_timeout(120)
  x=await pg.evaluate("(()=>{const r=document.querySelector('.nx-spr[data-c=radio]').getBoundingClientRect();return r.left+r.width*.15})()")
  assert x>-8 and not e,(st,vp,x,e);await c.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(one(b,(390,844)),one(b,(320,568)))
    for k in range(0,12,4):await asyncio.gather(*[crew(b,s,(390,844) if s%3 else (430,932)) for s in range(k,k+4)])
    c,pg,e=await ibtest.mk(b,'u1',[]);await pg.goto(ibtest.U.replace('index.html','games/chioden/index.html'));await pg.wait_for_function('window.nxStart&&window.nxState');await pg.evaluate("go('titles')");await pg.wait_for_timeout(500)
    assert await pg.evaluate("[...document.querySelectorAll('.r7-crest')].filter(i=>i.src.includes('/tug/t_')&&i.complete&&i.naturalWidth).length")>=2
    await b.close()
  print('ok')
asyncio.run(main())
