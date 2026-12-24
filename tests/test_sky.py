# 星空の会場（試作）：ふだんは出ない／?sky=1 で出る／引く・入れる・部屋が、もとの仕組みにつながっている／WebGLが無くても動く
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
  # お題・ボタン・下の4つが、画面の中で重なっていない
  assert await pg.evaluate("""(()=>{const R=s=>document.querySelector(s).getBoundingClientRect(),a=['.bxh .bnote','.bxh .sslot','.bxh .bacts','.bxh .bmenu'].map(R);return a.every((r,i)=>r.left>=0&&r.right<=innerWidth+1&&(!i||r.top>=a[i-1].bottom-1))&&a[3].bottom<=innerHeight})()"""),name
  n=await pg.evaluate('IBBox.sky.n');await pg.click('.bxh .bacts [data-go="#postBtn"]');await pg.fill('#tarea','星空のテスト');await pg.click('#pSend')
  await pg.wait_for_function(f'IBBox.sky.n==={n+1}',timeout=15000);await pg.wait_for_function("!document.querySelector('#skip.on')",timeout=15000)
  assert await pg.evaluate("JSON.parse(localStorage.getItem('ideabox.v1')).some(x=>x.text==='星空のテスト')")
  await pg.click('.bxh .bacts [data-go="#drawBtn"]');await pg.wait_for_selector('#reader.on',timeout=20000);await pg.wait_for_function("!document.querySelector('#skip.on')",timeout=15000)
  await pg.screenshot(path=f'{OUT}/sky_{name}_draw.png');await pg.click('#rClose');await pg.wait_for_timeout(900);await pg.screenshot(path=f'{OUT}/sky_{name}.png')
  # とばしても、ちゃんと紙が開く
  await pg.click('.bxh .bacts [data-go="#drawBtn"]');await pg.wait_for_timeout(200);await pg.click('#skip');await pg.wait_for_selector('#reader.on',timeout=4000);await pg.wait_for_timeout(600);await pg.click('#rClose')
  await pg.wait_for_timeout(900);await pg.click('.bxh .bmenu [data-go="[data-room=vault]"]');await pg.wait_for_timeout(1500);assert await pg.evaluate('location.hash')=='#vault'
  print(name,'errors',errs);await ctx.close()
async def plain(b):
  ctx,pg,errs=await mk(b,'u1',docs=D,box=True);await enter(pg)
  assert not await pg.evaluate("document.documentElement.classList.contains('sky')||!!document.querySelector('.sgl,link[href=\"sky.css\"]')")
  await enter(pg,U+'?sky=1');assert await pg.evaluate("document.documentElement.classList.contains('sky')");await enter(pg);assert await pg.evaluate("document.documentElement.classList.contains('sky')")
  await enter(pg,U+'?sky=0');assert not await pg.evaluate("document.documentElement.classList.contains('sky')")
  print('plain errors',errs);await ctx.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    await asyncio.gather(one(b,'sp',(390,844),0),one(b,'small',(375,620),0),one(b,'pc',(1280,720),1),plain(b));await b.close()
asyncio.run(main())
