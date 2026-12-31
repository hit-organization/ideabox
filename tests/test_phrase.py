# iPhone（文を言葉の切れ目で改行する機能がないブラウザ）でも、言葉の途中で行が変わらない。文の中身は変わらない
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
T=int(time.time()*1000);X=['100円でだれかを笑顔にするなら、何を買う？','レポートの締め切りを守れる仕組みがほしい','先輩の過去問が見つからなくて困っている']
J=lambda i,t:json.dumps({'id':i,'genre':'trouble','mode':'text','text':t},ensure_ascii=False)
docs=[['members/u1',{'t':1}]]+[[f'ideas/i{n}',{'t':T-n*9e4,'by':'n:bbbbbbbbbbb%d'%n,'ij':J(f'i{n}',x)}] for n,x in enumerate(X)]+[['board/b1',{'t':T-9e5,'key':'b1','by':'n:aaaaaaaaaaaa','rx':{'like':1},'aiSeen':{},'reps':[],'ij':J('b1',X[2])}]]
MINE="if(!localStorage.getItem('ideabox.v1'))localStorage.setItem('ideabox.v1',JSON.stringify([{id:'m1',genre:'trouble',mode:'text',text:%s,kind:'mine',t:Date.now()-9e7},{id:'m2',genre:'ideal',mode:'text',text:%s,kind:'mine',t:Date.now()-8e7}]))"%(json.dumps(X[0]),json.dumps(X[1]))
# 1字ずつの高さを見て、行の変わった所を出す
LN="""q=>[...document.querySelectorAll(q)].filter(e=>e.checkVisibility()&&e.getBoundingClientRect().width>20).map(e=>{const w=document.createTreeWalker(e,NodeFilter.SHOW_TEXT);let y=null,L=[''];while(w.nextNode()){const n=w.currentNode;for(let i=0;i<n.data.length;i++){const r=document.createRange();r.setStart(n,i);r.setEnd(n,i+1);const b=r.getBoundingClientRect();if(y!==null&&b.width&&b.top>y+6)L.push('');if(b.width)y=b.top;L[L.length-1]+=n.data[i]}}return {t:e.textContent,L,p:IBPhrase(e.textContent),w:e.scrollWidth<=e.clientWidth+1}})"""
def ok(r):
  cut=set();k=0
  for x in r['p']:k+=len(x);cut.add(k)
  k=0
  for x in r['L'][:-1]:
    k+=len(x);assert k in cut,('言葉の途中で切れた',r)
  assert r['w'],('はみ出した',r)
async def one(b,vp):
  c,pg,e=await mk(b,'u1',docs,vp=vp,box=True);await c.add_init_script("window.__noPhrase=1;");await c.add_init_script(MINE)
  async def css(route):
    r=await route.fetch();await route.fulfill(response=r,body=(await r.text()).replace('word-break:auto-phrase','word-break:auto-phraseX'))
  await c.route('**/*.css*',css);await c.route('**/index.html*',css)
  await enter(pg);await pg.wait_for_timeout(1500)
  await pg.click('.bxh .bacts [data-go="#drawBtn"]');await pg.wait_for_function("(()=>{const e=document.querySelector('#reader.on #sheet .tx');return e&&e.checkVisibility()&&e.textContent&&e.getBoundingClientRect().width>20})()",timeout=25000);await pg.wait_for_timeout(1500);R=await pg.evaluate(LN,'#sheet .tx');assert len(R)==1 and R[0]['t'] in X,R;ok(R[0]);print(vp,'引いた紙',R[0]['L']);await pg.screenshot(path=f'{OUT}/phrase_draw_{vp[0]}.png')
  await pg.click('#rClose');n=1
  for h,q in(('club','#posts .mini .mt'),('vault','#vault .mini .mt'),('lab','#lF .kc b')):
    await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'));location.hash='%s'"%h);await pg.wait_for_selector(f'#{h}.on',timeout=20000);await pg.wait_for_timeout(1800);R=await pg.evaluate(LN,q);assert R,h
    for x in R:ok(x)
    print(vp,h,[x['L'] for x in R]);await pg.screenshot(path=f'{OUT}/phrase_{h}_{vp[0]}.png')
  print(vp,'errors',e);assert not e;await c.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(one(b,(390,844)),one(b,(320,568)),one(b,(1280,720)));await b.close()
asyncio.run(main())
