# 総選挙：開票を見る前に1位が出ない／投票しても見ていたカードのまま／長い文は押すと全部読める／夜のAI部員の絵が出る
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
G=['trouble','ideal','trend','news','other']
W=['傘を貸し出す箱','学食の空席マップ','朝だけ開く図書室','ねこの出席確認','長い文の紙。'*40]
D=[['members/u1',{'t':1}]]+[[f'board/b{i}',{'key':f'k{i}','ij':json.dumps({'id':f'k{i}','genre':G[i],'mode':'text','text':W[i],'date':'2027.1.1'}),'by':f'u:p{i}','t':1798000000000-i,'rx':{},'reps':[],'aiSeen':{}}] for i in range(5)]
def clock(t): return "(()=>{const O=Date,k=new O(%s).getTime()-O.now();window.Date=class extends O{constructor(...a){a.length?super(...a):super(O.now()+k)}static now(){return O.now()+k}}})();"%t
async def go(b,t):
  ctx,pg,errs=await mk(b,'u1',docs=D,vp=(393,740),box=True);await ctx.add_init_script(clock(t));await enter(pg)
  await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'));location.hash='club'");await pg.wait_for_timeout(1800);return ctx,pg,errs
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    ctx,pg,errs=await go(b,'2027,0,20,1,15')
    await pg.evaluate("document.querySelector('#ctabs [data-t=m]').click()");await pg.wait_for_timeout(1200)
    n=await pg.evaluate("[...document.querySelectorAll('.msl')].map(i=>i.naturalWidth)");print('sleep',n);assert len(n)==3 and all(n)
    await pg.evaluate("document.querySelector('#ctabs [data-t=e]').click()");await pg.wait_for_timeout(700)
    print('cards',await pg.evaluate("[...document.querySelectorAll('.cand .mt')].map(x=>x.textContent.slice(0,8))"))
    assert await pg.evaluate("document.querySelectorAll('.cand').length")==5
    assert await pg.evaluate("(()=>{const m=document.querySelector('.cand .mini.more');const a=m.offsetHeight;m.click();return m.offsetHeight>a})()")
    await pg.evaluate("document.querySelector('#eR').click()");await pg.wait_for_timeout(900);x=await pg.evaluate("document.querySelector('#eCar').scrollLeft");assert x>100
    await pg.evaluate("document.querySelectorAll('.vbtn')[1].click()");await pg.wait_for_timeout(700)
    y=await pg.evaluate("document.querySelector('#eCar').scrollLeft");print('scroll',x,y);assert abs(x-y)<4 and await pg.evaluate("!!document.querySelector('.cand.voted')")
    print('errors',errs);assert not errs;await ctx.close()
    ctx,pg,errs=await go(b,'2027,0,25,12,30')
    await pg.evaluate("document.querySelector('#ctabs [data-t=e]').click()");await pg.wait_for_timeout(700)
    assert not await pg.evaluate("!!document.querySelector('.yaru,.hofi')"),'開票前に1位が見えている'
    await pg.evaluate("document.querySelector('#eOpen').click()");await pg.wait_for_selector('#eClose',timeout=90000)
    await pg.evaluate("document.querySelector('#eClose').click()");await pg.wait_for_timeout(1500)
    assert await pg.evaluate("!!document.querySelector('.yaru')&&!!document.querySelector('.hofi')")
    print('errors',errs);assert not errs;await b.close()
asyncio.run(main())
