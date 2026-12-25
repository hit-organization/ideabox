# 星空の会場：ふだんの見た目／?sky=0 で前の見た目／引く・入れる・部屋が、もとの仕組みにつながっている／WebGLが無くても動く
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
G=['trouble','ideal','trend','news','other']
D=[['members/u1',{'t':1}]]+[[f'ideas/uZ{i}',{'ij':json.dumps({'id':f'uZ{i}','genre':G[i%5],'mode':'text','text':f'見本の紙{i}','date':'2026.12.24'}),'genre':G[i%5],'by':f'p{i}','t':1798100000000-i}] for i in range(6)]
NG="HTMLCanvasElement.prototype.getContext=(o=>function(t,...a){return /webgl/.test(t)?null:o.call(this,t,...a)})(HTMLCanvasElement.prototype.getContext);"
async def one(b,name,vp,ng):
  ctx,pg,errs=await mk(b,'u1',docs=D,vp=vp,box=True)
  if ng:await ctx.add_init_script(NG)
  await enter(pg,U+'?sky=1');await pg.wait_for_function('window.IBBox&&IBBox.sky&&IBBox.sky.n>=6',timeout=20000)
  await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))")
  if ng:assert not await pg.evaluate('IBBox.sky.gl')
  # お題・ボタン・「ほかの部屋へ」が、画面の中で重なっていない
  assert await pg.evaluate("""(()=>{const R=s=>document.querySelector(s).getBoundingClientRect(),a=['.bxh .bnote','.bxh .sslot','.bxh .bacts','.bxh .brm'].map(R);return a.every((r,i)=>r.left>=0&&r.right<=innerWidth+1&&(!i||r.top>=a[i-1].bottom-1))&&a[3].bottom<=innerHeight})()"""),name
  n=await pg.evaluate('IBBox.sky.n');await pg.click('.bxh .bacts [data-go="#postBtn"]');await pg.fill('#tarea','星空のテスト');await pg.click('#pSend')
  await pg.wait_for_function(f'IBBox.sky.n==={n+1}',timeout=15000);await pg.wait_for_function("!document.querySelector('#skip.on')",timeout=15000)
  assert await pg.evaluate("JSON.parse(localStorage.getItem('ideabox.v1')).some(x=>x.text==='星空のテスト')")
  await pg.click('.bxh .bacts [data-go="#drawBtn"]');await pg.wait_for_selector('#reader.on',timeout=20000);await pg.wait_for_function("!document.querySelector('#skip.on')",timeout=15000)
  await pg.wait_for_function("document.querySelector('#rClose').getClientRects().length>0");await pg.wait_for_timeout(600)
  assert await pg.evaluate("(()=>{const x=getComputedStyle(document.querySelector('#rClose')),m=[...document.querySelectorAll('#reader .racts .tb2')].filter(b=>b.offsetParent&&/一言返す/.test(b.textContent)).map(b=>getComputedStyle(b).backgroundImage);return x.boxShadow==='none'&&m.length===1&&m.every(v=>/gradient/.test(v))})()"),'引いた紙のボタンの見た目'
  await pg.screenshot(path=f'{OUT}/sky_{name}_draw.png');await pg.click('#rClose');await pg.wait_for_timeout(900);await pg.screenshot(path=f'{OUT}/sky_{name}.png')
  # とばしても、ちゃんと紙が開く
  await pg.click('.bxh .bacts [data-go="#drawBtn"]');await pg.wait_for_timeout(200);await pg.click('#skip');await pg.wait_for_selector('#reader.on',timeout=4000);await pg.wait_for_timeout(600);await pg.click('#rClose')
  await pg.wait_for_timeout(900);assert not await pg.is_visible('.bxh .bmenu');await pg.click('.bxh .brm');await pg.wait_for_function("(()=>{const a=document.querySelector('.bxh .bmenu').getBoundingClientRect(),b=document.querySelector('.bxh .brm').getBoundingClientRect();return a.bottom<=b.top+1&&getComputedStyle(document.querySelector('.bxh .bacts')).opacity==='0'})()",timeout=9000)
  await pg.click('.bxh .bmenu [data-go="[data-room=vault]"]');await pg.wait_for_timeout(1500);assert await pg.evaluate('location.hash')=='#vault'
  print(name,'errors',errs);await ctx.close()
# 部屋：保管庫＝空／部室＝客席／工房・部品屋＝丸い台／ゲーム広場＝映画。行き来を急いでも、画面が残らない
async def rooms(b,name,vp):
  ctx,pg,errs=await mk(b,'u1',docs=D,vp=vp,box=True);L=[{'id':f'm{i}','genre':G[i%5],'mode':'text','text':f'自分の紙{i}','date':'2026.12.24','src':'mine'} for i in range(6)]
  await ctx.add_init_script(f"if(!localStorage.getItem('ideabox.v1'))localStorage.setItem('ideabox.v1',{json.dumps(json.dumps(L))})")
  await enter(pg,U+'?sky=1');await pg.wait_for_function('window.IBBox&&IBBox.sky',timeout=20000);await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))")
  go=lambda h:pg.evaluate(f"location.hash='{h}'");at=lambda r:pg.wait_for_function(f"[...document.querySelectorAll('.room.on')].map(e=>e.id).join()==='{r}'",timeout=20000)
  await go('vault');await pg.wait_for_function("document.querySelector('#vault.on')&&IBBox.sky.view===1",timeout=15000);await pg.wait_for_timeout(900)
  assert await pg.evaluate("(document.querySelector('#vtabs').getBoundingClientRect().top-document.querySelector('#vault .rhead').getBoundingClientRect().bottom)<60"),'保管庫の上に余白がある'
  await go('club');await at('club');assert await pg.evaluate("document.querySelector('.sseats').getBoundingClientRect().height>40&&!!document.querySelector('#cnote').textContent.trim()")
  for r,q in(('lab','#mach'),):
    await go(r);await at(r);await pg.wait_for_timeout(700)
    assert await pg.evaluate("""([r,q])=>{const s=document.querySelector('#'+r+' .sstage'),a=s.getBoundingClientRect(),b=document.querySelector('#'+r+' '+q).getBoundingClientRect();return !s.hidden&&b.bottom>a.top+a.height*.55&&b.bottom<a.top+a.height*.85}""",[r,q]),r
    await pg.screenshot(path=f'{OUT}/sky_{name}_{r}.png')
  # ゲーム広場：ドームに映画のように映る。動くのは映っている1本だけ
  await go('arcade');await at('arcade');await pg.wait_for_function("(m=>m.complete&&m.naturalWidth>300&&/\\/kake\\.webp$/.test(m.src))(document.querySelector('.cab2.focus .film'))",timeout=15000);await pg.wait_for_timeout(900)
  chk=lambda:pg.evaluate('''()=>{const q=x=>document.querySelector(x).getBoundingClientRect(),f=q('.cab2.focus .crt2'),t=q('.cab2.focus .marq2'),h=q('#arcade .rhead'),s=q('.cine b'),p=q('#ainfo');return [t.top>=h.bottom-4,t.bottom<=f.top,f.bottom<=s.top+4,s.bottom<=p.top+4,f.left>=-1&&f.right<=innerWidth+1,f.width>Math.min(innerWidth,innerHeight)*.6].every(Boolean)||JSON.stringify([h.bottom,t.top,t.bottom,f.top,f.bottom,s.top,s.bottom,p.top,f.width])}''')
  assert (await chk())is True,await chk()
  await pg.click('#anext');await pg.wait_for_function("(c=>c.dataset.g==='chio'&&/\\/chio\\.webp$/.test(c.querySelector('.film').src))(document.querySelector('.cab2.focus'))",timeout=15000);await pg.wait_for_timeout(700);assert (await chk())is True,await chk()
  assert await pg.evaluate("document.querySelectorAll('.film').length===2&&/kake0/.test(document.querySelector('.cab2:not(.focus) .film').src)")
  await pg.click('#aplay');await pg.wait_for_selector('#gview.on',timeout=5000);await pg.wait_for_function("/chio0/.test(document.querySelector('.cab2.focus .film').src)",timeout=5000);await pg.click('.gback');await pg.wait_for_timeout(300)
  await go('lab');await at('lab')
  miss=await pg.evaluate('''async()=>{const t=await(await fetch('sky.css')).text(),u=[...new Set([...t.matchAll(/url\\((img\\/[^)]+)\\)/g)].map(m=>m[1]))];const r=await Promise.all(u.map(x=>new Promise(z=>{const i=new Image();i.onload=()=>z(0);i.onerror=()=>z(x);i.src=x})));return u.length<15?['少ない']:r.filter(Boolean)}''');assert not miss,miss
  import glob,re
  css=open('sky.css').read();no=[n for n in(re.sub(r'.*/|\.webp','',f) for f in glob.glob('img/craft/*.webp')) if re.match('fu_|tl_|d_|mroom_',n) and f'img/sky/i/{n}.webp' not in css];assert not no,no
  no=[n for n in(re.sub(r'.*/|\.webp','',f) for f in glob.glob('img/*.webp')) if re.match('char_|dr_|hat_',n) and f'img/sky/c/{n}.webp' not in css];assert not no,no
  for h in('vault','','lab','club',''):
    await go(h);await pg.wait_for_timeout(120)
  await pg.wait_for_timeout(1500);await at('');await pg.wait_for_function("IBBox.sky.view===0&&getComputedStyle(document.querySelector('.bxh .bacts')).opacity==='1'&&getComputedStyle(document.querySelector('.bxveil')).opacity==='0'",timeout=20000)
  await pg.click('.bxh .bacts [data-go="#postBtn"]');await pg.wait_for_selector('#tarea',state='visible',timeout=5000)
  print(name,'errors',errs);await ctx.close()
async def plain(b):
  ctx,pg,errs=await mk(b,'u1',docs=D,box=True);await enter(pg);sky="document.documentElement.classList.contains('sky')"
  assert await pg.evaluate(sky)and await pg.evaluate("document.querySelector('meta[name=theme-color]').content==='#04050c'")
  await enter(pg,U+'?sky=0');assert not await pg.evaluate(sky+"||!!document.querySelector('.sgl,link[href=\"sky.css\"]')");await enter(pg);assert not await pg.evaluate(sky)
  await enter(pg,U+'?sky=1');await enter(pg);assert await pg.evaluate(sky)
  c2=await ctx.new_page();await c2.goto(U.replace('index.html','credits.html'));tx=await c2.inner_text('body');assert all(w in tx for w in('astronexus','Kevinmloch','ESA/Gaia/DPAC','CC BY-SA 4.0'));await c2.close()
  assert await pg.evaluate("document.querySelector('.bside a.bcr').getAttribute('href')==='credits.html'")
  await pg.evaluate("dispatchEvent(new CustomEvent('ib-gacha',{cancelable:true,detail:{n:'品',rare:false,ic:''}}))");assert await pg.locator('.gcp').count()==1;await pg.click('.gcp .xgo');assert await pg.locator('.gcp').count()==0
  assert await pg.evaluate("(()=>{const z=c=>{const e=document.createElement('div');e.className=c;document.body.appendChild(e);const v=+getComputedStyle(e).zIndex;e.remove();return v};return z('mdp')>z('msheet')})()")
  await enter(pg,U+'?sky=0');assert not await pg.evaluate("document.documentElement.classList.contains('sky')")
  print('plain errors',errs);await ctx.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    await asyncio.gather(one(b,'sp',(390,844),0),one(b,'small',(375,620),0),one(b,'pc',(1280,720),1),plain(b),rooms(b,'rooms_sp',(390,844)),rooms(b,'rooms_pc',(1280,720)));await b.close()
asyncio.run(main())
