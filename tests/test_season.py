# 季節の飾り：つけた人の4部屋の天井に出る／絵が全部読める／字とボタンに重ならない／「なし」で消える
import asyncio,ibtest
from playwright.async_api import async_playwright
SET="v=>{localStorage.setItem('ideabox.shop',JSON.stringify({own:v?['th_'+v]:[],eq:v?{theme:'th_'+v}:{},u:Date.now()+5000}));dispatchEvent(new Event('ib-store'))}"
HIT="""r=>{const R=document.getElementById(r),g=R.querySelector(':scope>.gar');if(!g)return ['なし'];const I=[...g.querySelectorAll('img')],bad=I.filter(i=>!i.naturalWidth).map(i=>i.src);if(g.style.opacity!=='1')bad.push('見えていない');
 const B=[...R.querySelectorAll('button,h1,h2,[role=button]')].filter(b=>!g.contains(b)&&b.offsetParent&&b.textContent.trim()).map(b=>[b.textContent.trim().slice(0,8),b.getBoundingClientRect()]);
 I.forEach(i=>{const a=i.getBoundingClientRect();B.forEach(([n,b])=>{if(a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1)bad.push('重なり '+n)})});return bad}"""
async def one(b,vp,errors,anzen=0):
    c,pg,e=await ibtest.mk(b,'us%d'%vp[0],vp=vp,box=True)
    if anzen:await (await c.new_cdp_session(pg)).send('Emulation.setSafeAreaInsetsOverride',{'insets':{'top':anzen,'topMax':anzen,'bottom':34,'bottomMax':34}})  # iPhone の上の切り欠き
    await ibtest.enter(pg);await pg.wait_for_timeout(800);seen=[]
    for r in ['vault','club','lab','arcade']:
        await pg.evaluate("location.hash=''");await pg.wait_for_timeout(1200);await pg.evaluate("r=>location.hash=r",r);await pg.wait_for_selector('#'+r+'.on',timeout=15000);await pg.wait_for_timeout(1200)
        for v in (['xmas','ny','sakura','natsu','hallo','star'] if r=='vault' else ['xmas']):
            await pg.evaluate(SET,v)
            try:await pg.wait_for_function("([r,v])=>{const g=document.querySelector('#'+r+'>.gar');return g&&g.dataset.k.startsWith(v)&&g.style.opacity==='1'}",arg=[r,v],timeout=8000)
            except Exception:pass
            bad=await pg.evaluate(HIT,r);seen.append(r+':'+v)
            if bad:errors.append((vp,r,v,bad))
        await pg.evaluate(SET,'')
        try:await pg.wait_for_function("r=>!document.querySelector('#'+r+'>.gar')",arg=r,timeout=8000)
        except Exception:pass
        if await pg.evaluate("r=>!!document.querySelector('#'+r+'>.gar')",r):errors.append((vp,r,'消えない'))
    errors+=e;print(vp,seen);await c.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();errors=[]
    await asyncio.gather(*[one(b,vp,errors) for vp in [(390,844),(375,620),(1280,720),(320,568)]],one(b,(393,852),errors,47))
    print('errors',errors);await b.close()
asyncio.run(main())
