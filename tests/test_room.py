# AI部員の部屋：工房生まれの子も、最初の3人と同じ大きさ・枠なしで動く／名前どうしが重ならない／読み直しても場所が飛ばない／夜は歩かない／7人以上でも6人まで
import asyncio,sys
from ibtest import *
from playwright.async_api import async_playwright
SH=sys.argv[1] if len(sys.argv)>1 else ''
def clock(t): return "(()=>{const O=Date,k=new O(%s).getTime()-O.now();window.Date=class extends O{constructor(...a){a.length?super(...a):super(O.now()+k)}static now(){return O.now()+k}}})();"%t
def ch(i,n,p,t): return [f'chars/c{i}',{'id':f'c{i}','name':n,'img':f'img/char_p{p}.webp','p':'工房の子','by':'p1','t':1798000000000+i,'likes':['ideal'],'st':'spark','freq':.6,'tone':t,'col':'#888','body':0,'eye':0,'ant':0}]
C=[ch(1,'コズロー',4,'cool'),ch(2,'ルジゴン',7,'silly'),ch(3,'モグタン',9,'news'),ch(4,'ピコザエモン',2,'hot'),ch(5,'ネムリン',5,'soft')]
B=[[f'board/b{i}',{'key':f'k{i}','ij':json.dumps({'id':f'k{i}','genre':'ideal','mode':'text','text':x,'date':'x'}),'by':'u:p1','t':1798000000000,'rx':{},'reps':[],'aiSeen':{}}] for i,x in enumerate(['夜だけ開く自習室','傘を貸し出す箱'])]
S="[...document.querySelectorAll('.mw')].map(w=>{const d=w.querySelector('.dch,.msl'),c=getComputedStyle(d),r=d.getBoundingClientRect(),n=w.querySelector('.mn').getBoundingClientRect();return {id:w.dataset.id,x:r.x,w:Math.round(d.offsetWidth),bg:c.backgroundColor+c.boxShadow,o:+getComputedStyle(w.querySelector('.mn')).opacity,cls:w.className.replace(/mw|lv\\d|say/g,'').trim(),n:[n.x,n.y,n.right,n.bottom]}})"
def hit(L): return [(a['id'],b['id']) for i,a in enumerate(L) for b in L[i+1:] if a['o']>.3 and b['o']>.3 and min(a['n'][2],b['n'][2])-max(a['n'][0],b['n'][0])>1 and min(a['n'][3],b['n'][3])-max(a['n'][1],b['n'][1])>1]
async def one(b,n,chars,t,vp=(393,852)):
  ctx,pg,errs=await mk(b,'u1',docs=[['members/u1',{'t':1}]]+C[:chars]+B,vp=vp,box=True);await ctx.add_init_script(clock(t)+"window.IB_SKY=1");await enter(pg);await pg.wait_for_timeout(1000)
  await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'));location.hash='club'");await pg.wait_for_timeout(1200);await pg.evaluate("document.querySelector('#ctabs [data-t=m]').click()");await pg.wait_for_timeout(500)
  seen={};H=0;bub=set()
  for i in range(60):
    L=await pg.evaluate(S);bad=hit(L);H+=len(bad);bad and print(n,i,bad)
    for a in L: seen.setdefault(a['id'],set()).add(a['cls'].split(' ')[0]);assert 'rgba(0, 0, 0, 0)none'==a['bg'],a
    x=await pg.evaluate("[...document.querySelectorAll('.mwb:not([hidden])')].map(e=>{const r=e.getBoundingClientRect(),f=document.querySelector('#mroom').getBoundingClientRect();return [e.textContent,r.left>=f.left-1&&r.right<=f.right+1&&r.top>=f.top,[r.left-f.left,f.right-r.right,r.top-f.top,e.style.marginLeft,e.parentNode.className,e.parentNode.style.left,e.parentNode.getBoundingClientRect().x-f.left]]})");[bub.add(y[0]) for y in x];assert all(y[1] for y in x),x
    if SH and i in (6,14,24,34,44,54):await pg.screenshot(path=f'{SH}/rm_{n}{i}.png')
    await pg.wait_for_timeout(330)
  assert await pg.evaluate("[...document.querySelectorAll('.mw .lid')].every(i=>i.complete&&i.naturalWidth)");assert n!='night' or await pg.evaluate("[...document.querySelectorAll('.mw .lid')].filter(i=>getComputedStyle(i).opacity==='1').length")==2,'夜に目が開いている'
  p0=await pg.evaluate("[...document.querySelectorAll('.mw')].map(w=>w.style.left)");await pg.evaluate("document.querySelector('#ctabs [data-t=m]').click()");p1=await pg.evaluate("[...document.querySelectorAll('.mw')].map(w=>w.style.left)")
  print(n,len(L),{k:sorted(v-{''}) for k,v in seen.items()},'重なり',H,bub,errs)
  assert sorted(p0)==sorted(p1),'場所が飛んだ';assert len(L)==min(6,3+chars) and len({a['w'] for a in L})==1 and H==0 and not errs
  if n!='night':assert all(v-{''} for v in seen.values()),'動かない子がいる';assert bub;assert any('walk' in v for v in seen.values()),'だれも歩かない'
  else:assert not any(v-{''} for v in seen.values())
  await ctx.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(one(b,'five',2,'2026,11,25,9,9'),one(b,'six',5,'2026,11,25,9,9'),one(b,'night',2,'2026,11,25,1,9'),one(b,'pc',2,'2026,11,25,9,9',(1300,800)));await b.close()
asyncio.run(main())
