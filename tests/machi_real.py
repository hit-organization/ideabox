# ふだんのテストには入れない（準備は net_real.py と同じ）。本物のfirebaseとルールで、つないだスマホとPCの町がそろうか・電波なしで遊んだ分が消えないか・使い終わっても残るか
import asyncio,json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import net_real as N;from net_real import rest,ibtest,async_playwright
from reads_real import put
def t(h,g):return json.dumps({'h':h,'m':0,'n':1,'z':'','u':{},'k':0,'f':0,'t':[{'i':[['ki',1,.5,1]],'s':{},'g':x,'w':'','x':0,'q':3} for x in g]})
K='ideabox.bouken.tate';GET="JSON.parse(localStorage['%s']||'null')"%K
async def dev(b,uid,town=None):
  c,pg,e,st=await N.ctx(b,uid);await c.route('**/sky.js*',lambda r:r.fulfill(body='',content_type='text/javascript'))
  if town:await c.add_init_script("if(!localStorage['t.s']){localStorage['t.s']=1;localStorage['%s']=%s}"%(K,json.dumps(town)))
  await pg.goto(ibtest.U);await pg.wait_for_function('window.IBS&&IBS.on&&IBS.pvReady',timeout=30000);await pg.wait_for_timeout(2500);return c,pg,e
async def setT(pg,v):await pg.evaluate("v=>{localStorage['%s']=v;IBS.pvPush()}"%K,v)
gs=lambda v:[x['g'] for x in v['t']]
def far():return json.loads(json.loads(rest('pv/a/i/_machi')['fields']['mj']['stringValue'])['tate'])
async def main():
  put('members/a',{'t':1});put('members/pc',{'t':1,'pid':'a'});put('people/a',{'uids':['a','pc']});put('members/z',{'t':1})
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-proxy-server']);ca,A,ea=await dev(b,'a',t(500,[5,2,0]));assert gs(far())==[5,2,0]
    cp,P,ep=await dev(b,'pc');assert gs(await P.evaluate(GET))==[5,2,0];print('1 PCで続きから')
    await setT(P,t(40,[6,2,0]));await A.wait_for_timeout(2500);v=await A.evaluate(GET);assert gs(v)==[6,2,0] and v['h']==40,v;print('2 スマホへ届く')
    await ca.set_offline(True);await setT(A,t(90,[6,9,0]));await setT(P,t(70,[8,2,0]));await P.wait_for_timeout(1500);await ca.set_offline(False)
    for _ in range(12):
      await A.wait_for_timeout(1500);await A.evaluate('IBS.pvPush()');await P.evaluate('IBS.pvPush()')
      if gs(far())==[8,9,0]:break
    await P.wait_for_timeout(2000);print('3 電波なしで両方育てた',gs(far()),gs(await A.evaluate(GET)),gs(await P.evaluate(GET)));assert gs(far())==gs(await A.evaluate(GET))==gs(await P.evaluate(GET))==[8,9,0]
    u=rest('pv/a/i/_machi')['updateTime'];[await x.evaluate('IBS.pvPush()') for x in(A,P,A,P)];await A.wait_for_timeout(2500);assert rest('pv/a/i/_machi')['updateTime']==u;print('4 書きこみは続かない')
    cz,Z,ez=await dev(b,'z');r=await Z.evaluate("import('https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore.js').then(F=>F.getDoc(F.doc(window.__DB,'pv','a','i','_machi'))).then(()=>'読めた',e=>e.code)");assert r=='permission-denied',r;print('5 ほかの人は読めない')
    await P.evaluate("IBS.leave().then(()=>window.__L=1,x=>window.__L=String(x))");await P.wait_for_function('window.__L',timeout=25000);assert await P.evaluate('__L')==1 and await P.evaluate(GET) is None and gs(far())==[8,9,0];print('6 使い終わっても残る')
    print('errors',[x for x in ea+ep+ez if 'ERR_' not in x][:3]);await b.close()
asyncio.run(main())
