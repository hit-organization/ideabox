"""町おこし大冒険：毎回ちがうコースを自動で最後まで走りぬける・5つの世界を全部通る・落ちても止まらない・力が使える・音楽が切りかわる・お金をもらって買った物を町に自由に置ける・村長の満足度がいっぱいで次の町へ行ける・最後にアイデアを箱に入れられる・はみ出さない"""
import asyncio, ibtest
from ibtest import ROOT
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
async def zenbu(b):
    # 新しいステージがまざっても、自動操作でゴールまで行ける。前の世界の力も使う
    c, pg, e = await page(b, (390, 844), False); seen = set()
    for m in range(1, 6): await at(pg, tt([], 0, m, 6)); await pg.evaluate("for(let i=0;i<140&&__bk.st().st!=='play';i++)__bk.step()"); r = await pg.evaluate(BOT, {'pow': 1}); assert r['st'] == 'goal' and 40 < r['sec'] < 85 and r['maxs'] < 60, r; seen |= set(r['been']); print(r['lights'], round(r['sec']), end=' ')
    assert {'yuki', 'sakura', 'umi', 'momiji', 'yuen'} & seen, seen; assert not e, e; await c.close()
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
     k.SIG.f=1;k.warp('fest',60);const a=k.C.swings[0];k.pl.x=a.x-4;k.pl.y=-50;k.pl.on=false;for(let i=0;i<30;i++)k.step();o.held=k.st().held;k.warp('eki',60);const T=k.C.train;k.pl.x=T.x0+60;k.pl.y=-60;k.pl.on=false;const x=T.x0;for(let i=0;i<120;i++)k.step();o.train=k.C.train.x0-x;o.tr=!!k.pl.ride;return o}""")
    assert s['wire'] and s['held'] == 0 and s['train'] > 100 and s['tr'], s
    assert not e, e; await c.close()
async def music(b):
    # さわるまで鳴らさない・走る曲は1回のあいだ変わらない・次に走ると変わる・おわりは町の曲・消せて、IDEA BOX と同じ設定に残る・効果音は録音だけ
    c, pg, e = await page(b, (390, 844), False); now = lambda *w: pg.wait_for_function("w=>JSON.stringify(MU.info().now.sort())===JSON.stringify(w.sort())", arg=list(w), timeout=20000)
    run = "MU.info().run"; assert await pg.evaluate("MU.info().state") is None and 'createOscillator' not in ''.join(open(f'{ROOT}/games/bouken/{f}.js').read() for f in ('game', 'music', 'oka', 'mati'))
    await pg.click('#start'); await pg.evaluate('__bk.stop();for(let i=0;i<140&&__bk.st().st!=="play";i++)__bk.step()'); r = await pg.evaluate(run); await now(r); await pg.wait_for_function("MU.info().se.length===10")
    go = "()=>{const k=__bk;k.pl.x=k.C.end-8;k.pl.vx=2;k.K.r=1;for(let i=0;i<12;i++)k.step();for(let i=0;i<60;i++)k.step();k.K.r=0;return k.st().been.length}"
    assert await pg.evaluate(go) == 1 and await pg.evaluate(go) == 2; await now(r)
    await pg.evaluate("MU.play('town')"); await now('town'); assert await pg.evaluate("MU.next()") != r; await pg.evaluate("MU.play('run')"); await now(await pg.evaluate(run))
    await pg.evaluate("MU.toggle()"); await now(); assert await pg.evaluate("localStorage['ideabox.bgm']+localStorage['ideabox.se']") == 'offoff'; assert not e, e; await c.close()
PUT = "([t,d,h])=>{localStorage.setItem('ideabox.bouken.tate',JSON.stringify(t));localStorage.setItem('ideabox.bouken.machi',d);localStorage.setItem('ideabox.bouken.hoshi',h)}"
# お金 n円を持って箱に入り、最後の画面まで進める
END = "n=>{const k=__bk;k.stop();k.warp(null,60);k.lit(n);k.pl.x=k.C.end-4;k.pl.vx=2;k.K.r=1;for(let i=0;i<8;i++)k.step();k.K.r=0;for(let j=0;j<2400&&k.st().st!=='card';j++){k.step();if(j%15===0)k.render()}const s=k.st();return [s.st,s.tt.h,s.hoshi]}"
HOME = "n=>{document.querySelector('#home').onclick();__bk.stop();for(let i=0;i<(n||1);i++)__bk.step();__bk.render()}"; ST = "n=>{for(let i=0;i<(n||60);i++)__bk.step();__bk.render()}"; T = "__bk.st().tt"
ALL = ['chari', 'fusen', 'hanabi', 'shashin', 'suberi', 'eki', 'inu', 'aqua']
def tt(i=(), h=0, m=0, n=1, **k): t = [{'i': [], 's': {}, 'g': 0, 'w': '', 'x': 0} for _ in range(6)]; t[m]['i'] = [list(q) for q in i]; t[m].update(k); return {'h': h, 'm': m, 'n': n, 'z': '', 'u': {}, 't': t}
def tate(ks, l=1): return [[k, j // 2 % 4, .26 if j % 2 else .74, l] for j, k in enumerate(ks)]
async def put(pg, t, d=1, st=0): await pg.evaluate(PUT, [t, d, st]); await pg.reload(); await pg.wait_for_function('window.__bk'); await pg.evaluate('__bk.stop()')
async def at(pg, *a): await put(pg, *a); await pg.click('#start'); await pg.evaluate('__bk.stop()')
async def kau(pg, k, ok=True):                                  # お店で買う（札を開いて、品物を押す）
    await pg.evaluate("document.querySelector('#mise').onclick()")
    for j in (0, 1, 2):
        await pg.evaluate("j=>document.querySelectorAll('#ten .tab button')[j].onclick()", j)
        if await pg.evaluate("k=>{const b=document.querySelector(`#tana button[data-k=${k}]`);if(b)b.click();return !!b}", k): break
    else: raise AssertionError(k + ' が無い')
async def machi(b):
    # はじめは何も無い町。走るとお金（＋ごほうび50円）→ お店で買う → 好きな所へ動かして置く。端末に残る
    c, pg, e = await page(b, (390, 844), False); assert await pg.evaluate("__bk.st().done") is None and await pg.locator('#mise').is_hidden() and await pg.locator('#kyou').is_hidden()
    await pg.click('#start'); assert await pg.evaluate(END, 200) == ['card', 250, 200]; assert await pg.inner_text('#kasegi') == '＋250万円'; await pg.evaluate(HOME); assert await pg.inner_text('#fuki') == '木がほしいのう' and await pg.inner_text('#kane b') == '250'
    await kau(pg, 'ki'); assert await pg.evaluate("document.body.classList.contains('oku')"); q = await pg.evaluate("[__bk.HM.st().Y,__bk.HM.st().dot]"); y = q[0][1] * q[1] - 14
    await pg.mouse.move(250, 500); await pg.mouse.down(); await pg.mouse.move(100, y, steps=4); await pg.mouse.up(); await pg.click('#oke'); await pg.evaluate(ST); t = await pg.evaluate(T); o = t['t'][0]['i'][0]; assert t['h'] == 220 and o[:2] == ['ki', 1] and abs(o[2] * 390 - 100) < 8 and t['t'][0]['g'] == 1 and t['t'][0]['w'] == 'inu', t
    # 置いた物は、つかんで動かせる。下へ運ぶとしまえて、お金を使わずまた出せる。建物はしまえない
    async def drag(x0, y0, x1, y1): await pg.mouse.move(x0, y0); await pg.mouse.down(); await pg.mouse.move((x0 + x1) / 2, (y0 + y1) / 2, steps=3); await pg.mouse.move(x1, y1, steps=3); await pg.mouse.up(); await pg.evaluate(ST)
    p = lambda k: pg.evaluate("k=>{const q=__bk.HM.st().pos.find(q=>q[0]===k);return [q[1],q[2]]}", k); Y = lambda r: q[0][r] * q[1] - 10
    x, y = await p('ki'); await drag(x, y, 300, Y(3)); o = (await pg.evaluate(T))['t'][0]['i'][0]; assert o[1] == 3 and abs(o[2] * 390 - 300) < 12, o
    x, y = await p('ki'); await drag(x, y, 200, 800); t = (await pg.evaluate(T))['t'][0]; assert not t['i'] and t['s'] == {'ki': 1}, t; await kau(pg, 'ki'); await pg.click('#oke'); t = await pg.evaluate(T); assert t['h'] == 220 and len(t['t'][0]['i']) == 1 and not t['t'][0]['s'], t
    # 建物は建って、2回まで大きくなる。道にも出てくる
    await pg.evaluate("document.body.classList.contains('oku')&&document.querySelector('#yame').click()"); await kau(pg, 'inu'); await pg.click('#oke'); await pg.evaluate(ST, 80); t = await pg.evaluate(T); assert t['h'] == 140 + 60 and t['t'][0]['g'] == 2 and await pg.evaluate("__bk.MACHI.lv.inu") == 1, t  # 60は村長のおこづかい
    await kau(pg, 'inu'); await pg.evaluate(ST, 80); assert await pg.evaluate("[__bk.st().tt.h,__bk.MACHI.lv.inu]") == [80, 2]; await kau(pg, 'inu'); await pg.evaluate(ST, 80); assert await pg.evaluate("[__bk.st().tt.h,__bk.MACHI.lv.inu]") == [80, 2]   # お金が足りない
    await pg.evaluate("document.querySelector('#ten .x').click()"); x, y = await p('inu'); await drag(x, y, 200, 800); assert any(o[0] == 'inu' for o in (await pg.evaluate(T))['t'][0]['i'])
    v = await pg.evaluate(T); await pg.reload(); await pg.wait_for_function('window.__bk'); w = await pg.evaluate(T); assert w['t'][0]['i'] == v['t'][0]['i'] and w['h'] == 80
    await pg.evaluate('__bk.stop()'); await pg.click('#start'); await pg.evaluate('__bk.stop()'); assert await pg.evaluate("[__bk.C.deco.some(o=>o.n==='t_inu2'),__bk.I.t_inu2&&__bk.C.deco.some(o=>o.n==='kouji')]") == [True, False]
    # こわれた記録でも動く。前の形（建てた順）の町は、そのままうつる
    for bad in ('{', '{"b":5}', 'null', '{"b":["constructor"],"h":"x","o":7}', '{"t":[{"i":[["constructor",0,0,1],["inu",9,"x",9],["ki"],5]},7,null],"n":99,"m":-3,"h":-5}'):
        await pg.evaluate("v=>localStorage.setItem('ideabox.bouken.tate',v)", bad); await pg.reload(); await pg.wait_for_function('window.__bk'); await pg.evaluate('__bk.stop()'); await pg.evaluate(ST, 5); await pg.click('#start'); assert (await pg.evaluate(END, 50))[0] == 'card', bad
    await pg.evaluate("localStorage.setItem('ideabox.bouken.tate',JSON.stringify({b:['inu','chari','inu'],h:33,o:[],p:{inu:4}}))"); await pg.reload(); await pg.wait_for_function('window.__bk'); t = await pg.evaluate(T); assert t['h'] == 33 and [[o[0], o[3]] for o in t['t'][0]['i']] == [['inu', 2], ['chari', 1]], t
    assert not e, e; await c.close()
async def jinsei(b):
    # 満足度：物が増えると上がり、しまうと下がる。いっぱいで次の町へ。行かずに残ってもいい・いつでも行き来できる。お金はどの町でも使える
    c, pg, e = await page(b, (390, 844), False); I = tate(ALL, 3) + [['hana', 3, .5, 1]]; await put(pg, tt(I[:1], 500)); a = await pg.evaluate('__bk.HM.man()'); await put(pg, tt(I, 500)); z = await pg.evaluate('__bk.HM.man()'); assert 0 < a < z == 1, (a, z)
    assert await pg.evaluate(T + '.n') == 2 and await pg.locator('#tsugi').is_visible(); await pg.click('#kane', force=True); await pg.evaluate("document.querySelector('#tsugi').click()"); await pg.evaluate(ST, 60); t = await pg.evaluate(T); assert t['m'] == 1 and t['h'] == 500 and t['t'][1]['i'] == [] and len(t['t'][0]['i']) == 9, t
    assert await pg.evaluate("__bk.MACHI.lv.inu") == 3; await kau(pg, "yuki"); await pg.click('#oke'); await pg.evaluate(ST); assert (await pg.evaluate(T))['t'][1]['i'][0][0] == 'yuki'; await pg.evaluate("document.querySelector('#yame').click();document.querySelector('#machi').click()"); await pg.evaluate(ST, 60); assert await pg.evaluate(T + '.m') == 0
    # 離れているあいだに、建物の上へお金がたまる。なぞって集める。8時間でいっぱい
    await put(pg, {**tt(tate(['inu', 'chari'], 2), 0), 'u': {}}); assert sum(await pg.evaluate('__bk.HM.st().tama')) == 0; u = tt(tate(['inu', 'chari'], 2), 0); u['u'] = {'0:inu': 1, '0:chari': 1}; await put(pg, u); assert await pg.evaluate('__bk.HM.st().tama') == [6, 6]
    P = await pg.evaluate('__bk.HM.st().pos'); await pg.mouse.move(P[0][1], P[0][2]); await pg.mouse.down(); await pg.mouse.move(P[1][1], P[1][2], steps=9); await pg.mouse.up(); await pg.evaluate(ST); assert await pg.evaluate('[__bk.st().tt.h,...__bk.HM.st().tama]') == [60, 0, 0]
    # むちゃくちゃにさわっても、物もお金も増えたり消えたりしない
    await put(pg, tt(tate(['inu', 'chari', 'eki']) + [['ki', 3, .5, 1], ['hana', 2, .4, 1]], 0)); r = await pg.evaluate("""()=>{const k=__bk,o=document.querySelector('#o0');let s=7;const R=()=>(s=(s*1103515245+12345)&0x7fffffff)/0x7fffffff,E=(t,x,y)=>o.dispatchEvent(new PointerEvent(t,{pointerId:1,clientX:x,clientY:y,bubbles:true}));for(let n=0;n<400;n++){let x=R()*390,y=R()*844;E('pointerdown',x,y);for(let i=0;i<4;i++){x+=R()*160-80;y+=R()*160-80;E('pointermove',x,y);k.step()}E(R()<.1?'pointercancel':'pointerup',x,y);k.step();if(n%20===0)k.render();const t=k.st().tt.t[0];if(t.i.length+Object.values(t.s).reduce((a,b)=>a+b,0)!==5||k.st().tt.h||!t.i.every(q=>q[1]>=0&&q[1]<4&&q[2]>0&&q[2]<1))return [n,t]}return 0}"""); assert r == 0, r
    # 横長の画面でも同じ場所のまま
    v = (await pg.evaluate(T))['t'][0]['i']; await pg.set_viewport_size({'width': 844, 'height': 390}); await pg.evaluate(ST, 3); assert (await pg.evaluate(T))['t'][0]['i'] == v; assert all(0 < q[1] < 844 and 0 < q[2] < 390 for q in await pg.evaluate('__bk.HM.st().pos')); assert not e, e; await c.close()
async def sekai(b):
    # 町をすすめると開くステージ：前の町にいるうちは出ない。着いたら、はじめの分かれ道にかならず出る
    c, pg, e = await page(b, (390, 844), False); G = "()=>{const k=__bk,s=new Set;let must=1;for(let n=0;n<40;n++){k.gate();const o=k.st().opts;o.forEach(q=>s.add(q));if(%s&&!o.includes('%s'))must=0}return [[...s].filter(q=>WORLDS[q].m).sort(),must]}"
    await at(pg, tt([], 0)); assert await pg.evaluate(G % ('0', '')) == [[], 1]
    for m, w in enumerate(('yuki', 'sakura', 'umi', 'momiji', 'yuen'), 1): await at(pg, tt([], 0, m, m + 1)); r = await pg.evaluate(G % ('1', w)); assert r[1] == 1 and w in r[0] and len(r[0]) <= m, (w, r)
    # 雪山：台をすべって谷をとびこえる。雪玉は自分でころがってくる
    r = await pg.evaluate("()=>{const k=__bk;k.SIG.f=1;k.warp('yuki',60);const w=k.C.wires.find(w=>w.sn);k.K.r=1;k.pl.x=w.x0+20;k.pl.y=k.C.wy(w,k.pl.x)-12;k.pl.vy=2;k.pl.on=false;let g=0;for(let i=0;i<200&&!(g&&k.pl.on);i++){k.step();if(k.pl.gr)g=1}const h=k.C.hits.find(h=>h.rv);h.x=k.pl.x+150;h.y=0;const a=h.x;for(let i=0;i<10;i++){k.pl.x=a-150;k.pl.on=true;k.step()}return [g,k.pl.x>w.x1+60,a-h.x>8]}"); assert r == [1, True, True], r
    # 桜の川：舟は乗ると進む ／ 紅葉の谷：板はふむと落ちる ／ 南の海：イルカでとぶ ／ 遊園地：線路は6本つづけて乗れる
    r = await pg.evaluate("()=>{const k=__bk;k.warp('sakura',60);const p=k.C.plats.find(p=>p.su),a=p.x;k.K.r=0;k.pl.x=a;k.pl.y=p.y;k.pl.vy=1;k.pl.on=false;for(let i=0;i<50;i++)k.step();return [p.x-a>50,Math.abs(k.pl.x-p.x)<20,k.pl.on]}"); assert r == [True, True, True], r
    r = await pg.evaluate("()=>{const k=__bk;k.warp('momiji',60);const p=k.C.plats.find(p=>p.fal);k.pl.x=p.x;k.pl.y=p.y-2;k.pl.vy=1;k.pl.on=false;k.step();k.step();const a=k.pl.on,y=p.y;for(let i=0;i<40;i++)k.step();return [a,p.y-y>20]}"); assert r == [True, True], r
    r = await pg.evaluate("()=>{const k=__bk;k.warp('umi',60);const s=k.C.springs.find(s=>s.k);k.pl.x=s.x;k.pl.y=-30;k.pl.vy=2;k.pl.on=false;let y=0;for(let i=0;i<50;i++){k.step();y=Math.min(y,k.pl.y)}return y<-60}"); assert r
    r = await pg.evaluate("()=>{const k=__bk;k.warp('yuen',60);const l=k.C.wires.filter(w=>w.co),w=l[0],s=new Set;k.K.r=1;k.pl.x=w.x0+10;k.pl.y=k.C.wy(w,k.pl.x)-8;k.pl.vy=2;k.pl.on=false;for(let i=0;i<260;i++){k.step();if(k.pl.gr)s.add(k.pl.gr)}return [l.length%6,s.size]}"); assert r == [0, 6], r
    # 見せ場は世界ごとに2つ。前とちがうほうが出る。速い舟と波は、とびこえても下にすべりこみ、とんでも離れず、岸まで運ぶ
    r = await pg.evaluate("()=>{const k=__bk;k.SIG.f=0;return Object.keys(WORLDS).filter(w=>WORLDS[w].sig2).map(w=>{const W=WORLDS[w],a=W.sig,b=W.sig2;let s='';W.sig=B=>{s+=1;a(B)};W.sig2=B=>{s+=2;b(B)};for(let i=0;i<4;i++)k.warp(w,60);W.sig=a;W.sig2=b;return s}).filter(s=>s!=='1212'&&s!=='2121')}"); assert r == [], r
    r = await pg.evaluate("()=>['sakura','umi'].map(w=>{const k=__bk;k.SIG.f=2;k.warp(w,60);const p=k.C.plats.find(p=>p.fast),e=k.C.gaps.find(g=>g[0]<p.x&&g[1]>p.x);k.K.r=1;k.K.j=0;k.pl.x=p.x+60;k.pl.y=-50;k.pl.vy=0;k.pl.on=false;let w0=0,ok=0;for(let i=0;i<400&&k.pl.x<e[1]+10;i++){k.K.j=i%60<20?1:0;k.step();if(k.pl.y===12)w0++;if(k.pl.fb)ok++}k.K.j=0;k.SIG.f=0;return [w0,ok>100,k.pl.x>e[1]]})"); assert r == [[0, True, True]] * 2, r
    # 満足度が半分をこえると、つぎの町のステージが先に開く（はじめの町から世界がふえていく）
    await put(pg, tt(tate(ALL, 1), 0)); assert .5 <= await pg.evaluate('__bk.HM.man()') < 1 and await pg.evaluate("[__bk.st().tt.t[0].y,__bk.st().tt.n]") == [1, 1]; await pg.reload(); await pg.wait_for_function('window.__bk'); await pg.click('#start'); await pg.evaluate('__bk.stop()'); r = await pg.evaluate(G % ('1', 'yuki')); assert r == [['yuki'], 1], r
    # お店は3つの札。動く物はコマに分かれている。背の高い物は、上のボタンにかくれない段まで下がる
    await put(pg, tt([], 5000, 5, 6)); n = await pg.evaluate("()=>{document.querySelector('#mise').onclick();return [0,1,2].map(j=>{document.querySelectorAll('#ten .tab button')[j].onclick();const b=[...document.querySelectorAll('#tana button')];return b.every(x=>x.innerText.includes('万円')&&x.querySelector('canvas').width>5)?b.length:-1})}"); assert n[0] == 8 and sum(n) == 8 + await pg.evaluate('Object.keys(MONO).filter(k=>!MONO[k].kin).length') and min(n) > 0, n
    assert await pg.evaluate("Object.keys(MONO).filter(k=>!__bk.I[MONO[k].i||'m_'+k]||MONO[k].f>1&&!__bk.I['m_'+k+'_'+(MONO[k].f-1)])") == []
    await kau(pg, 'denpa'); await pg.mouse.move(200, 500); await pg.mouse.down(); await pg.mouse.move(200, 150, steps=4); await pg.mouse.up(); await pg.click('#oke'); await pg.evaluate(ST); q = await pg.evaluate("[__bk.HM.st().pos[0][2],__bk.HM.st().dot,__bk.I.m_denpa.height]"); assert q[0] / q[1] - q[2] + 14 > 40, q
    assert not e, e; await c.close()
async def ryou(b):
    """4つの町の景色で走れる・置いた物が道に並ぶ・箱の前に住人・アイデア料は1日1回だけ"""
    for m in range(4):
        c, pg, e = await page(b, (390, 844), False)
        await pg.evaluate("s=>localStorage.setItem('ideabox.bouken.tate',JSON.stringify(s))", {'h': 0, 'm': m, 'n': 4, 'z': '', 'u': {}, 't': [{'i': [['inu', 2, .3, 1], ['ie1', 2, .7, 1], ['bench', 3, .5, 1]], 's': {}, 'g': 0, 'w': '', 'x': 0} for _ in range(6)]})
        await pg.reload(); await pg.wait_for_function('window.__bk'); await pg.evaluate("document.querySelector('#start').click();__bk.stop()")
        for w in ('town', 'asa'):
            if w == 'asa': await pg.evaluate("__bk.warp(null,60)")
            assert await pg.evaluate("['t_inu1','m_ie1','m_bench'].every(n=>__bk.C.deco.some(o=>o.n===n))"), (m, w)
        assert await pg.evaluate("__bk.MACHI.jin") > 0
        await pg.evaluate("()=>{const k=__bk;for(let i=0;i<20;i++)k.step();k.render()}")
        if m == 0:
            for want in (100, 0):
                h = await pg.evaluate("()=>{const k=__bk;k.stop();k.K.r=1;k.warp(null,60);k.pl.x=k.C.goal-150;for(let i=0;i<900&&k.st().st!=='card';i++)k.step();return JSON.parse(localStorage.getItem('ideabox.bouken.tate')).h}")
                await pg.fill('#ta', 'あ'); assert await pg.evaluate("document.querySelector('#post small').hidden") == (want == 0)
                await pg.evaluate("document.querySelector('#post').click()")
                assert await pg.evaluate("JSON.parse(localStorage.getItem('ideabox.bouken.tate')).h") - h == want, want
                assert await pg.evaluate("document.querySelector('#ryou').hidden") == (want == 0)
                await pg.evaluate("document.querySelector('#again2').click()")
        assert not e, e; await c.close()
    print('町の景色・アイデア料 ok')

async def michi(b):
    # 建てた物が走る道に出て、ちゃんと働く。全部建てても、最後まで約1分で走りぬける
    c, pg, e = await page(b, (390, 844), False); await at(pg, tt(tate(ALL, 2)))
    go = """([k,n])=>{const g=__bk,C=()=>g.C;for(let i=0;i<400;i++){g.MACHI.bag=[k];g.warp('rain',60);if(C().kinds.includes('+'+k))break}const c=C(),x=k==='chari'||k==='shashin'?c.rides[0].x:k==='fusen'?c.fus[0].x-50:k==='hanabi'?c.springs.find(q=>q.n).x:k==='suberi'?c.wires.find(w=>w.sl).x0-60:c.gaps.find(q=>q[2]==='track')[0]-30;
      g.pl.x=x-50;g.pl.y=0;g.pl.on=true;g.K.r=1;const o={top:0,bike:0,bun:0,gr:0,tr:0,wet:0,hit:0,l:g.st().lights,x:g.pl.x};for(let i=0;i<n;i++){g.K.j=k==='fusen'&&g.pl.x>x-6&&g.pl.x<x+30?1:0;g.step();o.top=Math.min(o.top,g.pl.y);o.bike=Math.max(o.bike,g.pl.bike||0);o.bun=Math.max(o.bun,g.pl.bun||0);if(g.pl.gr)o.gr=1;if(g.pl.ride&&g.pl.ride.tr)o.tr=1;if(g.pl.vy===-6.6)o.wet++;if(g.pl.inv===54)o.hit++}g.K.r=g.K.j=0;o.l=g.st().lights-o.l;o.x=g.pl.x-o.x;return o}"""
    r = {k: await pg.evaluate(go, [k, n]) for k, n in (('chari', 90), ('fusen', 200), ('hanabi', 50), ('shashin', 90), ('suberi', 90), ('eki', 90))}
    assert r['chari']['bike'] > 200 and r['chari']['hit'] == 0 and r['chari']['x'] > 330, r; assert r['fusen']['wet'] == 0 and r['fusen']['x'] > 500, r; assert r['hanabi']['top'] < -130, r
    assert r['shashin']['bun'] > 200 and r['shashin']['l'] > 10, r; assert r['suberi']['gr'] and r['eki']['tr'], r
    for _ in range(2):
        await pg.evaluate("document.querySelector('#again').onclick();__bk.stop()"); q = await pg.evaluate(BOT, {'pow': 1}); assert q['st'] == 'goal' and set(q['been']) & {'aqua', 'yuki'} and len(set(q['been'])) == 5 and 40 < q['sec'] < 85 and q['maxs'] < 60, q
    assert not e, e; await c.close()
async def kin(b):
    # 金の物：今日の道を5日走るごとに1つ。前の日までの記録は消えない。お店で「持っている」から置く
    c, pg, e = await page(b, (390, 844), False); s = tt([['ki', 1, .5, 1]], 150); await put(pg, s)
    await pg.evaluate("()=>{const d=new Date(Date.now()+324e5-864e5).toISOString().slice(0,10);localStorage.setItem('ideabox.bouken.kyou',JSON.stringify({d,t:3000,w:'gear',g:'',n:4}))}"); await pg.reload(); await pg.wait_for_function('window.__bk')
    await pg.evaluate("document.querySelector('#kyou').onclick();__bk.stop()"); await pg.evaluate(BOT, {'pow': 0}); await pg.evaluate("for(let i=0;i<900&&__bk.st().st!=='card';i++)__bk.step()")
    t = await pg.evaluate(T); assert t['k'] == 1 and t['t'][0]['s'] == {'kin_neko': 1} and await pg.evaluate("__bk.st().ky.n") == 5, t; assert '金のねこ' in await pg.inner_text('#res')
    h = t['h']; await pg.evaluate(HOME); await kau(pg, 'kin_neko'); await pg.click('#oke'); t = await pg.evaluate(T); assert t['h'] == h and t['t'][0]['i'][-1][0] == 'kin_neko' and not t['t'][0]['s'], t
    # MAXのあと（次の町を始めている）：お願い4つでお祭り。金の物がもらえる。読みなおしても残る
    s = tt(tate(ALL, 3) + [['hana', 3, .5, 1]], 9000, 0, 2); s['t'][0].update(x=1, y=1, w='ki', q=3); s['t'][1]['i'] = [['ki', 1, .5, 1]]; await put(pg, s)
    for n in range(4):
        w = (await pg.evaluate(T))['t'][0]['w']; await kau(pg, w); await pg.evaluate("document.body.classList.contains('oku')&&document.querySelector('#oke').click()"); await pg.evaluate(ST, 80)
        await pg.evaluate("document.body.classList.contains('oku')&&document.querySelector('#yame').click()")
    t = await pg.evaluate(T); assert t['f'] == 0 and t['k'] == 1 and t['t'][0]['s'].get('kin_neko') == 1, t
    await pg.reload(); await pg.wait_for_function('window.__bk'); assert (await pg.evaluate('__bk.st().tt.k')) == 1
    # 村長のおこづかいは、4分の1で1回だけ。前からの町には、さかのぼって出さない
    s = tt([['ki', 1, .5, 1], ['ie1', 2, .5, 1]], 1000); s['t'][0].update(w='hanabi', q=0, g=4); await put(pg, s); await kau(pg, 'hanabi'); await pg.click('#oke'); await pg.evaluate(ST, 60); t = await pg.evaluate(T); assert t['h'] == 1000 - 120 + 60 and t['t'][0]['q'] == 2, t
    await pg.reload(); await pg.wait_for_function('window.__bk'); await pg.evaluate(ST, 60); assert (await pg.evaluate(T))['h'] == 940
    s = tt(tate(['inu', 'chari', 'fusen', 'hanabi'], 1), 1000); s['t'][0].pop('q', None); await put(pg, s); await pg.evaluate(ST, 60); assert (await pg.evaluate(T))['h'] == 1000
    assert not e, e; await c.close()
async def tsuzuki(b):
    # 水族館を建てると水の世界がひらく。大水そうは押すたびに上へかいて泳ぐ。集めたお金の数だけ、空の星がふえて残る
    c, pg, e = await page(b, (390, 844), False); await at(pg, tt(tate(['inu']))); assert await pg.evaluate("__bk.st().skip") == 'aqua'
    await at(pg, {**tt(tate(['inu', 'aqua'])), 'z': 'aqua'}); assert 'aqua' in await pg.evaluate("__bk.st().opts")
    s = await pg.evaluate("()=>{const k=__bk;k.warp('aqua',60);let T;for(let i=0;i<60&&!(T=k.C.tanks[0]);i++)k.warp('aqua',60);k.pl.x=T[0]+20;k.C.hits.length=0;k.step();const a=k.st().swim;let up=[];for(let n=0;n<8;n++){k.K.j=1;k.step();k.K.j=0;for(let i=0;i<12;i++)k.step();up.push(k.pl.y)}const top=k.pl.y;for(let i=0;i<200;i++)k.step();const fl=k.pl.y;k.pl.x=T[1]-4;k.pl.vx=3;k.K.r=1;for(let i=0;i<6;i++)k.step();k.K.r=0;return [a,up,top,fl,k.st().swim,k.pl.vy]}")
    assert s[0] and s[1][0] > s[1][2] > s[1][4] and -150 < s[2] < -70 and s[3] == 0 and not s[4] and s[5] < -3, s
    assert await pg.evaluate("()=>{const k=__bk;k.warp('conv',60);k.pow('aqua');const o=[];for(let n=0;n<5;n++){k.K.j=1;k.step();k.step();k.K.j=0;for(let i=0;i<5;i++)k.step();o.push(k.st().pu)}return o}") == [0, 0, 0, 1, 1]
    await at(pg, tt(), 1, 200); assert await pg.evaluate(END, 90) == ['card', 140, 290]; assert await pg.evaluate("localStorage.getItem('ideabox.bouken.hoshi')") == '290'; assert not e, e; await c.close()
async def kyou(b):
    # 毎日の道：日付だけで決まる、全員おなじ1本。いちばん速い今日の自分が光で走り、町に花がふえる
    async def go(ks, l, day):
        c, pg, e = await page(b, (390, 844), False); await put(pg, tt(tate(ks, l)))
        await pg.evaluate("d=>{__bk.stop();Date.now=()=>Date.parse(d+'T03:00:00Z')}", day); await pg.evaluate("document.querySelector('#kyou').onclick();__bk.stop()"); return c, pg, e
    A, B, D = await asyncio.gather(go(['inu'], 1, '2027-01-10'), go(ALL, 3, '2027-01-10'), go(['inu'], 1, '2027-01-11'))
    r = [await x[1].evaluate(BOT, {'pow': 0}) for x in (A, B, D)]; assert r[0]['been'] == r[1]['been'] and r[0]['sec'] == r[1]['sec'] and r[0]['x'] == r[1]['x'], r; assert (r[2]['been'], r[2]['x']) != (r[0]['been'], r[0]['x']); assert all(q['st'] == 'goal' and 40 < q['sec'] < 85 for q in r), r
    pg = A[1]; k = await pg.evaluate("__bk.st().ky"); assert k['n'] == 1 and k['d'] == '2027-01-10' and k['g'].count('|') == 6 and abs(len(k['g']) - k['t'] / 2) < 20, k; await pg.evaluate("for(let i=0;i<900&&__bk.st().st!=='card';i++)__bk.step()"); g = await pg.evaluate("[__bk.st().tt.h,__bk.st().lights,document.querySelector('#kasegi').textContent]"); assert g[0] == g[1] + 110 and g[2] == f'＋{g[0]}万円', g
    # 同じ動きをすれば、光はぴったり重なる。同じ日に何回走っても花は1つ
    await pg.evaluate("document.querySelector('#again').onclick();__bk.stop()")
    q = await pg.evaluate("B=>{const f=eval('('+B+')'),o=[];for(let i=0;i<120;i++){f({pow:0,max:30,keep:1});const s=__bk.st();if(s.st!=='play')break;if(s.gh)o.push(Math.abs(s.gh[0]-s.x))}__bs.h=__bs.was=0;return o}", BOT); assert len(q) > 100 and max(q) < 30, q
    await pg.evaluate("document.querySelector('#again').onclick();__bk.stop()"); w = await pg.evaluate("B=>{const f=eval('('+B+')');for(let i=0;i<40&&__bk.st().stage<1;i++)f({pow:0,max:30,keep:1});f({pow:0,max:60,keep:1});for(let i=0;i<24;i++){__bk.K.r=__bk.K.j=0;__bk.step()}const k=__bk,g=k.st().gh,c=document.querySelector('#cv').getContext('2d');k.render();const X=Math.round(g[0]-k.cam()),Y=Math.round(k.G()+g[1])-14,d=c.getImageData(X-6,Y-6,12,12).data;let n=0;for(let i=0;i<d.length;i+=4)if(d[i+2]>120)n++;return [n,X,k.st().VW,k.st().w]}", BOT); assert w[0] > 70, w
    assert await pg.evaluate("[__bk.st().ky.n,__bk.st().ky.t]") == [1, k['t']]
    # 次の日は新しい道になり、花が1つふえる。町へもどるとホーム
    await pg.evaluate("Date.now=()=>Date.parse('2027-01-11T03:00:00Z');document.querySelector('#again').onclick();__bk.stop()"); assert await pg.evaluate("__bk.st().gh") is None; await pg.evaluate(BOT, {'pow': 0}); assert await pg.evaluate("__bk.st().ky.n") == 2
    await pg.evaluate("document.querySelector('#home').onclick()"); assert await pg.evaluate("[__bk.st().st,__bk.st().day,document.querySelector('#o0').classList.contains('on'),__bk.MACHI.day]") == ['menu', None, True, None]; assert '金まで' in await pg.inner_text('#kyou')
    # 2か月分のテーマは、続けて同じにならず、どれも出る
    t = await pg.evaluate("[...Array(60)].map((_,i)=>__bk.michi(new Date(Date.UTC(2027,0,1+i)).toISOString().slice(0,10)).k)"); assert all(x != y for x, y in zip(t, t[1:])) and len(set(t)) == 6, t
    for bad in ('{', 'null', '7', '{"d":"2027-01-11","t":9,"g":"||~~","w":"x","n":-4}', '{"d":5,"g":[1]}'):
        await pg.evaluate("v=>localStorage.setItem('ideabox.bouken.kyou',v)", bad); await pg.reload(); await pg.wait_for_function('window.__bk'); await pg.evaluate("__bk.stop();Date.now=()=>Date.parse('2027-01-11T03:00:00Z');document.querySelector('#kyou').onclick();__bk.stop();for(let i=0;i<40;i++)__bk.step();__bk.render()")
    for x in (A, B, D): assert not x[2], x[2]; await x[0].close()
# 当たり判定：絵が1ドットも重なっていないのに当たる所が無いこと、深く重なったら必ず当たること。ぶら下がり・高いジャンプで部員や画面が飛ばないこと
PX = """()=>{const k=__bk,I=k.I,mask=(im,sx,w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');x.drawImage(im,sx,0,w,h,0,0,w,h);const d=x.getImageData(0,0,w,h).data;return (a,b)=>a>=0&&b>=0&&a<w&&b<h&&d[(b*w+a)*4+3]>60};const out=[];
for(const ch of['gear','memo','radio']){const P=mask(I['c_'+ch],0,40,40);for(const n in HIT){const w=n==='kurage'?26:I[n].width,h=I[n].height,O=mask(I[n],0,w,h),o={n,x:100,w,h,y:0};let ghost=0,miss=0,gn=0,mn=0;const oy=n==='kurage'?-32:-h;k.pl.swim=n==='kurage'?1:0;
for(let px=60;px<100+w+40;px++)for(let py=-h-6;py<=0;py+=2){k.pl.x=px;k.pl.y=py;let v=0;for(let a=0;a<40;a++)for(let b=0;b<40;b++)if(P(a,b)&&O(px-20+a-100,py-38+b-oy))v++;const hit=k.bump(o);if(hit&&!v){gn++}if(!hit&&v>miss)miss=v;if(!hit&&v)mn++}
out.push([ch,n,'絵が離れているのに当たり',gn,'重なっているのに当たらない最大ドット',miss])}}k.pl.swim=0;return out}"""
SWG = """()=>{const k=__bk,o={d:0,top:999,n:0};for(let g=0;g<40&&o.n<6;g++){k.SIG.f=1;k.warp('fest',60);const a=k.C.swings[0];if(!a)continue;k.C.hits.length=0;k.step();k.pl.x=a.X-14;k.pl.y=a.Y+58;k.pl.vy=-3;k.pl.vx=2;k.pl.on=false;let x=k.pl.x,y=k.pl.y;for(let i=0;i<30;i++){k.step();o.d=Math.max(o.d,Math.abs(k.pl.x-x));x=k.pl.x}if(k.pl.y<-30)o.n++}
k.warp('rain',60);k.pl.y=-200;k.pl.vy=-9;k.pl.on=false;for(let i=0;i<60;i++){k.step();o.top=Math.min(o.top,k.G()+k.pl.y)}return o}"""
async def atari(b):
    c, pg, e = await page(b, (1366, 768)); r = await pg.evaluate(PX); assert len(r) == 33 and all(q[3] == 0 and q[5] < 240 for q in r), r
    r = await pg.evaluate(SWG); assert r['n'] and r['d'] < 13 and r['top'] >= 40, r; assert not e, e; await c.close()
async def flow(b, vp):
    c, pg, e = await page(b, vp, False); assert await pg.evaluate(OVER) == [], (vp, 'はじめ')
    await pg.click('#who button[data-k=radio]'); await pg.click('#start')
    if vp[0] < 800:                                            # 本物のボタンで右へ走る
        q = await pg.locator('#br').bounding_box(); await pg.mouse.move(q['x'] + 20, q['y'] + 20); await pg.mouse.down(); await pg.wait_for_function('__bk.st().x>110', timeout=15000); await pg.mouse.up(); assert await pg.evaluate('__bk.K.r') == 0
        assert await pg.evaluate("__bk.G()*document.querySelector('#cv').clientHeight/document.querySelector('#cv').height<=document.querySelector('#bj').getBoundingClientRect().top"), (vp, '地面がボタンにかくれる')
        if vp[1] > vp[0]: y = await pg.evaluate("()=>{const k=__bk;k.stop();const p=k.pl,x=p.x;let m=1;for(let i=0;i<40;i++){p.y=-260;p.vy=0;p.x=x;k.step();m=Math.min(m,(k.G()+p.y)/document.querySelector('#cv').height)}return m}"); assert y > .27, (vp, '字の場所まで飛ぶ', y)
    o = await pg.evaluate(OVER); assert o == [], (vp, '走る', o); await pg.evaluate('__bk.stop();for(let i=0;i<140&&__bk.st().st==="intro";i++)__bk.step()'); r = await pg.evaluate(BOT, {'pow': 1}); assert r['st'] == 'goal', r
    await pg.evaluate("for(let i=0;i<900&&__bk.st().st!=='card';i++)__bk.step()")
    await pg.wait_for_selector('#o1.on', timeout=20000); await pg.wait_for_timeout(300); assert await pg.evaluate(OVER) == [], (vp, 'おわり', await pg.evaluate(OVER)); assert await pg.locator('#post').is_disabled()
    w = await pg.inner_text('#o1 h1'); await pg.click('#mix'); w = await pg.inner_text('#o1 h1') != w and await pg.inner_text('#w0'); assert w
    await pg.fill('#ta', '本を置いていける棚'); await pg.wait_for_timeout(300); assert vp[0] > vp[1] or await pg.evaluate("document.querySelector('#ta').getBoundingClientRect().top+4>__bk.michiY()"), (vp, '書く所が箱にかぶる'); await pg.click('#post'); await pg.wait_for_selector('#o2.on'); assert '本を置いていける棚' in await pg.inner_text('#o2'); await pg.click('#home2'); await pg.evaluate(ST, 40); assert await pg.evaluate(OVER) == [], (vp, 'ホーム', await pg.evaluate(OVER))
    q = "[...document.querySelectorAll('#ten.on .atama *,#logo,#kane,#fuki,#man,#o0 .btn')].filter(x=>{const r=x.getBoundingClientRect();return r.width&&(r.left<0||r.right>innerWidth||r.top<0||r.bottom>innerHeight||x.scrollWidth>x.clientWidth+2&&x.tagName!=='CANVAS'&&x.clientWidth)}).map(x=>x.id||x.textContent)"; assert await pg.evaluate(q) == [], (vp, await pg.evaluate(q)); await pg.evaluate("document.querySelector('#mise').click()"); await pg.wait_for_timeout(400); assert await pg.evaluate(q) == [], (vp, 'お店', await pg.evaluate(q)); await pg.evaluate("document.querySelector('#ten .x').click()"); await pg.click('#start')
    s = await pg.evaluate('__bk.st()'); assert s['stage'] == 0 and s['x'] < 90 and s['w'] == 'town' and s['lights'] == 0, s; assert not e, e; await c.close()
async def apuri(b):
    """IDEA BOX の中から：ゲームの部屋 → あそぶ → ゴール → 箱に入れる → 保管庫に残る。メダルも入る"""
    from ibtest import mk, enter, U
    c, pg, e = await mk(b, 'u1', box=True); await enter(pg, U + '?sky=1'); await pg.wait_for_function('window.IBBox&&IBBox.sky', timeout=20000); await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'));location.hash='arcade'")
    await pg.wait_for_function("(c=>c&&c.dataset.g==='bouken'&&c.querySelector('.film').naturalWidth>300)(document.querySelector('.cab2.focus'))", timeout=20000); await pg.wait_for_timeout(900); await pg.click('#aplay'); await pg.wait_for_selector('#gview.on')
    f = pg.frame_locator('#gview iframe'); await f.locator('#start').wait_for(timeout=20000); f = next(q for q in pg.frames if 'bouken' in q.url); await f.wait_for_function('window.__bk')
    n = await pg.evaluate('IB.medal.get().day.gp||0'); await f.evaluate("document.querySelector('#start').click();__bk.stop()"); q = await f.evaluate(BOT, {'pow': 0}); assert q['st'] == 'goal', q; await f.evaluate("()=>{for(let i=0;i<2400&&__bk.st().st!=='card';i++)__bk.step()}"); assert await pg.evaluate('IB.medal.get().day.gp') == n + 3
    await f.fill('#ta', '雨の日だけ開く店'); await f.evaluate("document.querySelector('#post').click()"); await f.wait_for_selector('#o2.on'); assert await f.inner_text('#o2 h1') == '箱に入れました' and not await f.is_visible('#o2 small')
    t = await pg.evaluate("JSON.parse(localStorage.getItem('ideabox.v1'))[0]"); assert t['text'].startswith('雨の日だけ開く店\n（') and ' × ' in t['text'] and t['from_game'] == 'bouken', t
    await pg.click('.gback'); assert await pg.evaluate("document.querySelector('#gview iframe').src") == 'about:blank'; assert not e, e; await c.close()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); await asyncio.gather(whole(b, 0), whole(b, 1), zenbu(b), rules(b), music(b), machi(b), jinsei(b), sekai(b), ryou(b), apuri(b), michi(b), tsuzuki(b), kyou(b), kin(b), atari(b), flow(b, (390, 844)), flow(b, (320, 568)), flow(b, (1366, 768))); await b.close()
    print('ok')
asyncio.run(main())
