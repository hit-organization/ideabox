# 出勤カード（星空）：日数・星の数・ごほうびの文が正しい／メダルは1回だけ／1画面に収まる・押す所44px以上／記録を開く・閉じる／今日の1枚が引ける・2回は引けない／前の見た目（?sky=0）は今までのカード
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
def ini(n,x=''):return "if(!localStorage.getItem('t.s')){localStorage.setItem('t.s','1');localStorage.setItem('ideabox.stamptest','1');%slocalStorage.setItem('ideabox.medal',JSON.stringify({n:100,total:100}));const f=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'),L=[];for(let i=1;i<%d;i++){const d=new Date();d.setDate(d.getDate()-i);L.unshift(f(d))}localStorage.setItem('ideabox.stamp',JSON.stringify({days:L,gold:0,rest:[]}))}"%(x,n)
T="s=>document.querySelector(s).textContent";N="IB.medal.get().n"
async def one(b,vp,n,on,line,md):
  c,pg,e=await mk(b,'u1',[['members/u1',{'t':1}]],vp=vp,box=True);await c.add_init_script(ini(n));await enter(pg);await pg.wait_for_selector('#stc.on',timeout=15000);await pg.wait_for_timeout(3000)
  assert await pg.evaluate(T,'.ngn b')==str(n) and await pg.locator('.ngs .on').count()==on and await pg.locator('.ngs i').count()==7
  assert await pg.evaluate(T,'.ngr')==line,await pg.evaluate(T,'.ngr');assert await pg.evaluate(N)==100+md,await pg.evaluate(N)
  r=await pg.evaluate("(()=>{const q=[...document.querySelectorAll('.ngc>*:not(.ngk,.ngf)')].map(e=>[e.className,e.getBoundingClientRect()]).filter(([,r])=>r.height),bad=q.filter(([k,r])=>r.left<0||r.right>innerWidth||r.top<0||r.bottom>innerHeight||(/ng[xgm]$/.test(k)&&r.height<44)).map(x=>x[0]);const v=q.filter(([k])=>k!=='ngx');for(let i=1;i<v.length;i++)if(v[i][1].top<v[i-1][1].bottom-1)bad.push(v[i][0]+'重なり');if(document.querySelector('.ngr').getBoundingClientRect().height>34)bad.push('2行');return bad})()");assert not r,(vp,r)
  await pg.screenshot(path=f'{OUT}/card_{vp[0]}_{n}.png')
  await pg.click('.ngm');assert await pg.locator('.ngc7 .on').count()>=1 and '通算 %d日'%n in await pg.evaluate(T,'.ngk');await pg.click('.ngx');assert await pg.locator('.ngk').is_hidden() and await pg.locator('#stc.on').count()==1
  await pg.click('.ngx');assert not await pg.locator('#stc.on').count()
  await pg.evaluate("IB.openStamp()");assert await pg.evaluate(T,'.ngr')==('次の1枚は、金の1枚です' if on==7 else f'あと{7-on}日で、金の1枚');assert await pg.evaluate(N)==100+md
  await pg.click('.ngg');await pg.wait_for_selector('#reader.on',timeout=20000);await pg.evaluate("IB.openStamp()");assert await pg.locator('.ngg').is_disabled()
  print(vp,n,'errors',e);assert not e;await c.close()
async def old(b):
  c,pg,e=await mk(b,'u1',[['members/u1',{'t':1}]],box=True);await c.add_init_script(ini(3));await enter(pg,U+'?sky=0');await pg.wait_for_selector('#stc.on',timeout=15000);assert await pg.locator('.tcbox').is_visible() and not await pg.locator('.ngc').count();print('old errors',e);assert not e;await c.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(one(b,(390,844),3,3,'ガチャ券をもらいました',5),one(b,(320,568),7,7,'金の1枚をもらいました',20),one(b,(1280,720),11,4,'メダル25枚をもらいました',25),old(b));await b.close()
asyncio.run(main())
