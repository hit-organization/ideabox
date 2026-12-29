# 自分の紙への返信の知らせ：部員の返信だけホームに出る→押すとその紙が開く→閉じるとホームで、もう出ない／AI部員・自分・ほかの人の紙では出ない／0は出さない／工房の選び方
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
N=1798178400000
def P(k,by,reps,rx={}):return [f'board/{k}',{'t':N-10**7,'key':k,'by':by,'rx':rx,'aiSeen':{},'reps':reps,'ij':json.dumps({'id':k,'genre':'ideal','mode':'text','text':'傘を貸し合う棚'},ensure_ascii=False)}]
own=lambda k:[f'own/b_{k}_n:me{k}',{'p':'u1','c':'b','k':k,'w':'n:me'+k}]
S="(()=>{const s=document.querySelector('#wdSlip');return s.hidden?'':s.innerText.trim()})()"
R="(k,by,x,d)=>{const p='board/'+k,o=__MOCK.docs.get(p);o.reps.push({by,text:x,t:Date.now()+(d||0)});__MOCK.ls.forEach(l=>0);return 1}"
async def one(b,vp):
  docs=[['members/u1',{'t':1}],P('p1','n:mep1',[{'by':'n:old','text':'前からの返信','t':N-10**6}],{'like':2}),own('p1'),P('p2','n:other',[]),P('p3','n:mep3',[]),own('p3')]
  c,pg,e=await mk(b,'u1',docs,vp=vp,box=True);await enter(pg);await pg.wait_for_timeout(2500);await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))")
  fire="(async()=>{const F=await import('https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore.js');await F.setDoc(F.doc({},'meta','ping'),{t:Date.now()})})()"
  add=lambda k,by,x:pg.evaluate(f"({R})('{k}','{by}','{x}')")
  assert await pg.evaluate(S)=='' # 前からの返信では出さない
  await add('p1','c:gear','AIの返信');await add('p2','n:z','よその紙');await add('p1','n:mep1','自分の返信');await pg.evaluate(fire);await pg.wait_for_timeout(900);assert await pg.evaluate(S)=='',await pg.evaluate(S)
  await add('p1','n:z','それ欲しい');await pg.evaluate(fire);await pg.wait_for_function(S+"==='あなたの紙に返信'",timeout=8000)
  await add('p3','n:z','こっちも');await pg.evaluate(fire);await pg.wait_for_function(S+"==='あなたの紙に返信が2つ'",timeout=8000);await pg.wait_for_timeout(1100);await pg.screenshot(path=f'{OUT}/reply_home{vp[0]}.png')
  box=await pg.evaluate("(()=>{const r=document.querySelector('#wdSlip b').getBoundingClientRect();return [r.left,r.right,innerWidth]})()");assert box[0]>=0 and box[1]<=box[2],box
  for i in(1,0):
    await pg.evaluate("document.querySelector('#wdSlip').click()");await pg.wait_for_selector('#tpage.on');assert await pg.inner_text('#tTitle')=='あなたの紙';await pg.wait_for_timeout(500);assert await pg.evaluate("document.querySelector('#tin .cmts').textContent.includes('%s')"%('こっちも' if not i else 'それ欲しい') )or i==1
    if i:
      await pg.screenshot(path=f'{OUT}/reply_open{vp[0]}.png');await pg.evaluate("document.querySelector('#tpage .tbody').scrollTop=0");await pg.wait_for_timeout(200);await pg.screenshot(path=f'{OUT}/reply_top{vp[0]}.png')
    f=await pg.evaluate("parseFloat(getComputedStyle(document.querySelector('#csheet .tx')).fontSize)");assert f>=34,f
    assert '0' not in await pg.evaluate("[...document.querySelectorAll('#stks em')].map(x=>x.textContent)")
    await pg.click('#tClose');await pg.wait_for_function(S+("==='あなたの紙に返信'" if i else "===''"));assert not await pg.evaluate("location.hash")
  await pg.reload();await pg.wait_for_function("window.IBS&&IBS.on",timeout=20000);await pg.wait_for_timeout(1500);assert await pg.evaluate(S)==''
  # 工房：選び方を押して選べる
  await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'));location.hash='lab'");await pg.wait_for_selector('#kPick',timeout=20000);await pg.wait_for_timeout(2300);b0=await pg.evaluate("(()=>{const r=document.querySelector('#kPick').getBoundingClientRect();return [r.height,r.left,r.right,innerWidth]})()");assert b0[0]>=44 and b0[1]>=0 and b0[2]<=b0[3],b0
  await pg.screenshot(path=f'{OUT}/reply_lab{vp[0]}.png');await pg.click('#kPick');await pg.wait_for_timeout(500);await pg.click('#pkg .mini >> nth=0');await pg.wait_for_timeout(300);await pg.screenshot(path=f'{OUT}/reply_labm{vp[0]}.png');await pg.click('#pkg .mini >> nth=1');await pg.wait_for_timeout(400);assert len(set(await pg.evaluate("[...document.querySelectorAll('#kst .kc')].map(b=>b.dataset.id)")))==2
  print(vp,'errors',e);assert not e;await c.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(one(b,(390,844)),one(b,(320,568)),one(b,(1280,720)));await b.close()
asyncio.run(main())
