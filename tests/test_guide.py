# はじめての案内：新しく入った人にだけ1回／3枚・字と紙が重ならない／とばす／最後に紙がひらく／案内のあいだは出勤カードが出ない／前からの部員には出ない／メニューからもう一度
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
ST="localStorage.getItem('ideabox.guide')"
GEO="""(()=>{const r=s=>{const e=document.querySelector(s);if(!e||!e.checkVisibility({visibilityProperty:true}))return null;const b=e.getBoundingClientRect();return b.width?[s,b.left,b.top,b.right,b.bottom]:null},
 R=document.createRange(),t=document.querySelector('.gdt'),T=[...t.children].map(c=>{R.selectNodeContents(c);const b=R.getBoundingClientRect();return [c.textContent,b.left,b.top,b.right,b.bottom]});
 const L=[...T,...['.gdx','.gdgo','.gdl','.bgmb'].map(r),...(document.querySelector('.gda.talk')?['.gdp','.gdw'].map(r):window.__up?[r('.gdp')]:[])].filter(Boolean),bad=[];
 L.forEach((a,i)=>{if(a[1]<0||a[3]>innerWidth+.5||a[2]<0||a[4]>innerHeight+.5)bad.push(['はみ出し',a]);L.slice(i+1).forEach(b=>{if(T.includes(a)&&T.includes(b))return;if(Math.min(a[3],b[3])-Math.max(a[1],b[1])>1&&Math.min(a[4],b[4])-Math.max(a[2],b[2])>1)bad.push([a[0],b[0]])})});return bad})()"""
REAL="localStorage.setItem('ideabox.stamptest','1')" # 出勤カードを、本物と同じように自動で出す
async def new(b,n,vp):
  ctx,pg,e=await mk(b,'n1',docs=[],vp=vp,box=True,guide=True);await ctx.add_init_script(REAL);await enter(pg);await pg.wait_for_selector('.gde');assert await pg.evaluate(ST)=='want'
  for i in range(3):
    await pg.wait_for_timeout(2300);await pg.evaluate(f"window.__up={'true' if i==1 else 'false'}");x=await pg.evaluate(GEO);assert not x,(n,i,x)
    t=await pg.inner_text('.gdt small');assert t.startswith(str(i+1)),(n,i,t);assert not await pg.locator('.stc.on').count(),(n,i,'出勤カードが割り込んだ');await pg.screenshot(path=f'{OUT}/guide_{n}{i}.png')
    if i==0:await pg.keyboard.press('ArrowRight');await pg.wait_for_timeout(200);await pg.keyboard.press('ArrowLeft');await pg.wait_for_timeout(200);assert (await pg.inner_text('.gdt small')).startswith('1')
    await pg.click('.gdgo')
  await pg.wait_for_selector('#pad.on');assert await pg.evaluate(ST)=='done';await pg.wait_for_timeout(2200);assert not await pg.locator('.gde,.stc.on').count(),'書いている上に何か出た'
  await pg.fill('#tarea','はじめての1枚です');await pg.click('#pSend');await pg.wait_for_function("[...window.__MOCK.docs.keys()].some(k=>k.startsWith('ideas/'))");await pg.wait_for_selector('.stc.on',timeout=20000) # 書き終わってから出る
  print(n,'errors',e);assert not e;await ctx.close()
async def rest(b):
  for v in [(320,568),(393,460),(852,393)]:
    ctx,pg,e=await mk(b,'n3',docs=[],vp=v,box=True,guide=True);await pg.goto(U);await pg.wait_for_selector('.gate button');await pg.wait_for_timeout(500);assert await pg.evaluate("(()=>{const r=document.querySelector('.gate button').getBoundingClientRect(),i=document.querySelector('.gate input').getBoundingClientRect();return i.top>=0&&r.bottom<=innerHeight})()"),v;await ctx.close()
  ctx,pg,e=await mk(b,'n2',docs=[],vp=(320,568),box=True,guide=True);await ctx.add_init_script(REAL);await enter(pg);await pg.click('.gdx');await pg.wait_for_selector('.gde',state='detached');assert await pg.evaluate(ST)=='done' and not await pg.locator('.gde').count()
  await pg.wait_for_selector('.stc.on',timeout=9000);await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))") # とばしたあとは、いつも通り出勤カードが出る
  await pg.click('.betc');await pg.wait_for_timeout(400);await pg.click('#bxGd');await pg.wait_for_selector('.gde')
  await pg.mouse.move(250,300);await pg.mouse.down();await pg.mouse.move(80,305,steps=4);await pg.mouse.up();await pg.wait_for_timeout(200);assert (await pg.inner_text('.gdt small')).startswith('2')
  await pg.keyboard.press('Escape');await pg.wait_for_selector('.gde',state='detached');await pg.wait_for_timeout(600);assert await pg.evaluate("!document.querySelector('.gde')&&document.querySelector('.bacts').checkVisibility({visibilityProperty:true,opacityProperty:true})")
  assert not e,e;await ctx.close()
  ctx,pg,e=await mk(b,'u1',docs=[['members/u1',{'t':1}]],box=True,guide=True);await ctx.add_init_script(REAL);await enter(pg);await pg.wait_for_timeout(1500);assert await pg.evaluate(ST) is None and not await pg.locator('.gde').count();assert not e,e;await ctx.close()
  print('rest errors []')
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(new(b,'sp',(393,852)),new(b,'se',(320,568)),new(b,'land',(852,393)),new(b,'pc',(1440,900)),rest(b));await b.close()
asyncio.run(main())
