# みんなの答え：お題への答えだけが集まる／0枚なら書く画面／困りごとの本人だけが1枚えらべる／えらばれた人に知らせ／問いかけの週・先週のお題／手書きと長い文
import asyncio,time,datetime,sys
from ibtest import *
from playwright.async_api import async_playwright
SH=sys.argv[1] if len(sys.argv)>1 else ''
T=int(time.time()*1000)-9000
def wk(d): y,w,_=d.isocalendar();return f'{y}-W{w}'
W=wk(datetime.date.today());PW=wk(datetime.date.today()-datetime.timedelta(7))
Q='傘を忘れた日に、いつも困る';PQ='朝起きられない'
def ip(i,t,by,g='ideal',**k): return [f'ideas/{i}',{'ij':json.dumps({'id':i,'genre':g,'mode':'text','text':t,'date':'x',**k}),'genre':g,'by':by,'t':T-int(i[1:])}]
M=[[f'members/{u}',{'t':1}] for u in ('u1','p1','p2','p3','p4')]
q=[ip('i1',Q,'p1','trouble',od=1),ip('i2',PQ,'p4','trouble',od=1),['elec/odai_'+W,{'w':W,'id':'i1','t':1}],['elec/odai_'+PW,{'w':PW,'id':'i2','t':1}]]
A=[ip('i10','駅の改札に、返す場所を選べる傘立て','p2',theme=Q),ip('i11','雨の日だけ開く「相合い傘」掲示板。同じ方向に帰る人が見つかる。傘のない人は駅名を書いておくと、傘のある人から声がかかる。話すきっかけにもなって、知らない学科の人とも友だちになれる。','p3','other',theme=Q),
 ip('i12','','p4',mode='hand',ar=1.3,strokes=[{'p':[[.2,.6],[.3,.3],[.5,.2],[.7,.3],[.8,.6],[.2,.6]],'c':'#1f1b17','w':.02},{'p':[[.5,.6],[.5,.9],[.42,.88]],'c':'#1f1b17','w':.02}],theme=Q),ip('i13','ただの紙。お題とは関係ない','p2')]
P1=[ip('i20','前の週の答え','p2',theme=PQ)]
CARDS="[...document.querySelectorAll('.ani')].map(x=>x.dataset.id)"
async def go(b,docs,uid,vp=(393,740)):
  ctx,pg,errs=await mk(b,uid,docs=M+docs,vp=vp,box=True);await ctx.add_init_script("window.IB_SKY=1");await enter(pg);await pg.wait_for_function("window.odRaw",timeout=15000);await pg.wait_for_timeout(2500)
  await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))");return ctx,pg,errs
async def shot(pg,n):
  if SH:await pg.wait_for_timeout(700);await pg.screenshot(path=f'{SH}/an_{n}.png')
async def see(b):
  ctx,pg,errs=await go(b,q+A+P1,'u1');await shot(pg,'home');print('home',await pg.evaluate("document.querySelector('.anh').innerText"));assert await pg.evaluate("document.querySelector('.anh.new').innerText")=='みんなの答え 3枚'
  await pg.click('#bxTheme span');await pg.wait_for_timeout(600);assert await pg.evaluate(CARDS)==['i10','i11','i12'];assert await pg.evaluate("!document.querySelector('#anPick')&&!document.querySelector('.odtag')?.checkVisibility()");await shot(pg,'see')
  await pg.evaluate("document.querySelector('.anc').scrollTo(9999,0)");await pg.wait_for_timeout(700);assert await pg.evaluate("document.querySelector('.ann').textContent")=='3 / 3';await shot(pg,'hand')
  await pg.click('#anPrev');await pg.wait_for_timeout(500);assert await pg.evaluate(CARDS)==['i20'];assert PQ in await pg.evaluate("document.querySelector('.anq').textContent");await shot(pg,'prev');await pg.click('#anNow');await pg.wait_for_timeout(300);assert len(await pg.evaluate(CARDS))==3
  await pg.click('#anWrite');await pg.wait_for_timeout(700);assert await pg.evaluate("document.querySelector('#pad').classList.contains('on')&&document.querySelector('#odai').getAttribute('aria-pressed')=='true'")
  await pg.fill('#tarea','わたしの答え');await pg.click('#pSend');await pg.wait_for_timeout(6500);await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))")
  await pg.evaluate("IB.answers()");await pg.wait_for_timeout(600);assert await pg.evaluate("document.querySelector('.ani').innerText.includes('あなたの答え')&&document.querySelectorAll('.ani').length==4")
  print('see',errs);assert not errs;await ctx.close()
async def author(b):
  ctx,pg,errs=await go(b,q+A,'p1');await pg.wait_for_function("/答えが3枚/.test(document.querySelector('#toast').textContent)",timeout=12000)
  await pg.evaluate("IB.answers()");await pg.evaluate("document.querySelector('.anc').scrollTo({left:document.querySelectorAll('.ani')[1].offsetLeft-20,behavior:'instant'})");await pg.wait_for_timeout(700);await shot(pg,'author');await pg.click('#anPick');await pg.wait_for_timeout(500);await shot(pg,'ask');await pg.click('#askY');await pg.wait_for_timeout(1200)
  assert await pg.evaluate(f"window.__MOCK.docs.get('elec/odpick_{W}').id")=='i11';assert await pg.evaluate("document.querySelector('.ani').classList.contains('pk')&&!document.querySelector('#anPick')");await shot(pg,'picked')
  print('author',errs);assert not errs;await ctx.close()
async def won(b):
  ctx,pg,errs=await go(b,q+A+[['elec/odpick_'+W,{'w':W,'id':'i10','by':'p1','t':1}]],'p2');await pg.wait_for_function("/選ばれました/.test(document.querySelector('#toast').textContent)",timeout=12000);await shot(pg,'won');print('won',errs);assert not errs;await ctx.close()
async def none(b):
  ctx,pg,errs=await go(b,q,'u1');assert await pg.evaluate("document.querySelector('.anh').hidden");await pg.click('#bxTheme span');await pg.wait_for_timeout(700);assert await pg.evaluate("document.querySelector('#pad').classList.contains('on')&&!document.querySelector('.anq')");await ctx.close()
  ctx,pg,_=await go(b,[['elec/odai_'+W,{'w':W,'id':'','t':1}]],'u1');th=await pg.evaluate('THEME');await ctx.close()
  ctx,pg,e2=await go(b,[['elec/odai_'+W,{'w':W,'id':'','t':1}],ip('i30','問いかけへの答え','p2',theme=th)],'u1');await pg.evaluate("IB.answers()");assert await pg.evaluate(CARDS)==['i30'];print('none',errs,e2);assert not errs and not e2;await ctx.close()
async def size(b):
  for n,vp in (('se',(320,568)),('land',(740,360)),('pc',(1300,800))):
    ctx,pg,errs=await go(b,q+A+P1,'p1',vp);await shot(pg,n+'h');await pg.evaluate("IB.answers()");await pg.wait_for_timeout(500);await shot(pg,n);r=await pg.evaluate("[document.querySelector('.anp').scrollWidth-innerWidth,document.querySelector('#anPick').offsetHeight]");print(n,r,errs);assert r[0]<=0 and r[1]>=44 and not errs;await ctx.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(see(b),author(b),won(b));await asyncio.gather(none(b),size(b));await b.close()
asyncio.run(main())
