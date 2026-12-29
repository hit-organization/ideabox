# パソコンに入れたアプリ（タスクバーの分だけ窓が画面より低い）で、下が画面の外に出ない／iPhoneのホーム画面から開いたときは、今までどおり下まで伸ばす／合成の紙の字に縦線がかからない
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
J={'id':'fx','genre':'ideal','mode':'text','parts':['ideal','trouble'],'title':'自販機 × 忘れ物','q':'「忘れ物」のしくみを、「自販機」に持ちこむと？','text':'自販機 × 忘れ物'}
docs=[['members/u1',{'t':1}],['board/fx',{'t':int(time.time()*1000)-1,'key':'fx','by':'n:aaaaaaaaaaaa','rx':{'like':1},'aiSeen':{},'reps':[],'ij':json.dumps(J,ensure_ascii=False)}]]
async def one(b,vp,sh,ios):
  c,pg,e=await mk(b,'u1',docs,vp=vp,box=True)
  await c.add_init_script(f"Object.defineProperty(screen,'width',{{get:()=>{vp[0]}}});Object.defineProperty(screen,'height',{{get:()=>{sh}}});"+("Object.defineProperty(navigator,'standalone',{get:()=>true});" if ios else "")+"{const m=matchMedia;window.matchMedia=q=>/standalone/.test(q)?{matches:true,addEventListener(){},addListener(){}}:m.call(window,q)}")
  await enter(pg);await pg.wait_for_timeout(1800);H=sh if ios else vp[1]
  for h,q in(('arcade','#aplay'),('club',None),('lab','#kPick'),('vault',None)):
    await pg.evaluate(f"document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'));location.hash='{h}'");await pg.wait_for_selector(f'#{h}.on',timeout=20000);await pg.wait_for_timeout(1300)
    r=await pg.evaluate("document.querySelector('.room.on').getBoundingClientRect().bottom");assert abs(r-H)<2,(vp,h,r)
    if q:
      r=await pg.evaluate(f"document.querySelector('{q}').getBoundingClientRect().bottom");assert r<=H,(vp,h,q,r)
    if h=='club':
      r=await pg.evaluate("[...document.querySelectorAll('#posts .split i')].map(x=>getComputedStyle(x).boxShadow)");assert r and set(r)=={'none'},r
    await pg.screenshot(path=f'{OUT}/ff_{h}{vp[0]}.png')
  print(vp,ios,'errors',e);assert not e;await c.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(one(b,(1536,784),864,0),one(b,(1920,1000),1080,0),one(b,(390,785),844,1));await b.close()
asyncio.run(main())
