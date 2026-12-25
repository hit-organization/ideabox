# 電波がないとき：つながらずに開いて入れた紙が、つながったら1枚だけ箱に入る／途中で切れたら「電波待ち」が出て、届いたら消える／返信や部室に貼るは止めて、字は消さない／消した紙・管理者が消した紙は入れ直さない／合言葉を聞かない
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
CLR="document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))"
I="[...window.__MOCK.docs.entries()].filter(([k])=>k.startsWith('ideas/')).map(([k,v])=>JSON.parse(v.ij).text).sort()"
UN="Object.keys(JSON.parse(localStorage['ideabox.unsent']||'{}')).length";T="document.querySelector('#toast').textContent"
SG="document.querySelector('#netS').hidden?'':document.querySelector('#netS').textContent"
M=[['members/u1',{'t':1}]]
async def post(pg,t):
  await pg.evaluate("document.querySelector('#postBtn').click()");await pg.wait_for_selector('#pad.on');await pg.fill('#tarea',t);n=await pg.evaluate('window.__n=(window.__n||0)');await pg.evaluate("window.__c||(window.__c=1,addEventListener('ib-posted',()=>window.__n++))");await pg.click('#pSend');await pg.wait_for_function(f'window.__n>{n}',timeout=20000)
async def cut(c):
  await c.unroute('https://www.gstatic.com/firebasejs/**');await c.route('https://www.gstatic.com/firebasejs/**',lambda r:r.abort())
async def join(c):
  await c.unroute('https://www.gstatic.com/firebasejs/**');await c.route('https://www.gstatic.com/firebasejs/**',lambda r:r.fulfill(path=MOCK+r.request.url.split('/')[-1].split('?')[0],content_type='text/javascript',headers={'Access-Control-Allow-Origin':'*'}))
async def opened(b,vp,n): # つながらずに開く
  c,pg,e=await mk(b,'u1',M,vp=vp,box=True);await c.add_init_script("try{localStorage.setItem('ib.member','1')}catch(e){}");await cut(c);await pg.goto(U);await pg.wait_for_function("window.IBS&&IBS.failed",timeout=15000);await pg.wait_for_timeout(1500);await pg.evaluate(CLR)
  assert not await pg.locator('.gate').count()
  await post(pg,'届かない所の紙');assert '電波が戻ったら' in await pg.evaluate(T),await pg.evaluate(T);r=await pg.evaluate(f'[{SG},{UN}]');assert r==['電波待ちの紙 1枚',1],r
  await pg.screenshot(path=f'{OUT}/net_{n}_1.png');await pg.wait_for_timeout(2800);await pg.screenshot(path=f'{OUT}/net_{n}_2.png')
  o=await pg.evaluate("(()=>{const h=s=>document.querySelector(s).getBoundingClientRect(),a=h('#netS');return ['.bnote','.bacts','.betc'].filter(s=>{const b=h(s);return a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom}).concat(a.left<0||a.right>innerWidth?['はみ出し']:[])})()");assert not o,o
  # 入れて、すぐ消した紙は、つながっても入れない
  await post(pg,'消した紙');assert await pg.evaluate(UN)==2;await pg.evaluate("(()=>{const x=JSON.parse(localStorage['ideabox.v1']).find(x=>x.text==='消した紙');IB.upd(x.id,y=>{y.deleted=true});})()");assert await pg.evaluate(UN)==1
  # 部室に貼る・返信は止める。字は残る
  await pg.evaluate("location.hash='club'");await pg.wait_for_timeout(1200)
  await pg.evaluate("IB.club.open(IB.club.board()[0].id)") if await pg.evaluate("IB.club.board().length") else None
  if await pg.locator('#tpage.on').count():
    await pg.fill('#rin','返したいこと');k=await pg.evaluate("JSON.stringify(IB.club.board())");await pg.click('#rgo');assert await pg.input_value('#rin')=='返したいこと' and '電波がない' in await pg.evaluate(T);assert k==await pg.evaluate("JSON.stringify(IB.club.board())");await pg.click('#tClose')
  # 電波が戻る：ホームで何もしていなければ、自分でつなぎ直して1枚だけ入る
  await join(c);await pg.evaluate("location.hash=''");await pg.wait_for_timeout(1200);await pg.evaluate("setTimeout(()=>dispatchEvent(new Event('online')),50);0");await pg.wait_for_function("window.IBS&&IBS.on",timeout=20000);await pg.wait_for_function(UN+"===0")
  assert await pg.evaluate(I)==['届かない所の紙'],await pg.evaluate(I);await pg.wait_for_function(T+".includes('箱に届きました')");assert await pg.evaluate(SG)==''
  print(n,'errors',[x for x in e if 'ERR_' not in x]);await c.close()
async def live(b): # 使っている途中で切れる
  c,pg,e=await mk(b,'u1',M,box=True);await enter(pg);await pg.evaluate(CLR)
  await post(pg,'ふつうの紙');r=await pg.evaluate(f'[{T},{UN},{SG}]');assert '電波' not in r[0] and r[1:]==[0,''],r
  await pg.evaluate("window.__p=IBS.postIdea;IBS.postIdea=x=>{window.__x=x};0");await post(pg,'途中の紙');assert await pg.evaluate(SG)=='電波待ちの紙 1枚'
  await pg.evaluate("__p(__x);0");await pg.wait_for_function(T+"==='電波が戻って、紙が箱に届きました'");assert await pg.evaluate(SG)=='' and await pg.evaluate(UN)==0
  # 一度届いた印があるのに箱に無い（管理者が消した）紙は、入れ直さない。印がなければ入れる
  await pg.evaluate("(()=>{const L=JSON.parse(localStorage['ideabox.v1']),[a,b]=L;__MOCK.docs.delete('ideas/'+a.id);__MOCK.docs.delete('ideas/'+b.id);__MOCK.docs.delete('own/i_'+b.id);IBNet.add(a.id);IBNet.add(b.id)})()");await pg.evaluate("IBS.flushPosts()")
  assert await pg.evaluate(I)==['ふつうの紙'],await pg.evaluate(I);assert await pg.evaluate(UN)==0
  # 書き直しも、つながったら箱に合わせる
  await pg.evaluate("(()=>{const L=JSON.parse(localStorage['ideabox.v1']),x=L.find(x=>x.text==='ふつうの紙');IBS.repost=()=>{};IB.upd(x.id,y=>{y.text='直した紙'})})()");assert await pg.evaluate(UN)==1;await pg.evaluate("IBS.flushPosts()");assert await pg.evaluate(I)==['直した紙'],await pg.evaluate(I)
  print('live errors',e);assert not e;await c.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(opened(b,(390,844),'sp'),opened(b,(320,568),'small'),opened(b,(1280,800),'pc'),live(b),return_exceptions=False);await b.close()
asyncio.run(main())
