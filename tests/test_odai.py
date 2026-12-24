# 今週のお題：「わかる」が多い困りごとが選ばれ、みんな同じになる／紙を消すと問いかけにもどる／前に箱に入れた紙は選ばれない／ホームと投稿画面に出る
import asyncio,time
from ibtest import *
from playwright.async_api import async_playwright
T=int(time.time()*1000)-5000
def bp(i,t,n,g='trouble',by='u:p1',**k): return [f'board/{i}',{'key':'k'+i,'ij':json.dumps({'id':'k'+i,'genre':g,'mode':'text','text':t,'date':'x',**k}),'by':by,'t':T,'rx':{'same':n},'reps':[],'aiSeen':{}}]
def ip(i,t,**k): return [f'ideas/{i}',{'ij':json.dumps({'id':i,'genre':'trouble','mode':'text','text':t,'date':'x',**k}),'genre':'trouble','by':'p2','t':T}]
M=[['members/u1',{'t':1}],['members/p1',{'t':1}]]
B=[bp('b1','別の困りごとです',1),bp('b2','傘を忘れた日に、いつも困る',3),bp('b3','理想の紙は選ばない',9,g='ideal'),bp('b4','お題への答えは選ばない',9,theme='x'),bp('b5','長い文の紙。'.replace('。','')*9,9)]
OLD=ip('i1','前から箱にある紙です'); NEW=ip('i2','新しく箱に入れた困りごと',od=1)
Q="[THEME,window.odMine,document.querySelector('#bxTheme').textContent,[...window.__MOCK.docs.keys()].filter(k=>/odai_/.test(k)).map(k=>window.__MOCK.docs.get(k).id)]"
async def go(b,docs,uid='u1'):
  ctx,pg,errs=await mk(b,uid,docs=M+docs,vp=(393,740),box=True);await enter(pg);await pg.wait_for_function("window.odRaw",timeout=15000);await pg.wait_for_timeout(1500);return ctx,pg,errs
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    ctx,pg,errs=await go(b,B+[OLD,NEW]);r=await pg.evaluate(Q);print(r)
    assert r[0]=='傘を忘れた日に、いつも困る' and r[1] and r[2]==r[0] and r[3]==['kb2']
    # 左上のボタンは、お題にじゃまされず全部押せる。お題の文は、ボタンの列より下
    await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))")
    ng=await pg.evaluate("(()=>{const m=document.querySelector('.betc').getBoundingClientRect(),t=document.querySelector('#bxTheme span').getBoundingClientRect();let n=t.top<m.bottom-1?100:0;for(let x=m.left+2;x<m.right;x+=6)for(let y=m.top+2;y<m.bottom;y+=6)if(!document.elementFromPoint(x,y).closest('.betc'))n++;return n})()");print('menu ng',ng);assert ng==0
    await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'));document.querySelector('.bnote').click()");await pg.wait_for_timeout(900)
    v="!document.querySelector('#odN').hidden"
    assert r[0] in await pg.evaluate("document.querySelector('#odai').innerText")
    await pg.evaluate("document.querySelector('.st[data-g=trouble]').click()");assert not await pg.evaluate(v)
    await pg.evaluate("document.querySelector('#odai').click()");assert await pg.evaluate(v)
    await pg.evaluate("document.querySelector('.st[data-g=ideal]').click()");assert not await pg.evaluate(v)
    print('errors',errs);assert not errs;await ctx.close()
    w=None
    for name,docs,uid,want in [('前からの紙だけ',[OLD],'u1',None),('知らせてから入れた紙',[OLD,NEW],'u1','新しく箱に入れた困りごと'),('自分の紙',B,'p1','傘を忘れた日に、いつも困る')]:
      ctx,pg,errs=await go(b,docs,uid);r=await pg.evaluate(Q);w=await pg.evaluate("weekKey()");print(name,r)
      assert (r[0]==want and r[1]) if want else (not r[1] and r[0] and r[3]==[''])
      if uid=='p1': assert await pg.evaluate("localStorage.getItem('ideabox.odaiMe')")==w
      assert not errs,errs;await ctx.close()
    ctx,pg,errs=await go(b,[bp('b1','別の困りごとです',9),['elec/odai_'+w,{'w':w,'id':'kgone','t':1}]]);r=await pg.evaluate(Q);print('消された紙',r);assert not r[1] and r[0]!='別の困りごとです'
    ctx2=[await pg.evaluate(f"odLines({json.dumps(t)})") for t in ['朝起きられない','傘を忘れた日に、1日だけ借りられたら','学食の席が昼にすぐ埋まって、友だちと一緒に座れない日が多い']];print(ctx2);assert [len(x) for x in ctx2]==[1,2,3] and ctx2[1][1].startswith('1日')
    print('errors',errs);assert not errs;await b.close()
asyncio.run(main())
