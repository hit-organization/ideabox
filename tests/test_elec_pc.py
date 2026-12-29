# 総選挙：「まだ投票してない」のお知らせは、しめきり（25日昼12時）の2日前から当日の昼まで／パソコンで紙も題名も切れない
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
G=['trouble','ideal','trend','news','other']
W=['傘を貸し出す箱','学食の空席マップ','朝だけ開く図書室','ねこの出席確認','長い文の紙。'*40]
D=[['members/u1',{'t':1}]]+[[f'board/b{i}',{'key':f'k{i}','ij':json.dumps({'id':f'k{i}','genre':G[i],'mode':'text','text':W[i],'date':'2027.1.1'}),'by':f'u:p{i}','t':1798000000000-i,'rx':{},'reps':[],'aiSeen':{}}] for i in range(5)]
def clock(t): return "(()=>{const O=Date,k=new O(%s).getTime()-O.now();window.Date=class extends O{constructor(...a){a.length?super(...a):super(O.now()+k)}static now(){return O.now()+k}}})();"%t
async def go(b,t,docs=None):
  ctx,pg,errs=await mk(b,'u1',docs=docs or D,vp=(393,740),box=True);await ctx.add_init_script(clock(t));await enter(pg)
  await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'));location.hash='club'");await pg.wait_for_timeout(1800);return ctx,pg,errs
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    async def news(d,h,want):
      ctx,pg,errs=await go(b,f'2027,0,{d},{h},0');await pg.goto(U);await pg.wait_for_timeout(1500);await pg.evaluate("document.querySelector('#mdc').click()");await pg.wait_for_timeout(900)
      t=await pg.evaluate("(document.body.innerText.match(/総選挙(あと|、今日)[^！]*！/)||[])[0]||''");print('お知らせ',d,h,t);assert bool(t)==want,(d,h,t);await ctx.close()
    async def wide(w):
      ctx,pg,errs=await go(b,'2027,0,20,12,0');await pg.set_viewport_size({'width':w,'height':768});await pg.wait_for_selector('#posts>*',timeout=15000);await pg.evaluate("document.querySelector('#ctabs [data-t=e]').click()");await pg.wait_for_selector('.cand',timeout=15000);await pg.wait_for_timeout(900)
      m=await pg.evaluate("(()=>{const s=document.querySelector('.stg2'),v=[...s.children].filter(e=>e.matches('.curt,.beam,.flr')&&getComputedStyle(e).display!=='none').length,r=document.querySelector('#club .rbody');return [getComputedStyle(s).overflowY,v,r.scrollWidth-r.clientWidth]})()");print('枠',w,m);assert m==['visible',0,0],m
      for i in range(3):
        k=await pg.evaluate("(()=>{const k={left:0,right:innerWidth};for(let e=document.querySelector('#eCar');e;e=e.parentElement)if(getComputedStyle(e).overflowX!=='visible'&&e!==document.documentElement&&e!==document.body){const r=e.getBoundingClientRect();k.left=Math.max(k.left,r.left);k.right=Math.min(k.right,r.right)}const R=[...document.querySelectorAll('.cand')].map(c=>c.getBoundingClientRect()).filter(r=>r.right>k.left+3&&r.left<k.right-3);return [R.length,R.every(r=>r.left>=k.left-1&&r.right<=k.right+1),R.some(r=>Math.abs((r.left+r.right)/2-innerWidth/2)<4)]})()")
        print('横',w,i,k);await pg.screenshot(path=OUT+f'/elec_{w}_{i}.png');assert k[1] and k[2],(w,i,k);await pg.evaluate("document.querySelector('#eR').click()");await pg.wait_for_timeout(900)
      await ctx.close()
    await asyncio.gather(news(5,10,False),news(20,10,False),news(23,10,True),news(25,9,True),news(25,13,False),news(30,10,False));await asyncio.gather(wide(1000),wide(1366)),await asyncio.gather(wide(1920),wide(390))
    await b.close()
asyncio.run(main())
