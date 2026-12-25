# 困った紙を知らせる：引いた紙と部室から送れる／番号も時刻も入らない／自分の画面から消える・返信のことなら消えない／2回目は送れない／見本と自分の紙には出ない／管理者だけに並び、紙・返信を消す・残すができる
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
N=1798178400000
J=lambda i,t:json.dumps({'id':i,'genre':'ideal','mode':'text','text':t,'title':''},ensure_ascii=False)
B=lambda i,t,reps=[]:[f'board/{i}',{'t':N,'key':i,'ij':J(i,t),'by':'n:zz','rx':{},'aiSeen':{},'reps':reps}]
R=[{'by':'n:q1','text':'ひどい返信','t':5},{'by':'n:q2','text':'ふつうの返信','t':6}]
D=[['ideas/p1',{'t':N,'ij':J('p1','困る紙'),'genre':'ideal'}],B('b1','部室の紙',R),B('b2','ふつうの紙')]
M=lambda u:[f'members/{u}',{'t':1}];W='memberonexyz'
FL="[...window.__MOCK.docs.entries()].filter(([k])=>k.startsWith('flag/')).map(x=>x[1])"
async def user(b,vp,n):
  c,pg,e=await mk(b,W,[M(W)]+D,vp=vp,box=True);await enter(pg)
  assert await pg.evaluate("document.querySelector('#bxFlag').hidden")
  await pg.evaluate("document.querySelector('#drawBtn').click()");await pg.wait_for_selector('#reader.on',timeout=20000);await pg.wait_for_function("!document.querySelector('#skip.on')",timeout=15000);await pg.wait_for_timeout(500)
  await pg.click('#rMore');await pg.wait_for_timeout(500);await pg.get_by_role('button',name='困った紙を知らせる').first.click();await pg.wait_for_selector('.fgp:not([hidden])')
  assert await pg.locator('.fgp .wdk button').count()==3 and await pg.locator('#fgGo').is_disabled()
  await pg.wait_for_timeout(400);assert await pg.evaluate("[...document.querySelectorAll('.fgp button')].every(b=>{const r=b.getBoundingClientRect();return r.height>=44&&r.left>=0&&r.right<=innerWidth})")
  await pg.click('.fgp [data-w=bad]');await pg.screenshot(path=f'{OUT}/flag_{n}.png');await pg.click('#fgGo');await pg.wait_for_selector('#fgEnd')
  assert await pg.evaluate(FL)==[{'c':'i','k':'p1','w':'bad'}] and await pg.evaluate("JSON.parse(localStorage.getItem('ideabox.v1')).filter(x=>x.kind==='drawn').every(x=>x.deleted)")
  assert not await pg.evaluate("[...window.__MOCK.docs.entries()].some(([k,v])=>k.startsWith('flag/')&&(k+JSON.stringify(v)).includes('%s'))"%W)
  await pg.click('#fgEnd');await pg.wait_for_timeout(900);assert not await pg.locator('#reader.on').count()
  # 部室：返信のことなら紙は残る。紙のことなら消える。2回目は送れない
  await pg.evaluate("location.hash='club'");await pg.wait_for_timeout(1500);await pg.evaluate("IB.club.open('b1')");await pg.wait_for_timeout(500);await pg.locator('#tFlag').scroll_into_view_if_needed();await pg.screenshot(path=f'{OUT}/flag_{n}_room.png');await pg.click('#tFlag')
  assert await pg.locator('.fgp .wdk button').count()==4;await pg.click('.fgp [data-w=rep]');await pg.click('#fgGo');await pg.click('#fgEnd');assert await pg.locator('#posts [data-p=b1]').count()==1
  await pg.click('#tFlag');assert await pg.locator('.fgp').is_hidden()
  await pg.evaluate("IB.club.open('b2')");await pg.wait_for_timeout(300);await pg.click('#tFlag');assert await pg.locator('.fgp .wdk button').count() in (3,4);await pg.click('.fgp [data-w=name]');await pg.click('#fgGo');await pg.click('#fgEnd');await pg.wait_for_timeout(500)
  assert not await pg.locator('#posts [data-p=b2]').count() and not await pg.locator('#tpage.on').count() and len(await pg.evaluate(FL))==3
  print(n,'errors',e);assert not e;await c.close()
async def none(b): # 見本には出ない。送れなかったら、紙は消えない
  c,pg,e=await mk(b,W,[M(W),B('b9','x')],box=True);await enter(pg);await pg.evaluate("document.querySelector('#drawBtn').click()");await pg.wait_for_selector('#reader.on',timeout=20000);await pg.wait_for_function("!document.querySelector('#skip.on')",timeout=15000)
  assert not await pg.evaluate("IBFlag.can(IB.current)");await pg.evaluate("document.querySelector('#rClose').click()");await pg.wait_for_timeout(800)
  await pg.evaluate("location.hash='club';IBS.flagSend=async()=>{throw new Error('permission-denied')};0");await pg.wait_for_timeout(1500);await pg.evaluate("IB.club.open('b9')");await pg.click('#tFlag');await pg.click('.fgp [data-w=etc]');await pg.click('#fgGo');await pg.wait_for_function("document.querySelector('#fgGo').textContent==='知らせる'&&!document.querySelector('#fgGo').disabled")
  assert await pg.evaluate("!localStorage.getItem('ideabox.flagged')");await c.close()
async def admin(b):
  F=[['flag/f1',{'c':'i','k':'p1','w':'bad'}],['flag/f2',{'c':'i','k':'p1','w':'bad'}],['flag/f3',{'c':'b','k':'b1','w':'rep'}],['flag/f4',{'c':'b','k':'b2','w':'etc'}],['flag/f5',{'c':'b','k':'mou','w':'etc'}]]
  c,pg,e=await mk(b,'k1',[M('k1'),['admins/k1',{'t':1}]]+D+[B('p1','困る紙')]+F,box=True);await enter(pg)
  await pg.wait_for_function("!document.querySelector('#bxFlag').hidden");assert await pg.inner_text('#bxFlag i')=='3枚' or await pg.evaluate("document.querySelector('#bxFlag i').textContent")=='3枚'
  await pg.click('.betc');await pg.wait_for_timeout(500);await pg.click('#bxFlag');await pg.wait_for_selector('.fgi');await pg.wait_for_timeout(500);assert await pg.locator('.fgi').count()==3 and '2人' in await pg.inner_text('.fgi >> nth=0');await pg.screenshot(path=f'{OUT}/flag_admin.png')
  T=lambda t:pg.locator('.fgi',has_text=t)
  await T('ひどい返信').locator('[data-f=rep] >> nth=0').click();await pg.click('#askY');await pg.wait_for_function("document.querySelectorAll('.fgr>div').length===1");await T('ふつうの返信').locator('[data-f=ok]').click();await pg.wait_for_function("document.querySelectorAll('.fgi').length===2")
  assert [r['text'] for r in await pg.evaluate("window.__MOCK.docs.get('board/b1').reps")]==['ふつうの返信']
  await T('ふつうの紙').locator('[data-f=ok]').click();await pg.wait_for_function("document.querySelectorAll('.fgi').length===1");assert await pg.evaluate("window.__MOCK.docs.has('board/b2')")
  await T('困る紙').locator('[data-f=del]').click();await pg.click('#askY');await pg.wait_for_function("!document.querySelector('.fgi')")
  assert await pg.evaluate("!window.__MOCK.docs.has('ideas/p1')&&!window.__MOCK.docs.has('board/p1')&&window.__MOCK.docs.has('board/b1')") and await pg.evaluate(FL)==[]
  await pg.wait_for_function("document.querySelector('#bxFlag').hidden");print('admin errors',e);assert not e;await c.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(user(b,(390,844),'sp'),user(b,(320,568),'small'),none(b),admin(b));await b.close()
asyncio.run(main())
