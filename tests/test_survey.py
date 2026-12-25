# アプリの感想：始まる前はメニューに出ない／えらぶ→次→一言→送る／答えの紙に番号も時刻も入らない／2回目は出ない／管理者だけが結果を見る／始める・終わる／つながらない画面
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
M=lambda u:[f'members/{u}',{'t':1}]
W='memberonexyz' # でたらめな番号と偶然かぶらない長さ
ON=['meta/admin',{'survey':{'on':True,'id':'s1'}}]
DOCS="[...window.__MOCK.docs.entries()].filter(([k])=>k.startsWith('ask'))"
HID="document.querySelector('#bxAsk').hidden"
async def go(b,uid,docs,vp=(393,852)):
  ctx,pg,e=await mk(b,uid,docs=docs,vp=vp,box=True);await enter(pg);await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))");await pg.wait_for_timeout(500);return ctx,pg,e
async def user(b,n,vp):
  ctx,pg,e=await go(b,W,[M(W),ON],vp)
  assert not await pg.evaluate(HID) and await pg.evaluate("document.querySelector('.betc').classList.contains('new')")
  await pg.click('.betc');await pg.wait_for_timeout(400);await pg.click('#bxAsk');await pg.wait_for_timeout(400)
  for i in range(3):
    assert (await pg.inner_text('.svn')).startswith(str(i+1));await pg.wait_for_function("!document.querySelector('.svp').getAnimations({subtree:true}).some(a=>a.playState==='running')");r=await pg.evaluate("[...document.querySelectorAll('.svp button')].map(b=>b.getBoundingClientRect()).every(r=>r.height>=44&&r.right<=innerWidth)");assert r
    if i==1:await pg.click('#svB');await pg.wait_for_timeout(400);assert await pg.locator('.wdk [aria-pressed=true]').count()==1;await pg.click('.svp .wdk button >> nth=2');await pg.wait_for_timeout(500)
    await pg.click(f'.svp .wdk button >> nth={i}');await pg.wait_for_timeout(500)
  await pg.fill('#svT','字が\n見やすい');await pg.screenshot(path=f'{OUT}/survey_{n}.png');await pg.click('#svGo');await pg.wait_for_selector('#svEnd')
  D=await pg.evaluate(DOCS);print(n,D);A=[d for k,d in D if k.startswith('ask/')];assert A==[{'r':'s1','a':['いまいち','紙を引く','動きが遅い'],'x':'字が 見やすい'}],A
  assert [d for k,d in D if k=='askdone/s1_'+W]==[{'r':'s1'}] and not any(W in k for k,_ in D if k.startswith('ask/'))
  await pg.click('#svEnd');assert await pg.evaluate(HID);print(n,'errors',e);assert not e;await ctx.close()
async def rest(b):
  ctx,pg,e=await go(b,'u1',[M('u1')]);assert await pg.evaluate(HID);await ctx.close()
  ctx,pg,e=await go(b,'u1',[M('u1'),ON,['askdone/s1_u1',{'r':'s1'}]]);assert await pg.evaluate(HID),'別の端末で答えていたら出ない';await ctx.close()
  ctx,pg,e=await go(b,'k1',[M('k1'),['admins/k1',{'t':1}],['ask/x1',{'r':'s0','a':['すごくいい','部室','とくにない'],'x':'<b>前の回</b>'}]])
  await pg.evaluate("location.hash='kanri'");await pg.wait_for_timeout(700);await pg.click('#axSOn');await pg.click('#askY');await pg.wait_for_selector('#axSOff')
  s=await pg.evaluate("window.__MOCK.docs.get('meta/admin').survey");assert s['on']
  await pg.evaluate("i=>window.__MOCK.docs.set('ask/x2',{r:i,a:['まあまあ','工房','とくにない'],x:'<img src=x onerror=alert(1)>'})",s['id'])
  await pg.click('#axSR');await pg.wait_for_selector('.svb');t=await pg.inner_text('#admw');assert '読み直す（1人）' in t and 'src=x' in t and '<b>' not in t
  await pg.click('#axSOff');await pg.wait_for_selector('#axSOn');assert not (await pg.evaluate("window.__MOCK.docs.get('meta/admin').survey"))['on'];print('admin errors',e);assert not e;await ctx.close()
  # つながらないとき
  ctx,pg,e=await mk(b,'n1',docs=[],box=True);await ctx.route('**/firebase-app.js',lambda r:r.abort());await pg.goto(U);await pg.wait_for_selector('.gate .gbox button',timeout=20000)
  assert 'つながりません' in await pg.inner_text('.gate');await pg.wait_for_timeout(400);await pg.screenshot(path=f'{OUT}/fail.png');await ctx.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(user(b,'sp',(393,852)),user(b,'small',(320,568)),rest(b));await b.close()
asyncio.run(main())
