# 書きかけ：「やめる」で消えない／読み直しても残る／ヒントから開いたときは出さない／投稿したら消える。昔の絵：星空の見た目では読み込まない・昔の見た目では出る
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
P="document.querySelector('#postBtn').click()";V="document.querySelector('#tarea').value";C="document.querySelector('#pCancel').click()"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    ctx,pg,errs=await mk(b,'u1',docs=[['members/u1',{'t':1}]],vp=(393,740),box=True);await ctx.add_init_script("window.IB_SKY=1");U=[];pg.on('request',lambda r:U.append(r.url));await enter(pg);await pg.wait_for_timeout(1500)
    await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))")
    await pg.evaluate(P);await pg.wait_for_timeout(500);await pg.evaluate("document.querySelector('.st[data-g=trouble]').click()");await pg.fill('#tarea','書きかけ');await pg.evaluate(C)
    U.clear();await pg.reload();await pg.wait_for_timeout(4000);old=[u for u in U if any(k in u for k in('img/lab_dev','img/home_v','img/home_room','img/club_v','img/tc_rec','img/inside','img/showcase'))];print('old',old,len(U));assert U and not old
    await pg.evaluate(P);await pg.wait_for_timeout(500);assert await pg.evaluate(V)=='書きかけ';assert await pg.evaluate("document.querySelector('.st[aria-pressed=true]').dataset.g")=='trouble'
    await pg.evaluate(C);await pg.evaluate("IB.openPost('ヒント')");assert await pg.evaluate(V)=='';await pg.evaluate(C)
    await pg.evaluate(P);await pg.wait_for_timeout(500);assert await pg.evaluate(V)=='書きかけ','ヒントから開いたら消えた'
    await pg.evaluate("document.querySelector('#pSend').click()");await pg.wait_for_timeout(500);assert await pg.evaluate("localStorage.getItem('ideabox.draft')")is None
    print('errors',errs);assert not errs;await ctx.close()
    ctx,pg,errs=await mk(b,'u1',docs=[['members/u1',{'t':1}]],vp=(393,740),box=False);await enter(pg);await pg.wait_for_timeout(1500)
    n=await pg.evaluate("[document.querySelectorAll('img[data-old]').length,document.querySelector('#pimg').naturalWidth]");print('machine',n);assert n[0]==0 and n[1]>100
    print('errors',errs);assert not errs;await b.close()
asyncio.run(main())
