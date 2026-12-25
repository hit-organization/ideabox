# アイデアのその後：貼った本人だけが進められる／芽は書かなくてもよい・試したとできたは書く／1段ずつ／返信の数に入らない／できた紙は金の星／ほかの人にも見える／案内の字が重ならない
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
def post(n,by,st,t='学食の列が、外から見えたら'):
  return [f'board/{n}',{'key':'i'+n,'ij':json.dumps({'id':'i'+n,'genre':'ideal','mode':'text','text':t,'date':1}),'by':by,'t':1798100000000,'rx':{'like':3},'aiSeen':{},'reps':[{'by':'u:zz','text':'ほしい','t':5}]+[{'by':by,'text':f'<b>報告{k}</b>','t':10+k,'k':f'g{k}'} for k in range(1,st+1)]}]
G="JSON.parse(JSON.stringify(window.__MOCK.docs.get('board/p1').reps.filter(r=>/^g[123]$/.test(r.k||''))))"
SEC="[...document.querySelectorAll('#tin .sec')].map(e=>e.textContent).find(t=>t.startsWith('返信'))"
FIT="[...document.querySelectorAll('.gwt li,.gwb,.gwl p')].every(e=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+.5})&&[...document.querySelectorAll('.gwt li')].every((e,i,L)=>!i||L[i-1].getBoundingClientRect().right<=e.getBoundingClientRect().left+.5)"
async def club(pg):
  await enter(pg);await pg.wait_for_function("window.IBS&&IBS.on&&IB.club&&IB.club.board().length");await pg.evaluate("location.hash='club'");await pg.wait_for_timeout(1500)
async def author(b,n,vp):
  ctx,pg,e=await mk(b,'u1',docs=[['members/u1',{'t':1}],post('p1','u:u1',0),post('p2','u:zz',2)],vp=vp,box=True);await club(pg)
  assert await pg.locator('.gws').all_inner_texts()==['試した'];assert await pg.evaluate("IBBox.sky.n>=0&&IBGrow.done().length")==0
  await pg.evaluate("IB.club.open('p2')");assert not await pg.locator('#gwB').count(),'ほかの人の紙を進められる';assert await pg.inner_text('.gwt .on')=='試した' and '報告2' in await pg.inner_text('#tin') and not await pg.locator('.gwl b').count() and await pg.evaluate(f"(()=>{{const r=IB.club.board().find(p=>p.id==='p2').reps;IB.club.open('p2');return r.length>=3&&{SEC}==='返信 '+(r.length-2)}})()");assert await pg.evaluate(FIT),n
  await pg.evaluate("IB.club.open('p1')");assert not await pg.locator('.gwt').count(),'種のときは段を出さない'
  await pg.click('#gwB');await pg.click('#gwGo');assert [r['k'] for r in await pg.evaluate(G)]==['g1'];assert await pg.inner_text('.gwt .on')=='芽'
  await pg.click('#gwB');assert await pg.is_disabled('#gwGo'),'試したは、書かないと残せない';await pg.click('.gwp .wdx');assert len(await pg.evaluate(G))==1
  await pg.click('#gwB');await pg.fill('#gwT','紙の札で\nためした');await pg.click('#gwGo');assert (await pg.evaluate(G))[-1]['text']=='紙の札で ためした' and await pg.evaluate(FIT)
  await pg.screenshot(path=f'{OUT}/grow_{n}.png')
  await pg.click('#gwB');await pg.fill('#gwT','入口に置いた');await pg.click('#gwGo');assert await pg.evaluate("IBGrow.done().length")==0,'着く前に星が出ている'
  await pg.click('#gwSky');await pg.wait_for_function("!location.hash&&IBGrow.done().map(x=>x.id).join()==='ip1'",timeout=15000);await pg.wait_for_timeout(2500);assert await pg.evaluate("IBBox.sky.n")>=1
  g=await pg.evaluate(G);assert [r['k'] for r in g]==['g1','g2','g3'] and all(r['by']=='u:u1' for r in g)
  await pg.evaluate("location.hash='club'");await pg.wait_for_timeout(1500);assert sorted(await pg.locator('.gws').all_inner_texts())==['できた','試した'] and await pg.locator('.post.gdone').count()==1
  await pg.evaluate("IB.club.open('p1')");assert not await pg.locator('#gwB').count();print(n,'errors',e);assert not e;await ctx.close()
async def other(b):
  ctx,pg,e=await mk(b,'u2',docs=[['members/u2',{'t':1}],post('p1','u:u1',3)],box=True);await enter(pg);await pg.wait_for_function("IBS.on&&IBGrow.done().length===1&&IBBox.sky.n===1",timeout=25000)
  await club(pg);await pg.evaluate("IB.club.open('p1')");assert await pg.inner_text('.gwt .on')=='できた' and not await pg.locator('#gwB').count();assert not e,e;await ctx.close();print('other errors []')
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(author(b,'sp',(393,852)),author(b,'small',(320,568)),other(b));await b.close()
asyncio.run(main())
