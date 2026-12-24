# 角度カード：押したときだけ問いが1つ出る／1周するまで同じ問いが出ない／字と重ならない／ジャンルで変わる／投稿には入らない／開き直すと消える
import asyncio,sys
from ibtest import *
from playwright.async_api import async_playwright
SH=sys.argv[1] if len(sys.argv)>1 else ''
P="document.querySelector('#postBtn').click()";Q="document.querySelector('.agq').textContent"
async def one(b,n,vp):
  ctx,pg,errs=await mk(b,'u1',docs=[['members/u1',{'t':1}]],vp=vp,box=True);await ctx.add_init_script("window.IB_SKY=1");await enter(pg);await pg.wait_for_timeout(1500)
  await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))");await pg.evaluate(P);await pg.wait_for_timeout(600)
  async def shot(k):
    if SH:await pg.wait_for_timeout(500);await pg.screenshot(path=f'{SH}/ag_{n}{k}.png')
  assert await pg.evaluate(Q)=='';await shot(0)
  S=[];G="(()=>{const a=document.querySelector('.agq').getBoundingClientRect(),t=document.querySelector('#tarea').getBoundingClientRect(),p=document.querySelector('#paper').getBoundingClientRect(),b=document.querySelector('.agb').getBoundingClientRect(),h=document.querySelector('.tabs').getBoundingClientRect();return [a.bottom<=t.top+1,a.right<=p.right+1,b.right<=h.left,t.height>30]})()"
  for i in range(20):await pg.click('#agB');S.append(await pg.evaluate(Q));assert all(await pg.evaluate(G)),(n,S[-1],await pg.evaluate(G))
  assert len(set(S))==20,S;assert await pg.evaluate("document.activeElement.id")=='tarea';await shot(1)
  await pg.evaluate("document.querySelector('.st[data-g=trouble]').click()");await pg.click('#agB');x=await pg.evaluate(Q);assert x not in S;await pg.fill('#tarea','学食の列に毎日15分ならぶ');await shot(2)
  await pg.click('#tabH');assert await pg.evaluate("!document.querySelector('.agb').checkVisibility()&&!document.querySelector('.agq').checkVisibility()");await pg.click('#tabT')
  await pg.evaluate("document.querySelector('#pCancel').click()");await pg.evaluate(P);assert await pg.evaluate(Q)==x,'書きかけの続きで問いが消えた'
  await pg.click('#pSend');await pg.wait_for_timeout(1200);assert await pg.evaluate("[...window.__MOCK.docs].filter(([k,v])=>k.startsWith('ideas/')).map(([k,v])=>JSON.parse(v.ij).text).join()")=='学食の列に毎日15分ならぶ'
  await pg.wait_for_timeout(5500);await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))");await pg.evaluate(P);await pg.wait_for_timeout(300);assert await pg.evaluate(Q)==''
  print(n,S[:4],x,'errors',errs);assert not errs;await ctx.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(one(b,'sp',(393,740)),one(b,'se',(320,568)),one(b,'pc',(1300,800)),one(b,'key',(393,420)));await b.close()
asyncio.run(main())
