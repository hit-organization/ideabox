# 町おこし大冒険の町をあずける：別の端末で続きから／古い端末が上書きしない／両方で育てたら進んでいる方が残る／ゲーム中は待つ／保管庫に紙として混ざらない
import asyncio,json,ibtest
from playwright.async_api import async_playwright
def town(i=(),g=0,s=None,**k):return {'i':[list(q) for q in i],'s':s or {},'g':g,'w':'','x':0,'q':3,**k}
def tate(h,ts,m=0,n=1,k=0,**z):return {'h':h,'m':m,'n':n,'z':'','u':{},'k':k,'f':0,'t':ts+[town() for _ in range(6-len(ts))],**z}
KI=['ki',1,.5,1];OLD=tate(100,[town([KI],1)])
BIG=tate(700,[town([[k,j//2,.3 if j%2 else .7,3] for j,k in enumerate(['inu','chari','fusen','hanabi'])],9,x=1,y=1),town([KI,['kin_neko',2,.5,1]],2)],1,2,1)
def ls(t,n=1,d='2026-12-01',best='70.0'):return {'ideabox.bouken.tate':json.dumps(t),'ideabox.bouken.kyou':json.dumps({'d':d,'t':3000,'w':'gear','g':'','n':n}),'ideabox.bouken.hoshi':str(n*100),'ideabox.bouken.machi':'1','ideabox.bouken':best}
G="()=>JSON.parse(localStorage['ideabox.bouken.tate']||'null')"
R="()=>{const e=[...__MOCK.docs.entries()].find(([k])=>/\\/_machi$/.test(k));return e?{o:JSON.parse(e[1].mj),u:e[1].u,ij:'ij' in e[1]}:null}"
FAR="([o,u])=>{const e=[...__MOCK.docs.keys()].find(k=>/\\/_machi$/.test(k));__MOCK.docs.set(e,{mj:JSON.stringify(o),u:u||Date.now()+5e3});__MOCK.ls.forEach(l=>{if(/^pv\\//.test(l.r.col||''))l.cb({docs:[],metadata:{fromCache:false},docChanges:()=>[{type:'modified',doc:{id:'_machi',data:()=>JSON.parse(JSON.stringify(__MOCK.docs.get(e)))}}]})})}"
sh=lambda o:{'tate':o['ideabox.bouken.tate'],'kyou':o['ideabox.bouken.kyou'],'hoshi':o['ideabox.bouken.hoshi'],'machi':'1','best':o['ideabox.bouken']}
async def dev(b,l=None,docs=None):
    c,pg,e=await ibtest.mk(b,'mcA',docs=docs,box=True)
    if l:await c.add_init_script("if(self===top&&!localStorage.getItem('t.set')){localStorage.setItem('t.set','1');Object.entries(%s).forEach(([k,v])=>localStorage.setItem(k,v))}"%json.dumps(l))
    await ibtest.enter(pg);await pg.wait_for_function('window.IBS&&IBS.pvReady',timeout=20000);await push(pg);return c,pg,e
async def push(pg):await pg.wait_for_timeout(300);await pg.evaluate('IBS.pvPush()');await pg.wait_for_timeout(300)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();E=[]
    c,A,e=await dev(b,ls(BIG,6));E+=e;r=await A.evaluate(R);assert r and not r['ij'] and json.loads(r['o']['tate'])==BIG,r
    w=await A.evaluate('__MOCK.writes');[await push(A) for _ in range(3)];assert (await A.evaluate(R))['u']==r['u'],'変わっていないのに預け直した'
    docs=await A.evaluate("[...__MOCK.docs.entries()]")
    (c1,B,e1),(c2,C,e2)=await asyncio.gather(dev(b,None,docs),dev(b,ls(OLD,2,'2026-12-05','61.0'),docs));E+=e1+e2
    # 新しい端末：そのまま続きから。保管庫に紙は増えない。ゲームも、その町で始まる
    assert await B.evaluate(G)==BIG and await B.evaluate("localStorage['ideabox.bouken.hoshi']")=='600' and not await B.evaluate("(JSON.parse(localStorage['ideabox.v1']||'[]')).some(x=>!x.id||x.id==='_machi')")
    g=await c1.new_page();await g.goto(ibtest.U.replace('index.html','games/bouken/index.html'));await g.wait_for_function('window.__bk');s=await g.evaluate('__bk.st().tt');assert s['h']==700 and s['m']==1 and s['t'][1]['i'][1][0]=='kin_neko',s;await g.close();await push(B);BIG2=await B.evaluate(G)
    # 古い小さな町が残っていた端末：進んだ町が消えない。日数・最高記録はよい方
    t=await C.evaluate(G);assert t['t'][0]==BIG['t'][0] and t['h']==700 and t['n']==2,t;q=await C.evaluate("[JSON.parse(localStorage['ideabox.bouken.kyou']),localStorage['ideabox.bouken']]");assert q[0]['n']==6 and q[0]['d']=='2026-12-05' and q[1]=='61.0',q
    assert json.loads((await C.evaluate(R))['o']['tate'])==t
    # 片方だけ変わったとき（お金を使って減った）：多い方に戻さず、そのまま受けとる
    X=json.loads(json.dumps(BIG2));X['h']=20;X['t'][1]['i'].append(['bench',3,.2,1]);await B.evaluate(FAR,[sh(ls(X,6)),0]);assert await B.evaluate(G)==X
    # 両方で育てた：町ごとに進んだ方が残り、金の物も減らない
    Y=json.loads(json.dumps(X));Y['t'][0]['g']=12;Y['h']=300;Y['k']=2;Y['t'][0]['s']={'kin_ki':1};await B.evaluate("t=>localStorage.setItem('ideabox.bouken.tate',JSON.stringify(t))",Y)
    Z=json.loads(json.dumps(X));Z['t'][1]['g']=8;Z['k']=2;Z['t'][1]['s']={'kin_ki':1};await B.evaluate(FAR,[sh(ls(Z,7)),0]);t=await B.evaluate(G)
    assert t['t'][0]['g']==12 and t['t'][1]['g']==8 and t['h']==300 and sum(a['s'].get('kin_ki',0) for a in t['t'])>=1 and await B.evaluate("JSON.parse(localStorage['ideabox.bouken.kyou']).n")==7,t
    await push(B);r=await B.evaluate(R);assert json.loads(r['o']['tate'])==t
    # ゲーム中に届いた：町を差しかえず、上書きもしない。ゲームをとじたら合わせて預ける
    await B.evaluate("()=>{let g=document.getElementById('gview');if(!g){g=document.createElement('div');g.id='gview';document.body.append(g)}g.classList.add('on')}")
    V=json.loads(json.dumps(t));V['t'][2]['g']=5;await B.evaluate(FAR,[sh(ls(V,8)),r['u']+9000]);assert await B.evaluate(G)==t
    W=json.loads(json.dumps(t));W['t'][1]['g']=30;await B.evaluate("t=>localStorage.setItem('ideabox.bouken.tate',JSON.stringify(t))",W);await push(B);assert json.loads((await B.evaluate(R))['o']['tate'])==V
    await B.evaluate("document.getElementById('gview').classList.remove('on')");await B.wait_for_timeout(1000);await push(B);f=await B.evaluate(G);assert f['t'][2]['g']==5 and f['t'][1]['g']==30 and json.loads((await B.evaluate(R))['o']['tate'])==f,f
    # 知王伝の進み具合も一緒に：先まで進んだ方、倒した神は両方あわせる。町を持っていない人の分も届く
    await B.evaluate("localStorage.setItem('chiouden.nx.v1',JSON.stringify({stage:3,loop:0,beaten:[1,8,5],best:4}))");r=await B.evaluate(R);await B.evaluate(FAR,[{**r['o'],'chio':json.dumps({'stage':1,'loop':1,'beaten':[1,11],'best':2})},r['u']+20000]);await push(B)
    q=json.loads((await B.evaluate(R))['o']['chio']);assert q['loop']==1 and q['stage']==1 and sorted(q['beaten'])==[1,5,8,11] and q['best']==4 and await B.evaluate(G)==f,q
    c4,F1,e4=await dev(b,{'chiouden.nx.v1':json.dumps({'stage':2,'loop':0,'beaten':[1,8],'best':1})});E+=e4;assert json.loads((await F1.evaluate(R))['o']['chio'])['stage']==2;await c4.close()
    # そろえ直しても、こわれた中身が届いても、町は消えない
    await B.evaluate('IBS.pvResync()');assert await B.evaluate(G)==f
    await B.evaluate(FAR,[{'tate':'{"t":[null,5]}','kyou':'x'},r['u']+199999]);await push(B);assert (await B.evaluate(G))['t'][1]['g']==30 or print(await B.evaluate(G))
    print('errors',E);await b.close();assert not E,E
asyncio.run(main())
