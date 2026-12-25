# 引いた紙に一言返す：えらぶ・書く → 書いた人だけの置き場に入る → 書いた人のホームに出る → 開く・消す・育てる
import asyncio,json
from ibtest import *
from playwright.async_api import async_playwright
P=lambda i,t,**k:{'id':i,'genre':'trouble','mode':'text','text':t,'date':'2026.12.24',**k}
A=P('uA1','傘を忘れた日に、1日だけ借りられたら')
def init(L,got=None):
  return "if(!localStorage.getItem('t.s')){localStorage.setItem('t.s','1');localStorage.setItem('ideabox.v1',%s);}"%json.dumps(json.dumps(L))
CLR="document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))"
V="JSON.parse(localStorage.getItem('ideabox.v1'))"
W="[...__MOCK.docs.keys()].filter(k=>k.startsWith('words/'))"
def ck(c,m):
  if not c: raise AssertionError(m)
async def ready(b,uid,docs,L,vp):
  ctx,pg,errs=await mk(b,uid,docs,vp=vp,box=True);await ctx.add_init_script(init(L));await enter(pg);await pg.wait_for_timeout(1500);await pg.evaluate(CLR);return ctx,pg,errs
async def sender(b,n,vp):
  docs=[['ideas/uA1',{'ij':json.dumps(A),'genre':'trouble','by':'writer','t':1798000000000}]]
  ctx,pg,errs=await ready(b,'me1',docs,[],vp)
  # はじまりの紙には返せない
  await pg.evaluate("localStorage.setItem('ideabox.gotx',JSON.stringify(['uA1']))");await pg.evaluate("document.querySelector('#drawBtn').click()")
  await pg.wait_for_selector('#reader.on',timeout=15000);await pg.wait_for_timeout(2200);ck(await pg.inner_text('#rSay')=='もう一枚','はじまりの紙')
  await pg.click('#rClose');await pg.evaluate("localStorage.setItem('ideabox.gotx',JSON.stringify(IB.SAMPLES.map(x=>x.id)))")
  await pg.evaluate("document.querySelector('#drawBtn').click()");await pg.wait_for_selector('#reader.on',timeout=15000);await pg.wait_for_timeout(2500)
  await pg.screenshot(path=f'{OUT}/word_{n}_1.png');ck(await pg.inner_text('#rSay')=='一言返す','返せる紙')
  await pg.click('#rSay');ck(await pg.is_disabled('#wdSend'),'空では送れない')
  await pg.click('.wdk button >> nth=1');ck(not await pg.is_disabled('#wdSend'),'えらんだら送れる');await pg.wait_for_timeout(200);await pg.screenshot(path=f'{OUT}/word_{n}_2.png')
  await pg.fill('#wdT','あ'*60);ck(await pg.input_value('#wdT')=='あ'*40,'40字まで');ck(await pg.locator('.wdk [aria-pressed=true]').count()==0,'書いたら選択は外れる')
  await pg.fill('#wdT','正門の傘立て、\n使えそう <b>');await pg.click('#wdSend');await pg.wait_for_timeout(620);await pg.screenshot(path=f'{OUT}/word_{n}_3.png');await pg.wait_for_timeout(1800)
  k=[x for x in await pg.evaluate('[...__MOCK.docs.keys()]') if x.startswith('wd/')];ck(len(k)==1 and k[0].startswith('wd/uA1/w/') and 'me1' not in k[0] and await pg.evaluate(W)==[],'置き場（だれが返したかは残らない）');d=await pg.evaluate('k=>__MOCK.docs.get(k)',k[0]);ck(sorted(d)==['t','x'] and d['x']=='正門の傘立て、 使えそう <b>',d)
  ck(await pg.evaluate("(()=>{const o=%s.find(x=>x.kind=='drawn'&&x.from=='uA1');return o&&o.said})()"%V)==1,'1回だけ');ck(await pg.is_hidden('#wdSlip'),'返した人には出ない')
  await ctx.close();return errs
async def writer(b,n,vp):
  docs=[['ideas/uA1',{'ij':json.dumps(A),'genre':'trouble','by':'writer','t':1798000000000}],
   ['words/writer/w/uA1_a',{'k':'uA1','x':'正門の傘立て、使えそう <img src=x onerror=window.PWN=1>','t':1}],['words/writer/w/uA1_b',{'k':'uA1','x':'わたしも困ってる','t':2}],['words/writer/w/uZZ_b',{'k':'uZZ','x':'もうない紙','t':3}],['words/other/w/uB_b',{'k':'uA1','x':'別の人あて','t':3}]]
  ctx,pg,errs=await ready(b,'writer',docs,[{**A,'kind':'mine','memo':'ひみつのメモ'}],vp)
  ck('2つ' in await pg.inner_text('#wdSlip'),'届いた数');await pg.screenshot(path=f'{OUT}/word_{n}_4.png')
  await pg.evaluate("document.querySelector('.betc').click()");await pg.wait_for_timeout(600);await pg.screenshot(path=f'{OUT}/word_{n}_menu.png')
  ck(await pg.evaluate("getComputedStyle(document.querySelector('#wdSlip')).opacity")=='0','メニューの上に一言の紙が重ならない')
  await pg.click('.bclose');await pg.wait_for_function("getComputedStyle(document.querySelector('#wdSlip')).opacity==='1'",timeout=9000)   # 閉じたら一言の紙が戻る
  await pg.click('#wdSlip');await pg.wait_for_timeout(700);await pg.screenshot(path=f'{OUT}/word_{n}_5.png')
  ck('正門' in await pg.inner_text('.wdw') and not await pg.evaluate('window.PWN') and await pg.locator('.wdw img').count()==0,'一言')
  await pg.click('#wdNext');await pg.wait_for_timeout(300);ck(await pg.inner_text('.wdw')=='わたしも困ってる','次');ck(await pg.locator('#wdNext').count()==0,'次はない')
  ck(sorted(await pg.evaluate(W))==['words/other/w/uB_b','words/writer/w/uZZ_b'],'開いたら置き場から消える');ck(await pg.is_hidden('#wdSlip'),'ホームの紙も消える')
  await pg.click('#wdDel');await pg.click('#wdDel');await pg.wait_for_timeout(300);ck(len(await pg.evaluate(V+"[0].words"))==1,'消す')
  # 保管庫にも残る → 開く → 育てる
  await pg.evaluate("location.hash='vault'");await pg.wait_for_timeout(1800);await pg.click('#vout .mini');await pg.wait_for_timeout(700);ck(await pg.locator('.wdi').count()==1,'保管庫');await pg.screenshot(path=f'{OUT}/word_{n}_6.png')
  await pg.click('.wdi');await pg.wait_for_timeout(500);await pg.click('#wdGrow');await pg.wait_for_timeout(500);ck('正門' in await pg.inner_text('.wdn'),'育てる');await pg.screenshot(path=f'{OUT}/word_{n}_7.png')
  await pg.fill('#etx','正門の傘立てで、1日だけ傘を借りられたら');await pg.click('#sSave');await pg.wait_for_timeout(600)
  j=json.loads(await pg.evaluate("__MOCK.docs.get('ideas/uA1').ij"));ck(j['text'].startswith('正門の') and not {'memo','words'}&set(j),j)
  ck(len(await pg.evaluate(V+"[0].words"))==1 and await pg.evaluate(V+"[0].memo")=='ひみつのメモ','自分の側には残る')
  await ctx.close();return errs
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();S=(('sp',(390,844)),('small',(375,620)),('pc',(1280,720)))
    r=await asyncio.gather(*(f(b,n,v) for n,v in S for f in (sender,writer)));print('errors',sum(r,[]));await b.close()
asyncio.run(main())
