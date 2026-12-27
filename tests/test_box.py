# 箱の中身：部員の紙が見本より先に出る／見本には「見本」と付く／300枚より前の紙も引ける・一言も返せる／日が変わると場所がずれる／150枚より前の「できた」の紙が部室と空に残る・消されたら消える
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
N=1798178400000;H=3600000
J=lambda i:json.dumps({'id':i,'genre':'ideal','mode':'text','text':'紙その'+i},ensure_ascii=False)
I=lambda n,a=0:[[f'ideas/i{k:04}',{'t':N-k*H,'ij':J(f'i{k:04}'),'genre':'ideal'}] for k in range(a,n)]
M=['members/u1',{'t':1}]
PK="(n=>{const c={m:0,s:0,o:0};for(let k=0;k<n;k++){const p=pick();c[p.sample?'s':IBS.old().some(x=>x.id===p.id)?'o':'m']++}return c})"
GOT="ids=>localStorage.setItem('ideabox.gotx',JSON.stringify(ids))"
async def one(b):
  c,pg,e=await mk(b,'u1',[M]+I(5),box=True);await enter(pg)
  assert await pg.evaluate(PK+'(600)')=={'m':600,'s':0,'o':0}
  await pg.evaluate("document.querySelector('#drawBtn').click()");await pg.wait_for_selector('#reader.on',timeout=20000);await pg.wait_for_function("/部員の紙は あと4枚/.test(document.body.innerText)",timeout=15000);assert not await pg.locator('#sheet .smp').count()
  await pg.click('#rClose');await pg.wait_for_timeout(1200);await pg.evaluate(GOT,[f'i{k:04}' for k in range(5)])
  assert await pg.evaluate(PK+'(200)')=={'m':0,'s':200,'o':0}
  await pg.evaluate("document.querySelector('#drawBtn').click()");await pg.wait_for_selector('#reader.on',timeout=20000);await pg.wait_for_timeout(1500);assert "見本の紙です" not in await pg.inner_text("body") # 見本の印は紙に付いている。同じことを二重に出さない
  assert await pg.inner_text('#sheet .smp')=='見本';await pg.screenshot(path=f'{OUT}/box_sample.png');print('sample errors',e);assert not e;await c.close()
async def deep(b):
  c,pg,e=await mk(b,'u1',[M,['own/i_i0305',{'p':'u1','c':'i','k':'i0305'}]]+I(345),box=True);await enter(pg);await pg.wait_for_function("IBS.old().length>10")
  o=await pg.evaluate("IBS.old().map(x=>x.id)");assert o[0]=='i0300' and len(o)>=19 and 'i0305' not in o,o # 自分の紙は出ない
  r=await pg.evaluate(PK+'(1000)');assert 170<r['o']<330 and not r['s'],r
  assert await pg.evaluate("IBS.canSay('i0301')&&IBS.say('i0301','いいね').then(()=>[...window.__MOCK.docs.keys()].some(k=>k.startsWith('wd/i0301/w/')))")
  # その日の20枚を引き終わると、続きが出る。ぜんぶ終わったら見本
  await pg.evaluate(GOT,[f'i{k:04}' for k in range(320)]);await pg.evaluate('pick()');await pg.wait_for_function("IBS.old().some(x=>x.id==='i0325')");assert (await pg.evaluate(PK+'(100)'))['s']==0
  d=await pg.evaluate("JSON.parse(localStorage.getItem('ideabox.dig'))");assert d['n'] and d['s']==N-299*H,d
  # 次の日は、続きから
  await pg.evaluate("localStorage.setItem('ideabox.dig',JSON.stringify({...JSON.parse(localStorage.getItem('ideabox.dig')),d:'きのう',n:%d}))"%(N-319*H));await pg.reload();await pg.wait_for_function("window.IBS&&IBS.old&&IBS.old().length>10",timeout=15000);assert await pg.evaluate("IBS.old()[0].id")=='i0320'
  print('deep errors',e);assert not e;await c.close()
async def fin(b):
  B=[[f'board/b{k:04}',{'t':N-k*H,'key':f'b{k:04}','ij':J(f'b{k:04}'),'by':'n:x','rx':{},'aiSeen':{},'reps':[{'by':'n:x','text':'できた物','t':N-k*H+9,'k':'g3'}] if k in(170,199) else []}] for k in range(200)]
  c,pg,e=await mk(b,'u1',[M]+B,box=True);await enter(pg);await pg.wait_for_function("IB.club.board().length===152",timeout=15000)
  assert await pg.evaluate("IBGrow.done().map(x=>x.id)")==['b0170','b0199'];await pg.evaluate("location.hash='club'");await pg.wait_for_function("document.querySelector('#posts').textContent.includes('紙そのb0170')",timeout=15000)
  # 開いて反応しても、新しい紙として作り直さない（元の紙にだけ足す）
  await pg.evaluate("(()=>{const B=IB.club.board(),p=B.find(x=>x.id==='b0170');p.rx.like=1;IB.club.save(B)})()");await pg.wait_for_timeout(500)
  x=await pg.evaluate("window.__MOCK.docs.get('board/b0170')");assert x['rx'].get('like',0)>=1 and [r['text'] for r in x['reps'] if not r['by'].startswith('c:')]==['できた物'] and x['by']=='n:x',x
  assert await pg.evaluate("IBGrow.done().length")==2
  await pg.evaluate("window.__MOCK.docs.delete('board/b0170');window.__MOCK.ls.forEach(l=>l.r.id==='b0170'&&l.cb({id:'b0170',exists:()=>false,data:()=>undefined}))");await pg.wait_for_function("IB.club.board().length===151")
  assert await pg.evaluate("JSON.parse(localStorage.getItem('ideabox.fin')).ids")==['b0199'];print('fin errors',e);assert not e;await c.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(one(b),deep(b),fin(b));await b.close()
asyncio.run(main())
