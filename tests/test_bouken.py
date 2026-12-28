"""アイデア大冒険：毎回ちがうコースを自動で最後まで走りぬける・5つの世界を全部通る・落ちても止まらない・力が使える・音楽が切りかわる・最後にアイデアを箱に入れられる・はみ出さない"""
import asyncio, ibtest
from playwright.async_api import async_playwright
U = ibtest.U.replace('index.html', 'games/bouken/index.html')
BOT = r"""(o)=>{const G=window.__bs=window.__bs||{}; /* 先を見て跳ぶだけの自動操作。o.pow=力も使う */
const k=__bk,K=k.K;let h=G.h||0,n=0,was=G.was||0,rec=[],px=0,stuck=0,maxs=0,seg={},last='',splash=0,hurt=0,li=0,shots=[];
while(n++<(o.max||9000)){const s=k.st(),C=k.C;if(s.st!=='play')break;if(s.w!==last){last=s.w;seg[last]=n}
 let j=0;K.r=1;K.l=0;const v=Math.max(1.5,s.vx),T=C.train;
 if(s.held>=0){if(s.th>.45&&s.om>.01)j=was?0:1;K.r=0}
 else if(s.gr){}
 else if(s.on){const e=C.land.find(a=>s.x>=a[0]&&s.x<=a[1]),ed=e?e[1]:1e9,spr=C.springs.some(q=>q.x>s.x-20&&q.x<ed+40&&q.x-s.x<70);
  const p=k.pl.ride,pe=p&&!p.tr?p.x+p.w/2:1e9,hit=C.hits.find(q=>!q.hit&&q.x+q.w/2>s.x&&q.x-s.x<v*9+8+(p&&p.vx||0)*0&&Math.abs(q.y-s.y)<6);
  const nx=p&&!p.tr&&C.plats.some(q=>q!==p&&q.x-q.w/2-pe<16&&q.x>p.x&&Math.abs(q.y-p.y)<9);
  if(hit)h=22;else if(e&&s.y===0&&s.x>ed-v*3&&!spr&&!(C.land.some(a=>Math.abs(a[0]-ed)<1)))h=24;else if(s.y<0&&p&&!p.tr&&s.x>pe-v*3&&!nx&&p.y>-70)h=24}
 else if(o.pow&&s.vy>1&&!s.pu&&s.y>-30&&!C.land.some(a=>s.x+v*8>=a[0]&&s.x+v*8<=a[1])&&h<=0)h=was?0:14;
 if(h>0){h--;j=1}was=j;K.j=j;const y0=s.y;k.step();const q=k.st();if(q.y===12&&q.vy<-6)splash++;if(k.pl.inv===54)hurt++;if(Math.abs(q.x-px)<.2)stuck++;else stuck=0;maxs=Math.max(maxs,stuck);px=q.x}
if(o.keep){G.h=h;G.was=was;k.render()}else{K.r=K.j=0}const s=k.st();return{sec:+(n/60).toFixed(1),st:s.st,stage:s.stage,been:s.been,seg,lights:s.lights,pool:s.pool.length,splash,hurt,maxs,x:s.x|0}}"""
OVER = "[...document.querySelectorAll('.on h1,.on p,.on .btn,.on .mx,.on textarea,.on .who button,.on small,body:not(.menu) .pad button,#word.on b,#word.on small')].filter(x=>{const r=x.getBoundingClientRect();return r.width&&(r.left<-.5||r.right>innerWidth+.5||r.bottom>innerHeight+.5)}).map(x=>x.id||x.textContent)"
async def page(b, vp, go=True):
    c, pg, e = await ibtest.mk(b, 'u1', [], vp=vp); await pg.goto(U); await pg.wait_for_function('window.__bk', timeout=30000)
    if go: await pg.click('#start'); await pg.evaluate('__bk.stop();for(let i=0;i<140&&__bk.st().st!=="play";i++)__bk.step()')
    return c, pg, e
async def whole(b, pw):
    c, pg, e = await page(b, (390, 844)); seen = set()
    for _ in range(4):
        r = await pg.evaluate(BOT, {'pow': pw}); assert r['st'] == 'goal' and sorted(r['been']) == ['conv', 'eki', 'fest', 'lib', 'rain'], r
        assert 40 < r['sec'] < 80 and r['maxs'] < 60 and r['pool'] >= 5, r; seen.add(r['x']); print(r['lights'], end=' '); await pg.evaluate("document.querySelector('#again').onclick();__bk.stop()")
    assert len(seen) > 1, seen; assert not e, e; await c.close()
async def rules(b):
    c, pg, e = await page(b, (390, 844))
    # 水に落ちても止まらず、岸へ上がって走りつづける
    s = await pg.evaluate("(()=>{const k=__bk;k.warp('lib',60);const g=k.C.gaps[0];k.warp('lib',g[0]-30);k.C.gaps.length=0;k.C.land.length=0;k.C.land.push([-900,k.pl.x+5],[k.pl.x+260,9e4]);k.C.plats.length=k.C.springs.length=k.C.wires.length=k.C.boxes.length=k.C.hits.length=0;k.C.end=9e4;const x=k.pl.x;k.K.r=1;let sp=0;for(let i=0;i<240;i++){k.step();if(k.pl.vy===-6.6)sp++}k.K.r=0;return {sp,y:k.pl.y,on:k.pl.on,d:k.pl.x-x}})()")
    assert s['sp'] >= 1 and s['on'] and s['y'] == 0 and s['d'] > 300, s
    # 直前の世界の力。空中で1回だけ
    for p in ('', 'conv', 'rain', 'lib', 'fest', 'eki'):
        s = await pg.evaluate("""p=>{const k=__bk;k.warp('conv',60);k.pow(p);k.K.j=1;for(let i=0;i<20;i++)k.step();k.K.j=0;k.step();const a=k.st();k.K.j=1;k.step();const b=k.st();let my=0,x=b.x;for(let i=0;i<26;i++){k.step();my=Math.min(my,k.pl.y)}k.K.j=0;for(let i=0;i<4;i++)k.step();return {a:a.pu,b:b.pu,rise:my,dx:k.pl.x-x,kasa:b.kasa,on:b.on}}""", p)
        assert s['a'] == 0 and s['b'] == 1, (p, s); assert {'': s['rise'] < -60, 'conv': s['on'] or s['rise'] > -56, 'rain': s['kasa'], 'lib': s['rise'] < -90, 'fest': s['dx'] > 60, 'eki': s['dx'] > 80}[p], (p, s)
    # 上の紙は跳んで、下の紙は走って取る
    for up in (0, 1):
        s = await pg.evaluate("""up=>{document.querySelector('#again').onclick();const k=__bk;k.stop();const o=k.st().opts;k.pl.x=k.C.end-12;k.pl.vx=2;if(up){k.pl.y=-50;k.pl.on=false}k.K.r=1;for(let i=0;i<60&&k.st().w==='town';i++){k.pl.x=Math.min(k.pl.x,k.C.end-2);if(up)k.pl.y=-50;k.step()}k.K.r=0;return [o,k.st().w]}""", up); assert s[1] == s[0][1 - up], (up, s)
    # 電線・ちょうちん・電車に乗れる
    s = await pg.evaluate("""()=>{const k=__bk,o={};for(let n=0;n<40&&!o.wire;n++){k.warp('conv',60);const w=k.C.wires[0];if(w){k.pl.x=w.x0+30;k.pl.y=w.y0-20;k.pl.on=false;for(let i=0;i<40;i++)k.step();o.wire=k.st().gr}}
     k.warp('fest',60);const a=k.C.swings[0];k.pl.x=a.x-4;k.pl.y=-50;k.pl.on=false;for(let i=0;i<30;i++)k.step();o.held=k.st().held;k.warp('eki',60);const T=k.C.train;k.pl.x=T.x0+60;k.pl.y=-60;k.pl.on=false;const x=T.x0;for(let i=0;i<120;i++)k.step();o.train=k.C.train.x0-x;o.tr=!!k.pl.ride;return o}""")
    assert s['wire'] and s['held'] == 0 and s['train'] > 100 and s['tr'], s
    assert not e, e; await c.close()
async def music(b):
    # さわるまで鳴らさない・世界の曲に変わる・1つ前の世界の楽器が重なる・消せて、IDEA BOX と同じ設定に残る
    c, pg, e = await page(b, (390, 844), False); now = lambda *w: pg.wait_for_function("w=>JSON.stringify(MU.info().now.sort())===JSON.stringify(w.sort())", arg=list(w), timeout=20000)
    assert await pg.evaluate("MU.info().state") is None; await pg.click('#start'); await pg.evaluate('__bk.stop();for(let i=0;i<140&&__bk.st().st!=="play";i++)__bk.step()'); await now('bed:town')
    go = "()=>{const k=__bk;k.pl.x=k.C.end-8;k.pl.vx=2;k.K.r=1;for(let i=0;i<12;i++)k.step();for(let i=0;i<60;i++)k.step();k.K.r=0;return k.st().been}"
    a = (await pg.evaluate(go))[0]; await now('bed:' + a); z = (await pg.evaluate(go))[1]; await now('bed:' + z, 'car:' + a)
    await pg.evaluate("MU.toggle()"); await now(); assert await pg.evaluate("localStorage.getItem('ideabox.bgm')") == 'off'; assert not e, e; await c.close()
PUT = "([t,d,h])=>{localStorage.setItem('ideabox.bouken.tate',JSON.stringify(t));localStorage.setItem('ideabox.bouken.machi',d);localStorage.setItem('ideabox.bouken.hoshi',h)}"
# 光 n こで箱に入り、選ぶ札が出たら i 番目を押す。最後の画面まで進めて、通った場面を返す
END = "([n,i])=>{const k=__bk,q=[];k.warp(null,60);k.lit(n);k.pl.x=k.C.end-4;k.pl.vx=2;k.K.r=1;for(let i=0;i<8;i++)k.step();k.K.r=0;for(let j=0;j<2400&&k.st().st!=='card';j++){k.step();if(j%15===0)k.render();const b=k.st().bq;if(b!==undefined&&b!==q[q.length-1])q.push(b);if(b==='erabu')document.querySelectorAll('#er button')[i].click()}const s=k.st();return [q,s.tt.b,s.tt.h,s.done,s.hoshi]}"
ALL = ['chari', 'fusen', 'hanabi', 'shashin', 'suberi', 'eki', 'inu', 'aqua']
async def at(pg, b, h, d, st=0): await pg.evaluate(PUT, [{'b': b, 'h': h, 'o': []}, d, st]); await pg.reload(); await pg.wait_for_function('window.__bk'); n = await pg.evaluate('[__bk.st().night,document.querySelector("#yoru").hidden]'); await pg.click('#start'); await pg.evaluate('__bk.stop()'); return n
async def machi(b):
    # はじめは色のある町 → スタートで色がぬける。光がたまると2つから1つ選んで建てる。建てた物と残りの光は端末に残る
    c, pg, e = await page(b, (390, 844), False); assert await pg.evaluate("__bk.st().done") is None
    await pg.click('#start'); await pg.evaluate("__bk.stop();for(let i=0;i<140;i++)__bk.step()"); assert await pg.evaluate("[__bk.st().done,__bk.st().st]") == [0, 'play']
    assert await pg.evaluate(END, [30, 0]) == [[], [], 30, 0, 0]; assert await pg.inner_text('#res') == 'つぎの建物まで、光 あと30'        # 足りないときは、ためて次へ
    await pg.evaluate("document.querySelector('#again').onclick();__bk.stop()"); assert await pg.evaluate(END, [40, 1]) == [['erabu', 'tatsu'], ['chari'], 10, 1, 0]
    await pg.reload(); await pg.wait_for_function('window.__bk'); assert await pg.evaluate("[__bk.st().tt.b,__bk.st().tt.h,__bk.st().done]") == [['chari'], 10, 1]
    # 町と、箱までの道にならぶ
    await pg.click('#start'); await pg.evaluate('__bk.stop()'); assert await pg.evaluate("[__bk.C.deco.some(o=>o.n==='t_chari1'),__bk.C.deco.some(o=>o.n==='kouji')]") == [True, True]; assert await pg.evaluate("()=>{let n=0;for(let i=0;i<20;i++){__bk.warp(null,60);n+=__bk.C.deco.some(o=>o.n==='t_chari1')}return n}") == 20
    # 1回に建つのは2つまで。同じ建物は3段目まで。こわれた記録でも動く
    r = await pg.evaluate(END, [2000, 0]); assert r[0].count('erabu') == 2 and len(r[1]) == 3, r
    await at(pg, ALL * 3, 0, 12); r = await pg.evaluate(END, [900, 0]); assert r[0] == ['sora'] and len(r[1]) == 24 and r[4] == 900, r; assert '秒' in await pg.inner_text('#res')
    await at(pg, ['inu'] * 9 + ['nai'], 5, 2); assert await pg.evaluate("[__bk.st().tt.b.length,__bk.MACHI.lv.inu]") == [3, 3]
    for bad in ('{', '{"b":5}', 'null', '{"b":["constructor"],"h":"x","o":7}'):
        await pg.evaluate("v=>localStorage.setItem('ideabox.bouken.tate',v)", bad); await pg.reload(); await pg.wait_for_function('window.__bk'); await pg.click('#start'); await pg.evaluate('__bk.stop()'); assert await pg.evaluate(END, [500, 0]), bad
    assert not e, e; await c.close()
async def michi(b):
    # 建てた物が走る道に出て、ちゃんと働く。全部建てても、最後まで約1分で走りぬける
    c, pg, e = await page(b, (390, 844), False); await at(pg, ALL * 2, 0, 12)
    go = """([k,n])=>{const g=__bk,C=()=>g.C;for(let i=0;i<400;i++){g.MACHI.bag=[k];g.warp('rain',60);if(C().kinds.includes('+'+k))break}const c=C(),x=k==='chari'||k==='shashin'?c.rides[0].x:k==='fusen'?c.fus[0].x-50:k==='hanabi'?c.springs.find(q=>q.n).x:k==='suberi'?c.wires.find(w=>w.sl).x0-60:c.gaps.find(q=>q[2]==='track')[0]-30;
      g.pl.x=x-50;g.pl.y=0;g.pl.on=true;g.K.r=1;const o={top:0,bike:0,bun:0,gr:0,tr:0,wet:0,hit:0,l:g.st().lights,x:g.pl.x};for(let i=0;i<n;i++){g.K.j=k==='fusen'&&g.pl.x>x-6&&g.pl.x<x+30?1:0;g.step();o.top=Math.min(o.top,g.pl.y);o.bike=Math.max(o.bike,g.pl.bike||0);o.bun=Math.max(o.bun,g.pl.bun||0);if(g.pl.gr)o.gr=1;if(g.pl.ride&&g.pl.ride.tr)o.tr=1;if(g.pl.vy===-6.6)o.wet++;if(g.pl.inv===54)o.hit++}g.K.r=g.K.j=0;o.l=g.st().lights-o.l;o.x=g.pl.x-o.x;return o}"""
    r = {k: await pg.evaluate(go, [k, n]) for k, n in (('chari', 90), ('fusen', 200), ('hanabi', 50), ('shashin', 90), ('suberi', 90), ('eki', 90))}
    assert r['chari']['bike'] > 200 and r['chari']['hit'] == 0 and r['chari']['x'] > 330, r; assert r['fusen']['wet'] == 0 and r['fusen']['x'] > 500, r; assert r['hanabi']['top'] < -130, r
    assert r['shashin']['bun'] > 200 and r['shashin']['l'] > 10, r; assert r['suberi']['gr'] and r['eki']['tr'], r
    for _ in range(2):
        await pg.evaluate("document.querySelector('#again').onclick();__bk.stop()"); q = await pg.evaluate(BOT, {'pow': 1}); assert q['st'] == 'goal' and 'aqua' in q['been'] and len(set(q['been'])) == 5 and 40 < q['sec'] < 85 and q['maxs'] < 60, q
    assert not e, e; await c.close()
async def tsuzuki(b):
    # 水族館を建てると水の世界がひらく。大水そうは押すたびに上へかいて泳ぐ。町の色が全部もどると夜の町になり、光の数だけ星がふえて残る
    c, pg, e = await page(b, (390, 844), False)
    assert await at(pg, ['inu'] * 2, 500, 2) == [False, True]; assert await pg.evaluate("__bk.st().skip") == 'aqua'
    await pg.evaluate("[localStorage.setItem('ideabox.bouken.tate',JSON.stringify({b:['inu'],h:89,o:['aqua','eki']}))]"); await pg.reload(); await pg.wait_for_function('window.__bk'); await pg.click('#start'); await pg.evaluate('__bk.stop()'); r = await pg.evaluate(END, [1, 0]); assert r[0] == ['erabu', 'tatsu', 'aqua'] and r[1] == ['inu', 'aqua'], r
    await pg.evaluate("document.querySelector('#again').onclick();__bk.stop()"); assert 'aqua' in await pg.evaluate("__bk.st().opts")
    s = await pg.evaluate("()=>{const k=__bk;k.warp('aqua',60);let T;for(let i=0;i<60&&!(T=k.C.tanks[0]);i++)k.warp('aqua',60);k.pl.x=T[0]+20;k.C.hits.length=0;k.step();const a=k.st().swim;let up=[];for(let n=0;n<8;n++){k.K.j=1;k.step();k.K.j=0;for(let i=0;i<12;i++)k.step();up.push(k.pl.y)}const top=k.pl.y;for(let i=0;i<200;i++)k.step();const fl=k.pl.y;k.pl.x=T[1]-4;k.pl.vx=3;k.K.r=1;for(let i=0;i<6;i++)k.step();k.K.r=0;return [a,up,top,fl,k.st().swim,k.pl.vy]}")
    assert s[0] and s[1][0] > s[1][2] > s[1][4] and -150 < s[2] < -70 and s[3] == 0 and not s[4] and s[5] < -3, s
    assert await pg.evaluate("()=>{const k=__bk;k.warp('conv',60);k.pow('aqua');const o=[];for(let n=0;n<5;n++){k.K.j=1;k.step();k.step();k.K.j=0;for(let i=0;i<5;i++)k.step();o.push(k.st().pu)}return o}") == [0, 0, 0, 1, 1]
    r = await (at(pg, ALL + ['inu', 'inu', 'eki'], 390, 11)); r = await pg.evaluate(END, [30, 0]); assert r[0] == ['erabu', 'tatsu', 'sora'] and r[3:] == [12, 30], r
    assert await at(pg, ALL, 0, 12, 200) == [True, False]; r = await pg.evaluate(END, [90, 0]); assert r[0] == ['sora'] and r[4] == 290, r; assert await pg.evaluate("localStorage.getItem('ideabox.bouken.hoshi')") == '290'
    await pg.reload(); await pg.wait_for_function('window.__bk'); await pg.click('#yoru'); assert not await pg.evaluate('__bk.st().night'); assert await pg.evaluate(OVER) == []; assert not e, e; await c.close()
async def kyou(b):
    # 毎日の道：日付だけで決まる、全員おなじ1本。いちばん速い今日の自分が光で走り、町に花がふえる
    async def go(tt, d, day):
        c, pg, e = await page(b, (390, 844), False); await pg.evaluate(PUT, [{'b': tt, 'h': 0, 'o': []}, d, 0]); await pg.reload(); await pg.wait_for_function('window.__bk')
        await pg.evaluate("d=>{__bk.stop();Date.now=()=>Date.parse(d+'T03:00:00Z')}", day); await pg.evaluate("document.querySelector('#kyou').onclick();__bk.stop()"); return c, pg, e
    A, B, D = await asyncio.gather(go(['inu'], 1, '2027-01-10'), go(ALL * 3, 12, '2027-01-10'), go(['inu'], 1, '2027-01-11'))
    r = [await x[1].evaluate(BOT, {'pow': 0}) for x in (A, B, D)]; assert r[0]['been'] == r[1]['been'] and r[0]['sec'] == r[1]['sec'] and r[0]['x'] == r[1]['x'], r; assert (r[2]['been'], r[2]['x']) != (r[0]['been'], r[0]['x']); assert all(q['st'] == 'goal' and 40 < q['sec'] < 85 for q in r), r
    pg = A[1]; k = await pg.evaluate("__bk.st().ky"); assert k['n'] == 1 and k['d'] == '2027-01-10' and k['g'].count('|') == 6 and abs(len(k['g']) - k['t'] / 2) < 20, k; assert await pg.evaluate("__bk.st().tt.h") == 60
    # 同じ動きをすれば、光はぴったり重なる。同じ日に何回走っても花は1つ
    await pg.evaluate("document.querySelector('#again').onclick();__bk.stop()")
    q = await pg.evaluate("B=>{const f=eval('('+B+')'),o=[];for(let i=0;i<120;i++){f({pow:0,max:30,keep:1});const s=__bk.st();if(s.st!=='play')break;if(s.gh)o.push(Math.abs(s.gh[0]-s.x))}__bs.h=__bs.was=0;return o}", BOT); assert len(q) > 100 and max(q) < 30, q
    await pg.evaluate("document.querySelector('#again').onclick();__bk.stop()"); w = await pg.evaluate("B=>{const f=eval('('+B+')');for(let i=0;i<40&&__bk.st().stage<1;i++)f({pow:0,max:30,keep:1});f({pow:0,max:60,keep:1});for(let i=0;i<24;i++){__bk.K.r=__bk.K.j=0;__bk.step()}const k=__bk,g=k.st().gh,c=document.querySelector('#cv').getContext('2d');k.render();const X=Math.round(g[0]-k.cam()),Y=Math.round(k.G()+g[1])-14,d=c.getImageData(X-6,Y-6,12,12).data;let n=0;for(let i=0;i<d.length;i+=4)if(d[i+2]>120)n++;return [n,X,k.st().VW,k.st().w]}", BOT); assert w[0] > 70, w
    assert await pg.evaluate("[__bk.st().ky.n,__bk.st().ky.t]") == [1, k['t']]
    # 次の日は新しい道になり、花が1つふえる。町へもどるとホーム
    await pg.evaluate("Date.now=()=>Date.parse('2027-01-11T03:00:00Z');document.querySelector('#again').onclick();__bk.stop()"); assert await pg.evaluate("__bk.st().gh") is None; await pg.evaluate(BOT, {'pow': 0}); assert await pg.evaluate("__bk.st().ky.n") == 2
    await pg.evaluate("document.querySelector('#home').onclick()"); assert await pg.evaluate("[__bk.st().st,__bk.st().day,document.body.classList.contains('home'),__bk.MACHI.day]") == ['menu', None, True, None]; assert '秒' in await pg.inner_text('#kyou')
    # ホーム：指で動かすと町を見て回れる。2か月分のテーマは、続けて同じにならず、どれも出る
    v = await pg.evaluate("__bk.cam()"); await pg.mouse.move(340, 200); await pg.mouse.down(); await pg.mouse.move(80, 200, steps=5); await pg.evaluate('for(let i=0;i<9;i++)__bk.step()'); await pg.mouse.up(); assert await pg.evaluate("__bk.cam()") > v + 60
    for x, n in ((B, 8), (A, 1)): assert await x[1].evaluate("()=>{__bk.stop();__bk.town();const k=__bk;document.querySelector('#home').onclick();const L=k.C.land[k.C.land.length-1];return L[1]-Math.max(...k.C.deco.map(o=>o.x))}") > 600        # 町のはしまで道がある
    t = await pg.evaluate("[...Array(60)].map((_,i)=>__bk.michi(new Date(Date.UTC(2027,0,1+i)).toISOString().slice(0,10)).k)"); assert all(x != y for x, y in zip(t, t[1:])) and len(set(t)) == 6, t
    for bad in ('{', 'null', '7', '{"d":"2027-01-11","t":9,"g":"||~~","w":"x","n":-4}', '{"d":5,"g":[1]}'):
        await pg.evaluate("v=>localStorage.setItem('ideabox.bouken.kyou',v)", bad); await pg.reload(); await pg.wait_for_function('window.__bk'); await pg.evaluate("__bk.stop();Date.now=()=>Date.parse('2027-01-11T03:00:00Z');document.querySelector('#kyou').onclick();__bk.stop();for(let i=0;i<40;i++)__bk.step();__bk.render()")
    for x in (A, B, D): assert not x[2], x[2]; await x[0].close()
# 当たり判定：絵が1ドットも重なっていないのに当たる所が無いこと、深く重なったら必ず当たること。ぶら下がり・高いジャンプで部員や画面が飛ばないこと
PX = """()=>{const k=__bk,I=k.I,mask=(im,sx,w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');x.drawImage(im,sx,0,w,h,0,0,w,h);const d=x.getImageData(0,0,w,h).data;return (a,b)=>a>=0&&b>=0&&a<w&&b<h&&d[(b*w+a)*4+3]>60};const out=[];
for(const ch of['gear','memo','radio']){const P=mask(I['c_'+ch],0,40,40);for(const n in HIT){const w=n==='kurage'?26:I[n].width,h=I[n].height,O=mask(I[n],0,w,h),o={n,x:100,w,h,y:0};let ghost=0,miss=0,gn=0,mn=0;const oy=n==='kurage'?-32:-h;k.pl.swim=n==='kurage'?1:0;
for(let px=60;px<100+w+40;px++)for(let py=-h-6;py<=0;py+=2){k.pl.x=px;k.pl.y=py;let v=0;for(let a=0;a<40;a++)for(let b=0;b<40;b++)if(P(a,b)&&O(px-20+a-100,py-38+b-oy))v++;const hit=k.bump(o);if(hit&&!v){gn++}if(!hit&&v>miss)miss=v;if(!hit&&v)mn++}
out.push([ch,n,'絵が離れているのに当たり',gn,'重なっているのに当たらない最大ドット',miss])}}k.pl.swim=0;return out}"""
SWG = """()=>{const k=__bk,o={d:0,top:999,n:0};for(let g=0;g<40&&o.n<6;g++){k.warp('fest',60);const a=k.C.swings[0];if(!a)continue;k.C.hits.length=0;k.step();k.pl.x=a.X-14;k.pl.y=a.Y+58;k.pl.vy=-3;k.pl.vx=2;k.pl.on=false;let x=k.pl.x,y=k.pl.y;for(let i=0;i<30;i++){k.step();o.d=Math.max(o.d,Math.abs(k.pl.x-x));x=k.pl.x}if(k.pl.y<-30)o.n++}
k.warp('rain',60);k.pl.y=-200;k.pl.vy=-9;k.pl.on=false;for(let i=0;i<60;i++){k.step();o.top=Math.min(o.top,k.G()+k.pl.y)}return o}"""
async def atari(b):
    c, pg, e = await page(b, (1366, 768)); r = await pg.evaluate(PX); assert len(r) == 18 and all(q[3] == 0 and q[5] < 240 for q in r), r
    r = await pg.evaluate(SWG); assert r['n'] and r['d'] < 13 and r['top'] >= 40, r; assert not e, e; await c.close()
async def flow(b, vp):
    c, pg, e = await page(b, vp, False); assert await pg.evaluate(OVER) == [], (vp, 'はじめ')
    await pg.click('#who button[data-k=radio]'); await pg.click('#start')
    if vp[0] < 800:                                            # 本物のボタンで右へ走る
        q = await pg.locator('#br').bounding_box(); await pg.mouse.move(q['x'] + 20, q['y'] + 20); await pg.mouse.down(); await pg.wait_for_function('__bk.st().x>110', timeout=15000); await pg.mouse.up(); assert await pg.evaluate('__bk.K.r') == 0
    o = await pg.evaluate(OVER); assert o == [], (vp, '走る', o); await pg.evaluate('__bk.stop();for(let i=0;i<140&&__bk.st().st==="intro";i++)__bk.step()'); r = await pg.evaluate(BOT, {'pow': 1}); assert r['st'] == 'goal', r
    for _ in range(3):                                         # 選ぶ札：2枚とも画面の中で、字が切れない
        await pg.evaluate("for(let i=0;i<900&&__bk.st().st!=='card'&&__bk.st().bq!=='erabu';i++)__bk.step()")
        if await pg.evaluate("__bk.st().st") == 'card': break
        q = await pg.evaluate("[...document.querySelectorAll('#er h1,#er button,#er b,#er small,#er canvas')].map(x=>{const r=x.getBoundingClientRect();return [r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight,x.scrollWidth<=x.clientWidth+1||x.tagName!=='BUTTON']})"); assert len(q) == 9 and all(all(v) for v in q), (vp, q); await pg.locator('#er button').nth(1).click()
    await pg.wait_for_selector('#o1.on', timeout=20000); await pg.wait_for_timeout(300); assert await pg.evaluate(OVER) == [], (vp, 'おわり', await pg.evaluate(OVER)); assert await pg.locator('#post').is_disabled()
    w = await pg.inner_text('#o1 h1'); await pg.click('#mix'); w = await pg.inner_text('#o1 h1') != w and await pg.inner_text('#w0'); assert w
    await pg.fill('#ta', '本を置いていける棚'); await pg.click('#post'); assert '本を置いていける棚' in await pg.inner_text('#o2'); await pg.click('#again2')
    s = await pg.evaluate('__bk.st()'); assert s['stage'] == 0 and s['x'] < 90 and s['w'] == 'town' and s['lights'] == 0, s; assert not e, e; await c.close()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); await asyncio.gather(whole(b, 0), whole(b, 1), rules(b), music(b), machi(b), michi(b), tsuzuki(b), kyou(b), atari(b), flow(b, (390, 844)), flow(b, (320, 568)), flow(b, (1366, 768))); await b.close()
    print('ok')
asyncio.run(main())
