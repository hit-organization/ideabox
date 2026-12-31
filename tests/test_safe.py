# iPhoneの上下の余白（時計の所・下の線の所）を付けても、ボタンが下にはみ出さない。余白を付けないと見つからないずれ（2026-12-31、引いた紙の下のボタンが切れていた）
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
T=int(time.time()*1000)
def J(i,t,**k):return {'id':i,'genre':'trouble','mode':'text','text':t,**k}
docs=[['members/u1',{'t':1}],['meta/admin',{'survey':{'on':True,'id':'s1'}}]]+[[f'ideas/i{n}',{'t':T-n*9e4,'by':'n:bbbbbbbbbbb%d'%n,'ij':json.dumps(J(f'i{n}',x),ensure_ascii=False)}] for n,x in enumerate(['100円でだれかを笑顔にするなら、何を買う？','学食の列が長い','空きコマに集まる場所'])]+[['board/b1',{'t':T-9e5,'key':'b1','by':'n:aaaaaaaaaaaa','rx':{'like':1},'aiSeen':{},'reps':[],'ij':json.dumps(J('b1','朝の一言を交換する掲示板'),ensure_ascii=False)}]]
MINE="if(!localStorage.getItem('ideabox.v1'))localStorage.setItem('ideabox.v1',JSON.stringify([{id:'m1',genre:'trouble',mode:'text',text:'一人暮らしで自炊が続かない',kind:'mine',t:Date.now()-9e7},{id:'m2',genre:'ideal',mode:'text',text:'空きコマに集まる場所',kind:'mine',t:Date.now()-8e7}]))"
CHK="""(b)=>[...document.querySelectorAll('button,a,[role=button],textarea,input')].filter(e=>{const r=e.getBoundingClientRect();if(r.width<8||r.height<8||r.bottom<=b||r.top>=innerHeight||r.right<0||r.left>innerWidth)return 0;if(!e.checkVisibility({opacityProperty:true,visibilityProperty:true}))return 0;const h=document.elementFromPoint(r.left+r.width/2,Math.min(innerHeight-1,r.top+4));return h&&(e===h||e.contains(h)||h.contains(e)&&0)}).map(e=>[(e.id||e.className||e.tagName)+':'+(e.innerText||e.getAttribute('aria-label')||'').slice(0,12),Math.round(e.getBoundingClientRect().top),Math.round(e.getBoundingClientRect().bottom),(()=>{let p=e;while(p&&p!==document.body){if(p.scrollHeight>p.clientHeight+4&&/auto|scroll/.test(getComputedStyle(p).overflowY))return 'scroll';p=p.parentElement}return ''})()])"""
D="document.querySelector('.bxh .bacts [data-go=\"#drawBtn\"]').click()"
SC={'reply':D+";setTimeout(()=>document.querySelector('#rSay').click(),3500)",'post':"location.hash='club';setTimeout(()=>document.querySelector('#posts .mini').click(),2200)",'mine':"location.hash='vault';setTimeout(()=>document.querySelector('#vault .mini').click(),2200)",'home':"location.hash=''",'draw':"document.querySelector('.bxh .bacts [data-go=\"#drawBtn\"]').click()",'pad':"document.querySelector('.bxh .bacts [data-go=\"#postBtn\"]').click()",'club':"location.hash='club'",'lab':"location.hash='lab'",'vault':"location.hash='vault'",'arcade':"location.hash='arcade'",'survey':"IBAsk.open('app')",'menu':"document.querySelector('.betc').click()",'shop':"document.querySelector('#shopB').click()",'fuse':"location.hash='lab';setTimeout(()=>document.querySelector('#kGo').click(),1500)"}
async def one(b,n,js,vp,top,bot):
  c,pg,e=await mk(b,'u1',docs,vp=vp,box=True);await c.add_init_script(MINE);await c.add_init_script("Object.defineProperty(navigator,'standalone',{get:()=>true});Object.defineProperty(screen,'height',{get:()=>%d});Object.defineProperty(screen,'width',{get:()=>%d})"%(vp[1],vp[0]))
  s=await c.new_cdp_session(pg);await s.send('Emulation.setSafeAreaInsetsOverride',{'insets':{'top':top,'bottom':bot,'left':0,'right':0}})
  try:
    await enter(pg);await pg.wait_for_timeout(1500);await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))");await pg.evaluate("()=>{%s}"%js);await pg.wait_for_timeout(9000 if n=='fuse' else 5500)
    if n=='survey':
      for i in range(3):await pg.click('.svp .wdk button >> nth=0');await pg.wait_for_timeout(500)
    r=await pg.evaluate(CHK,vp[1]-bot+16);bad=[x for x in r if not x[3]];print(n,vp,r,e[:2]);assert not bad and not e,(n,vp,bad,e)
  finally:await pg.screenshot(path=f'{OUT}/safe_{n}_{vp[1]}.png')
  await c.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();sem=asyncio.Semaphore(5)
    async def g(n,j,vp,t,o):
      async with sem:await one(b,n,j,vp,t,o)
    await asyncio.gather(*[g(n,j,(390,844),47,34) for n,j in SC.items()],*[g(n,SC[n],vp,t,o) for vp,t,o in (((440,956),62,34),((375,667),20,0)) for n in ('draw','fuse')]);await b.close()
asyncio.run(main())
