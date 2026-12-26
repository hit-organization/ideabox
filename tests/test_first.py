# 配る前の総点検（2026-12-26）で直した所：小さいスマホで引いた紙のボタンが切れない／空の部室から紙を貼るまで／知らせがボタンに重ならない／工房の選び方が画面に収まる／合成の名前が途中で切れない／出勤カードが部屋の上に出ない／部品屋の札が全部見える
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
MINE="if(!localStorage.getItem('ideabox.v1'))localStorage.setItem('ideabox.v1',JSON.stringify([{id:'m1',genre:'trouble',mode:'text',text:'一人暮らしで自炊が続かない',kind:'mine',t:Date.now()-9e7},{id:'m2',genre:'ideal',mode:'text',text:'空きコマに集まる場所',kind:'mine',t:Date.now()-8e7}]))"
B="(q=>{const r=document.querySelector(q).getBoundingClientRect();return [r.top,r.bottom]})"
async def one(b,vp):
  c,pg,e=await mk(b,'u1',[['members/u1',{'t':1}]],vp=vp,box=True);await c.add_init_script(MINE);H=vp[1];await enter(pg);await pg.wait_for_timeout(1200)
  await pg.click('.bxh .bacts [data-go="#drawBtn"]');await pg.wait_for_selector('#reader.on',timeout=15000);await pg.wait_for_timeout(2200)
  r=await pg.evaluate(B+"('#reader .racts')");assert r[1]<=H,(vp,r);assert await pg.evaluate("!document.querySelector('#toast').innerText.includes('見本')||getComputedStyle(document.querySelector('#toast')).opacity=='0'")
  await pg.click('#rClose');await pg.wait_for_timeout(500);await pg.evaluate("location.hash='club'");await pg.wait_for_selector('#egoV');await pg.wait_for_timeout(900);r=await pg.evaluate("(()=>{const r=document.querySelector('#egoV').getBoundingClientRect();return Math.abs(r.left+r.right-innerWidth)})()");assert r<6,(vp,'まんなか',r)
  await pg.click('#egoV');await pg.wait_for_selector('#vault.on');await pg.wait_for_timeout(1300);await pg.click('#vault .mini');await pg.wait_for_timeout(600);await pg.click('#sShare');await pg.wait_for_timeout(700)
  t=await pg.evaluate(B+"('#toast')");y=await pg.evaluate(B+"('#pvtray')");assert t[1]<=y[0]+1,(vp,'知らせが重なる',t,y)
  await pg.evaluate("document.querySelector('#pview').classList.remove('on');location.hash='club'");await pg.wait_for_selector('#posts .mini');assert not await pg.locator('#egoV').count()
  await pg.evaluate("location.hash='lab'");await pg.wait_for_timeout(1400)
  for m in('1枚だけ自分で選ぶ','2枚とも機械にまかせる'):
    await pg.click('#lgmB');await pg.wait_for_timeout(350);await pg.locator('#gsheet').get_by_text(m).click();await pg.wait_for_timeout(400);r=await pg.evaluate("[...document.querySelectorAll('.gsel2 .gbtn')].map(x=>x.getBoundingClientRect()).map(r=>[r.left,r.right,r.bottom])");assert r and all(x[0]>=0 and x[1]<=vp[0] and x[2]<=H for x in r),(vp,m,r)
  await pg.click('#lever');await pg.wait_for_selector('#fsheet .ftl',timeout=15000);t=await pg.inner_text('#fsheet .ftl');assert '一人暮' not in t or '一人暮らし' in t,t
  assert not e,e;print(vp,'errors',e);await c.close()
async def rest(b):
  c,pg,e=await mk(b,'u1',[['members/u1',{'t':1}]],vp=(1280,720),box=True);await enter(pg);await pg.wait_for_timeout(1200);await pg.evaluate("document.querySelector('#shopB').click()");await pg.wait_for_selector('.shop2');await pg.wait_for_timeout(1200);await pg.mouse.click(640,360);await pg.wait_for_selector('.shtab',state='visible');await pg.wait_for_timeout(1200)
  r=await pg.evaluate("(()=>{const t=document.querySelector('.shtabs');const r=t.getBoundingClientRect();return [t.scrollWidth,t.clientWidth,r.left,innerWidth-r.right]})()");assert r[0]<=r[1]+1 and r[2]>=0 and abs(r[2]-r[3])<6,r;await pg.screenshot(path=OUT+'/first_shop.png');await c.close()
  c,pg,e=await mk(b,'u2',[['members/u2',{'t':1}]],box=True);await c.add_init_script("localStorage.setItem('ideabox.stamptest','1')");await c.add_init_script("if(!sessionStorage.k){sessionStorage.k=1;const t=setInterval(()=>{if(window.IB&&IB.openStamp){clearInterval(t);location.hash='club'}},30)}");await pg.goto(U);await pg.wait_for_selector('#club.on',timeout=9000);await pg.wait_for_timeout(5000);assert not await pg.locator('.stc.on').count(),'部屋の上に出勤カード'
  await pg.evaluate("location.hash=''");await pg.wait_for_selector('.stc.on',timeout=8000);print('rest errors',e);assert not e;await c.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(one(b,(390,844)),one(b,(320,568)),one(b,(1536,784)),rest(b));await b.close()
asyncio.run(main())
