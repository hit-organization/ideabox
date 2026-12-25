# 総選挙：1〜9日の紙の画面がはみ出さない／一度1位になった紙は候補に入らない／1位の人にも開票前は知らせない／開票を見る前に1位が出ない／投票しても見ていたカードのまま／長い文は押すと全部読める／夜のAI部員の絵が出る
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
G=['trouble','ideal','trend','news','other']
W=['傘を貸し出す箱','学食の空席マップ','朝だけ開く図書室','ねこの出席確認','長い文の紙。'*40]
D=[['members/u1',{'t':1}]]+[[f'board/b{i}',{'key':f'k{i}','ij':json.dumps({'id':f'k{i}','genre':G[i],'mode':'text','text':W[i],'date':'2027.1.1'}),'by':f'u:p{i}','t':1798000000000-i,'rx':{},'reps':[],'aiSeen':{}}] for i in range(5)]
def clock(t): return "(()=>{const O=Date,k=new O(%s).getTime()-O.now();window.Date=class extends O{constructor(...a){a.length?super(...a):super(O.now()+k)}static now(){return O.now()+k}}})();"%t
async def go(b,t,docs=None):
  ctx,pg,errs=await mk(b,'u1',docs=docs or D,vp=(393,740),box=True);await ctx.add_init_script(clock(t));await enter(pg)
  await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'));location.hash='club'");await pg.wait_for_timeout(1800);return ctx,pg,errs
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    ctx,pg,errs=await go(b,'2027,0,20,1,15')
    await pg.evaluate("document.querySelector('#ctabs [data-t=m]').click()");await pg.wait_for_timeout(1200)
    n=await pg.evaluate("[...document.querySelectorAll('.msl')].map(i=>i.naturalWidth)");print('sleep',n);assert len(n)==3 and all(n)
    await pg.evaluate("document.querySelector('#ctabs [data-t=e]').click()");await pg.wait_for_timeout(700)
    print('cards',await pg.evaluate("[...document.querySelectorAll('.cand .mt')].map(x=>x.textContent.slice(0,8))"))
    assert await pg.evaluate("document.querySelectorAll('.cand').length")==5
    assert await pg.evaluate("(()=>{const m=document.querySelector('.cand .mini.more');const a=m.offsetHeight;m.click();return m.offsetHeight>a})()")
    await pg.evaluate("document.querySelector('#eR').click()");await pg.wait_for_timeout(900);x=await pg.evaluate("document.querySelector('#eCar').scrollLeft");assert x>100
    await pg.evaluate("document.querySelectorAll('.vbtn')[1].click()");await pg.wait_for_timeout(700)
    y=await pg.evaluate("document.querySelector('#eCar').scrollLeft");print('scroll',x,y);assert abs(x-y)<4 and await pg.evaluate("!!document.querySelector('.cand.voted')")
    print('errors',errs);assert not errs;await ctx.close()
    V=[['elec/2027-1',{'c':['b0','b1','b2','b3','b4'],'t':1}]]
    K=[[f'chars/z{i}',{'id':f'z{i}','name':f'子{i}','by':'p9','t':1000+i,'likes':['trouble'],'p':'x','st':'x','freq':1,'tone':'hot'}] for i in range(20)]
    # AI部員が20体「困りごと」を推しても、人の票が多い紙が1位。締め切り後の票は数えない
    vt=lambda i,p,t=1:[f'votes/2027-1_q{i}',{'m':'2027-1','pid':p,'by':f'q{i}','t':t}]
    ctx,pg,errs=await go(b,'2027,0,25,12,30',D+V+K+[vt(1,'b2'),vt(2,'b2'),vt(3,'b1')]+[vt(i,'b0',4102444800000) for i in range(4,8)])
    await pg.evaluate("document.querySelector('#ctabs [data-t=e]').click()");await pg.wait_for_timeout(700)
    assert not await pg.evaluate("!!document.querySelector('.yaru,.hofi')"),'開票前に1位が見えている'
    await pg.evaluate("document.querySelector('#eOpen').click()");await pg.wait_for_selector('#eClose',timeout=90000);t=await pg.inner_text('.eshow');print(t.replace('\n',' ')[:200]);assert '推し' in t;await pg.wait_for_timeout(700);await pg.screenshot(path=OUT+'/elec_final.png')
    await pg.evaluate("document.querySelector('#eClose').click()");await pg.wait_for_timeout(1500)
    assert await pg.evaluate("!!document.querySelector('.yaru')&&!!document.querySelector('.hofi')")
    h=await pg.evaluate("JSON.parse(localStorage['ideabox.hof'])[0]");print('1位',h['id'],h['votes']);assert (h['id'],h['votes'])==('b2',2)
    await ctx.close();ctx,pg,errs=await go(b,'2027,0,25,12,30',D+V+K)
    await pg.evaluate("document.querySelector('#ctabs [data-t=e]').click()");await pg.wait_for_timeout(700)
    await pg.evaluate("document.querySelector('#eOpen').click()");await pg.wait_for_selector('#eClose',timeout=20000);t=await pg.inner_text('.eshow');print('票なし',t[:40]);assert '1位は、なし' in t and '推し' in t
    await pg.screenshot(path=OUT+'/elec_none.png');assert not await pg.evaluate("JSON.parse(localStorage['ideabox.hof']||'[]').length")
    print('errors',errs);assert not errs;await ctx.close()
    H=[['elec/hof_2026-12',{'m':'2026-12','h':json.dumps({'m':'2026-12','id':'b1','idea':{'id':'k1','genre':'ideal','mode':'text','text':W[1]},'votes':5,'kw':'x','t':1}),'t':1}]]
    ctx,pg,errs=await go(b,'2027,0,3,12,0',D+H)
    await pg.evaluate("document.querySelector('#posts>*').click()");await pg.wait_for_timeout(900)
    w=await pg.evaluate("(()=>{const t=document.querySelector('#tpage .tbody');return [t.clientWidth,t.scrollWidth,!!document.querySelector('#osuB')]})()");print('thread',w);assert w[0]==w[1] and w[2]
    await ctx.close();ctx,pg,errs=await go(b,'2027,0,12,12,0',D+H)
    await pg.evaluate("document.querySelector('#ctabs [data-t=e]').click()");await pg.wait_for_timeout(700)
    c=await pg.evaluate("[...document.querySelectorAll('.cand .mt')].map(x=>x.textContent.slice(0,8))");print('cands',c);assert len(c)==4 and W[1][:8] not in c
    print('errors',errs);assert not errs;await ctx.close()
    M=[[k,dict(v,by='u:u1') if k=='board/b0' else v] for k,v in D]+[['elec/2027-1',{'c':['b0','b1','b2'],'t':1}],['votes/2027-1_p1',{'m':'2027-1','pid':'b0','by':'p1','t':1}],['votes/2027-1_p2',{'m':'2027-1','pid':'b0','by':'p2','t':1}],['votes/2027-1_p3',{'m':'2027-1','pid':'b0','by':'p3','t':1}],['votes/2027-1_p4',{'m':'2027-1','pid':'b0','by':'p4','t':1}]]
    ctx,pg,errs=await go(b,'2027,0,25,12,30',M)
    await pg.evaluate("document.querySelector('#ctabs [data-t=e]').click()");await pg.wait_for_timeout(9000)
    W1="((JSON.parse(localStorage['ideabox.medal']||'{}').er)||{}).w||''"
    assert not await pg.evaluate(W1),'開票前に1位のメダルが届いた'
    await pg.evaluate("document.querySelector('#eOpen').click()");await pg.wait_for_selector('#eClose',timeout=60000)
    await pg.wait_for_function(W1,timeout=40000)
    print('errors',errs);assert not errs;await b.close()
asyncio.run(main())
