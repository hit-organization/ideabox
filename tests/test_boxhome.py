# 前の見た目（段ボールの箱。?sky=0 の端末）のホーム：入れる・引く・部屋・メニューが、もとの仕組みにつながっているか
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
async def one(b,name,vp):
  ctx,pg,errs=await mk(b,'u1',vp=vp,box=True);await ctx.add_init_script("localStorage.setItem('ideabox.sky','0')");await enter(pg);await pg.wait_for_timeout(1500)
  # はじめに開く出勤カードなどは閉じる
  await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))")
  await pg.screenshot(path=f'{OUT}/box_{name}.png')
  await pg.click('.bxh [data-put="困ったこと"]');await pg.wait_for_timeout(500)
  assert await pg.locator('#pad.on').count()==1
  await pg.fill('#tarea','箱のテスト投稿');await pg.click('#pSend');await pg.wait_for_timeout(3500)
  assert await pg.evaluate("JSON.parse(localStorage.getItem('ideabox.v1')).some(x=>x.text==='箱のテスト投稿')")
  await pg.click('.bxh .bacts [data-go="#drawBtn"]');await pg.wait_for_timeout(1100);await pg.screenshot(path=f'{OUT}/box_{name}_draw1.png')
  await pg.wait_for_selector('#reader.on',timeout=15000);await pg.wait_for_timeout(2500);await pg.screenshot(path=f'{OUT}/box_{name}_draw2.png')
  await pg.click('#rClose');await pg.wait_for_timeout(600)
  for room in ('vault','lab','arcade','club'):
    await pg.click(f'.bxh .bmenu [data-go="[data-room={room}]"]');await pg.wait_for_timeout(1500)
    assert await pg.evaluate('location.hash')=='#'+room,room
    await pg.evaluate("location.hash=''");await pg.wait_for_timeout(1500)
  await pg.click('.bxh .betc');await pg.wait_for_timeout(400);await pg.screenshot(path=f'{OUT}/box_{name}_menu.png')
  await pg.click('.bxh .bside [data-go="#shopB"]');await pg.wait_for_timeout(900);await pg.screenshot(path=f'{OUT}/box_{name}_shop.png')
  print(name,'errors',errs);await ctx.close()
async def main():
  # 3つの画面の大きさを同時に試す
  async with async_playwright() as p:
    b=await p.chromium.launch()
    await asyncio.gather(*(one(b,n,v) for n,v in (('sp',(390,844)),('small',(375,620)),('pc',(1280,720)))))
    await b.close()
asyncio.run(main())
