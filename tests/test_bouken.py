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
async def machi(b):
    # はじめは色のある町 → スタートで色がぬける。1回ごとに1つ（光が多ければ2つ）色がもどり、端末に残る。全部もどったら増えない
    c, pg, e = await page(b, (390, 844), False); L = "localStorage.getItem('ideabox.bouken.machi')"; assert await pg.evaluate("[__bk.st().done," + L + "]") == [None, None]
    await pg.click('#start'); await pg.evaluate("__bk.stop();for(let i=0;i<140;i++)__bk.step()"); assert await pg.evaluate("[__bk.st().done,__bk.st().st]") == [0, 'play']
    end = "n=>{const k=__bk;k.warp(null,60);k.lit(n);k.pl.x=k.C.end-4;k.pl.vx=2;k.K.r=1;for(let i=0;i<8;i++)k.step();k.K.r=0;const a=k.st().st;for(let i=0;i<105;i++)k.step();const s=" + L + ";for(let i=0;i<900&&k.st().st!=='card';i++){k.step();if(i%20===0)k.render()}const r=[a,s,k.st().done,k.st().st];document.querySelector('#again').onclick();k.stop();return r}"
    assert await pg.evaluate(end, 30) == ['goal', '1', 1, 'card']; assert await pg.evaluate(end, 170) == ['goal', '3', 3, 'card']
    await pg.reload(); await pg.wait_for_function('window.__bk'); assert await pg.evaluate('__bk.st().done') == 3; await pg.click('#start'); await pg.evaluate('__bk.stop()'); assert await pg.evaluate('__bk.st().st') == 'play'
    for _ in range(6): r = await pg.evaluate(end, 170)
    assert r == ['goal', '12', 12, 'card'], r; assert not e, e; await c.close()
async def tsuzuki(b):
    # 半分もどると水族館がひらき、必ず1回は通る。大水そうは押すたびに上へかいて泳ぐ。全部もどると夜の町になり、光の数だけ星がふえて残る
    c, pg, e = await page(b, (390, 844), False); put = "([d,h])=>{localStorage.setItem('ideabox.bouken.machi',d);localStorage.setItem('ideabox.bouken.hoshi',h)}"
    end = "n=>{const k=__bk,q=[];k.warp(null,60);k.lit(n);k.pl.x=k.C.end-4;k.pl.vx=2;k.K.r=1;for(let i=0;i<8;i++)k.step();k.K.r=0;for(let i=0;i<1200&&k.st().st!=='card';i++){k.step();if(i%15===0)k.render();const b=k.st().bq;if(b!==undefined&&b!==q[q.length-1])q.push(b)}const s=k.st();return [q,s.done,s.hoshi,s.hn,s.night]}"
    async def at(d, h): await pg.evaluate(put, [d, h]); await pg.reload(); await pg.wait_for_function('window.__bk'); n = await pg.evaluate('[__bk.st().night,document.querySelector("#yoru").hidden]'); await pg.click('#start'); await pg.evaluate('__bk.stop()'); return n
    assert await at(5, 0) == [False, True]; assert await pg.evaluate("__bk.st().skip") == 'aqua'; assert await pg.evaluate(end, 30) == [[5, 'next', 'aqua'], 6, 0, 0, False]
    await at(6, 0); assert 'aqua' in await pg.evaluate("__bk.st().opts"); 
    for _ in range(2):
        r = await pg.evaluate(BOT, {'pow': 1}); assert r['st'] == 'goal' and 'aqua' in r['been'] and len(set(r['been'])) == 5 and r['maxs'] < 60, r; await pg.evaluate("document.querySelector('#again').onclick();__bk.stop()")
    s = await pg.evaluate("()=>{const k=__bk;k.warp('aqua',60);let T;for(let i=0;i<60&&!(T=k.C.tanks[0]);i++)k.warp('aqua',60);k.pl.x=T[0]+20;k.C.hits.length=0;k.step();const a=k.st().swim;let up=[];for(let n=0;n<8;n++){k.K.j=1;k.step();k.K.j=0;for(let i=0;i<12;i++)k.step();up.push(k.pl.y)}const top=k.pl.y;for(let i=0;i<200;i++)k.step();const fl=k.pl.y;k.pl.x=T[1]-4;k.pl.vx=3;k.K.r=1;for(let i=0;i<6;i++)k.step();k.K.r=0;return [a,up,top,fl,k.st().swim,k.pl.vy]}")
    assert s[0] and s[1][0] > s[1][2] > s[1][4] and -150 < s[2] < -70 and s[3] == 0 and not s[4] and s[5] < -3, s
    assert await pg.evaluate("()=>{const k=__bk;k.warp('conv',60);k.pow('aqua');const o=[];for(let n=0;n<5;n++){k.K.j=1;k.step();k.step();k.K.j=0;for(let i=0;i<5;i++)k.step();o.push(k.st().pu)}return o}") == [0, 0, 0, 1, 1]
    await at(11, 0); assert await pg.evaluate(end, 30) == [[11, 'sora'], 12, 30, 30, True]
    assert await at(12, 200) == [True, False]; assert await pg.evaluate(end, 90) == [['sora'], 12, 290, 290, True]; assert await pg.evaluate("localStorage.getItem('ideabox.bouken.hoshi')") == '290'
    await pg.reload(); await pg.wait_for_function('window.__bk'); await pg.click('#yoru'); assert not await pg.evaluate('__bk.st().night'); assert await pg.evaluate(OVER) == []; assert not e, e; await c.close()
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
    await pg.evaluate("for(let i=0;i<900&&__bk.st().st!=='card';i++)__bk.step()"); await pg.wait_for_selector('#o1.on', timeout=20000); await pg.wait_for_timeout(300); assert await pg.evaluate(OVER) == [], (vp, 'おわり', await pg.evaluate(OVER)); assert await pg.locator('#post').is_disabled()
    w = await pg.inner_text('#o1 h1'); await pg.click('#mix'); w = await pg.inner_text('#o1 h1') != w and await pg.inner_text('#w0'); assert w
    await pg.fill('#ta', '本を置いていける棚'); await pg.click('#post'); assert '本を置いていける棚' in await pg.inner_text('#o2'); await pg.click('#again2')
    s = await pg.evaluate('__bk.st()'); assert s['stage'] == 0 and s['x'] < 90 and s['w'] == 'town' and s['lights'] == 0, s; assert not e, e; await c.close()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); await asyncio.gather(whole(b, 0), whole(b, 1), rules(b), music(b), machi(b), tsuzuki(b), atari(b), flow(b, (390, 844)), flow(b, (320, 568)), flow(b, (1366, 768))); await b.close()
    print('ok')
asyncio.run(main())
