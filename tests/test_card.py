# 出勤カード（星空）：日数・星の数・ごほうびの文が正しい／メダルは1回だけ／1画面に収まる・押す所44px以上／記録を開く・閉じる／今日の1枚が引ける・2回は引けない／前の見た目（?sky=0）は今までのカード
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
def ini(n,x=''):return "if(!localStorage.getItem('t.s')){localStorage.setItem('t.s','1');localStorage.setItem('ideabox.stamptest','1');%slocalStorage.setItem('ideabox.medal',JSON.stringify({n:100,total:100}));const f=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'),L=[];for(let i=1;i<%d;i++){const d=new Date();d.setDate(d.getDate()-i);L.unshift(f(d))}localStorage.setItem('ideabox.stamp',JSON.stringify({days:L,gold:0,rest:[]}))}"%(x,n)
T="s=>document.querySelector(s).textContent";N="IB.medal.get().n"
# 空の絵を見て、北斗七星の場所で明るく光っている星を数える（P は本当の星の並びの比）
P=[(0.0, 0.275), (0.253, 0.0), (0.41, 0.215), (0.61, 0.421), (0.673, 1.0), (0.979, 0.886), (1.0, 0.139)]
LIT="(()=>{const v=document.querySelector('.ngv'),q=v.getContext('2d'),D=v.width/innerWidth,b=document.querySelector('.ngs').getBoundingClientRect(),P=%s;let w=b.width,h=b.height;const R=0.2795;if(w*R>h)w=h/R;else h=w*R;const x0=b.left+(b.width-w)/2,y0=b.top+(b.height-h)/2;return P.filter(([x,y])=>{const r=9*D,I=q.getImageData((x0+x*w)*D-r,(y0+y*h)*D-r,r*2,r*2).data;let k=0;for(let i=0;i<I.length;i+=4)if(I[i]+I[i+1]+I[i+2]>690)k++;return k>=D}).length})()"%json.dumps(P)
async def one(b,vp,n,on,line,md):
  c,pg,e=await mk(b,'u1',[['members/u1',{'t':1}]],vp=vp,box=True);await c.add_init_script(ini(n));await enter(pg);await pg.wait_for_selector('#stc.on',timeout=15000);await pg.wait_for_timeout(3000)
  assert await pg.evaluate(T,'.ngn b')==str(n) and await pg.evaluate("document.querySelector('.ngs').dataset.n")==str(on)
  for _ in range(30):
    L=await pg.evaluate(LIT)
    if L==on:break
    await pg.wait_for_timeout(300)
  await pg.wait_for_timeout(700);L=await pg.evaluate(LIT);assert L==on,(vp,n,L)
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
    b=await p.chromium.launch();await asyncio.gather(one(b,(390,844),3,3,'ガチャ券をもらいました',5),one(b,(320,568),7,7,'金の1枚をもらいました',20),one(b,(1280,720),11,4,'メダル25枚をもらいました',25),one(b,(390,844),13,6,'メダル40枚をもらいました',40),old(b));await b.close()
asyncio.run(main())
