"""アイデア大冒険：5つの世界を自動で走りぬける・分かれ道で選べる・落ちても戻って立てる・最後にアイデアを箱に入れられる・はみ出さない"""
import asyncio, ibtest
from playwright.async_api import async_playwright
U = ibtest.U.replace('index.html', 'games/bouken/index.html')
BOT = r"""(w0)=>{const k=__bk,K=k.K,R={};for(const w of w0){k.warp(w,340);let n=0,die=0,was=0,h=0,tg=0,lg=[],px=0,stuck=0,maxs=0,was2=0;
 while(n<9000){n++;const s=k.st();if(s.st!=='play'||s.w!==w)break;if(s.dead&&!was){die++;lg.push([s.x|0,n])}was=s.dead;let r=1,j=0;
  const L=k.land().find(a=>s.x>=a[0]-8&&s.x<=a[1]+8&&s.y>=-.1),P=k.plats(),c=P.find(p=>Math.abs(p.x-s.x)<p.w/2+5&&Math.abs(p.y-s.y)<2);
  if(w==='conv'){const T=P.filter(p=>p.x>s.x+22)[0];if(s.on){const e=L?L[1]:c?c.x+19:1e9;if(e<1700&&s.x>e-9){const g=k.land().find(a=>a[0]>s.x&&a[0]-e<34);if(g||(T&&T.on&&(T.i<1||T.i>2||s.t%236<100))){h=26;tg=g?g[0]+14:T.x}else r=0}}if(h>0){h--;j=1}if(!s.on)r=s.x<tg-4?1:0}
  if(w==='rain'){const C=k.WORLDS.rain.COL,e=L?L[1]:c?c.x+c.w/2:1e9,q=C.find(q=>q.x+q.w>s.x-4&&q.x<s.x+90),wall=s.x>930&&s.x<1000;if(s.on){if(e<1700&&s.x>e-9){if(e<500||!q||q.k===undefined||((s.t+q.k)%220<60))h=1;else r=0}else if(wall&&s.x>950){h=1;r=0}else h=0}else{const v=C.find(q=>s.x>q.x+14&&s.x<q.x+q.w);if(v&&s.y>-105&&(v.a>.4))r=0}
   if(h){j=1;const p=P.find(p=>Math.abs(p.x-s.x)<8&&s.y<p.y&&s.y>-90);if(p&&!s.on){r=0;if(s.y<p.y-8)j=0}}}
  if(w==='lib'){const b=P.find(p=>!p.lad&&p.x-s.x>8&&p.x-s.x<34&&Math.abs(p.y-s.y)<8),l=k.WORLDS.lib.LD,o=k.WORLDS.lib.HS.find(x=>x>s.x&&x-s.x<16);if(s.on){if(c&&c.lad){r=0;if(o||s.lad>=1437){h=22;if(s.lad>=1437)r=1}}else if(s.y===0&&s.x>860&&s.x<1484){if(s.x<898)r=1;else if(s.x>912)r=0;else r=0;if(s.x>=892&&s.x<=915&&l.st===0)h=24;if(s.x>915)r=-1}else if(b)h=14}
   else if(s.y<-1&&s.x>880&&s.x<960&&l.st===0)r=s.x<930?1:0;if(h){h--;j=1}}
  if(w==='fest'){const a=k.WORLDS.fest.AN.find(a=>a.x-s.x>8&&a.x-s.x<46);if(s.held>=0){r=0;if(s.th>.42&&s.th<.75&&s.om>.01)j=was2?0:1}else if(s.on){if(L&&L[1]<1790&&s.x>L[1]-9)h=20}if(h){h--;j=1}}was2=s.held>=0&&j;
  if(w==='eki'){const E=k.WORLDS.eki,o=[...E.SA,...E.SB].find(x=>x>s.x&&x-s.x<62),on=c?c.y:0;if(s.on){if(s.y===0&&s.x>508&&s.x<530){h=24}else if(on===-44){r=s.x<s.tr+300?1:0;if(o)h=24}else if(s.y===-36&&s.x>2400){h=26}else if(on===-78){r=s.x<s.tb+300||s.tb>=3080?1:0;if(o&&s.tbv>1)h=24}}if(h){h--;j=1}}
  K.r=r===1?1:0;K.l=r===-1?1:0;K.j=j;k.step();if(Math.abs(s.x-px)<.2)stuck++;else stuck=0;maxs=Math.max(maxs,stuck);px=s.x}
 const s=k.st();R[w]={sec:+(n/60).toFixed(1),die,lg:lg.slice(0,6),end:s.w!==w||s.st!=='play',x:s.x|0,y:s.y|0,maxs}}K.r=K.l=K.j=0;return R}"""
POWBOT = r"""()=>{const k=__bk,K=k.K,R=[],all=Object.keys(k.WORLDS);
for(const p of all)for(const w of all)if(p!==w)for(const use of [1,0]){k.pow(p);k.warp(w,k.WORLDS[w].ex-(p==='eki'?70:45));k.step();let n=0,j=0,got=0,s;
 const X=k.WORLDS[w].ex,maxn=420;let ph=0;
 while(n++<maxn){s=k.st();if(s.exw){got=n;break}if(s.st!=='play'||s.dead)break;K.r=K.l=0;j=0;
  if(p==='eki')K.r=1;
  else if(p==='fest'){ // 手前から花火で前へ
    if(s.on){j=n%30<20?1:0;}else if(s.vy<=-1&&!s.pu)j=1;else if(use&&!s.pu)j=ph?0:1;if(s.x>X+10)K.l=1;else if(!s.on&&s.pu)K.r=1;else if(s.on&&s.x>X-30)K.l=1}
  else{if(s.x<X-4)K.r=1;else if(s.x>X+4)K.l=1;if(s.on)j=n%30<20?1:0;else if(p==='rain')j=use?1:(s.vy<0?1:0);else if(s.vy<0&&!s.pu)j=s.vy>-1&&use?(ph?0:1):1;else if(use&&!s.pu)j=ph?0:1;else j=s.pu&&p==='conv'&&s.vy<0?1:0;
    if(p==='rain'&&!use&&s.vy>=-1.2)j=0}
  ph=j;K.j=j;k.step()}
 K.r=K.l=K.j=0;R.push([p,w,use,got])}
return R}"""
OVER = "[...document.querySelectorAll('.on h1,.on p,.on .btn,.on textarea,.on .who button,body:not(.menu) .pad button,#word.on')].filter(x=>{const r=x.getBoundingClientRect();return r.width&&(r.left<-.5||r.right>innerWidth+.5||r.bottom>innerHeight+.5)}).map(x=>x.id||x.textContent)"
async def page(b, vp):
    c, pg, e = await ibtest.mk(b, 'u1', [], vp=vp); await pg.goto(U); await pg.wait_for_function('window.__bk', timeout=30000); return c, pg, e
async def world(b, w):
    c, pg, e = await page(b, (390, 844)); await pg.click('#start')
    r = (await pg.evaluate(BOT, [w]))[w]; assert r['end'] and r['die'] == 0 and r['sec'] < 45, (w, r)
    assert not e, e; await c.close()
async def fall(b):
    # 落ちたら手前に戻って立つ（水路・ちょうちんの間・線路）
    c, pg, e = await page(b, (390, 844)); await pg.click('#start')
    for w, x, to in (('conv', 460, 470), ('fest', 750, 770), ('eki', 500, 520)):
        # 電車は屋根に乗らないと動かないので、駅は屋根より低い所を右へ歩いて線路に落ちる
        s = await pg.evaluate("([w,x])=>{const k=__bk;k.warp(w,x);k.step();k.K.r=1;let d=0;for(let i=0;i<90;i++){k.step();d=d||k.st().dead}k.K.r=0;for(let i=0;i<120;i++)k.step();return {d,...k.st()}}", [w, x])
        assert s['d'] and not s['dead'] and s['on'] and s['y'] == 0 and s['x'] < to, (w, s)
    # ちょうちんは、何もしなければつかまったまま落ちない
    s = await pg.evaluate("(()=>{const k=__bk;k.warp('fest',815,-34);for(let i=0;i<900;i++)k.step();return k.st()})()"); assert s['held'] == 1 and not s['dead'], s
    assert not e, e; await c.close()
async def powers(b):
    # 1つ目の世界の力を持って2つ目へ：3つ目のことばは、20通りどれでも力を使えば取れ、使わなければ取れない（速さだけは走れば追いつく）
    c, pg, e = await page(b, (390, 844)); await pg.click('#start'); r = await pg.evaluate(POWBOT); assert len(r) == 40
    assert not [x for x in r if x[2] and not x[3]], r; assert not [x for x in r if not x[2] and x[3] and x[0] != 'eki'], r
    # 空中で使えるのは1回だけ。ちょうちんを離すボタンで、力まで使ってしまわない
    s = await pg.evaluate("(()=>{const k=__bk;k.pow('conv');k.warp('fest',815,-34);for(let i=0;i<60;i++)k.step();k.K.j=1;k.step();k.step();const a=k.st();k.K.j=0;k.step();k.K.j=1;k.step();const b=k.st().pu;k.K.j=0;return [a.held,a.pu,b]})()"); assert s == [-1, 0, 1], s
    assert not e, e; await c.close()
async def music(b):
    # 世界の曲に変わる・1つ目の世界の楽器が2つ目の曲に重なる・おわりは2つの楽器・消せて、IDEA BOX と同じ設定に残る
    c, pg, e = await page(b, (390, 844)); now = lambda *w: pg.wait_for_function("w=>JSON.stringify(MU.info().now.sort())===JSON.stringify(w.sort())", arg=list(w), timeout=20000)
    assert await pg.evaluate("MU.info().state") is None                       # さわるまで鳴らさない
    await pg.evaluate("__bk.opts(['conv','rain'])"); await pg.click('#start'); await now('bed:town')
    walk = "()=>{const k=__bk;k.K.r=1;let n=0;while(!k.st().w&&n++<900)k.step();k.K.r=0}"; end = "()=>{const k=__bk,w=k.st().w;k.warp(w,k.WORLDS[w].end-12);k.K.r=1;let n=0;while(k.st().w&&k.st().st==='play'&&n++<300)k.step();k.K.r=0}"
    await pg.evaluate(walk); await now('bed:rain'); await pg.evaluate(end); await now('bed:town', 'car:rain')
    await pg.evaluate("__bk.opts(['eki','fest'])"); await pg.wait_for_function("__bk.st().st==='play'", timeout=20000); await pg.evaluate(walk); await now('bed:fest', 'car:rain')
    await pg.evaluate(end); await pg.wait_for_selector('#o1.on', timeout=20000); await now('bed:town', 'car:rain', 'car:fest')
    await pg.click('#snd'); await now(); assert await pg.evaluate("localStorage.getItem('ideabox.bgm')") == 'off'
    await pg.click('#again'); await pg.wait_for_timeout(600); assert await pg.evaluate("MU.info().now") == [] and not await pg.locator('#snd').is_visible()
    assert not e, e; await c.close()
async def flow(b, vp, up):
    c, pg, e = await page(b, vp); assert await pg.evaluate(OVER) == [], (vp, 'はじめ')
    await pg.click('#who button[data-k=radio]'); await pg.evaluate("__bk.opts(['conv','rain'])"); await pg.click('#start')
    if vp[0] < 800:                                            # 本物のボタンで右へ動く
        q = await pg.locator('#br').bounding_box(); await pg.mouse.move(q['x'] + 20, q['y'] + 20); await pg.mouse.down(); await pg.wait_for_function('__bk.st().x>75', timeout=15000); await pg.mouse.up(); assert await pg.evaluate('__bk.K.r') == 0
    # 上の紙は跳んで、下の紙は歩いて取る
    await pg.evaluate("up=>{const k=__bk;k.K.r=1;let n=0;while(!k.st().w&&n++<900){if(up&&k.st().x>186)k.K.j=1;k.step()}k.K.r=k.K.j=0}", up)
    s = await pg.evaluate('__bk.st()'); assert s['w'] == ('conv' if up else 'rain'), s
    await pg.wait_for_timeout(900); assert await pg.evaluate(OVER) == [], (vp, 'ことば')
    go = "w=>{const k=__bk;k.warp(w,k.WORLDS[w].ex-(k.st().stage?70:0));k.K.r=1;let n=0;while(k.st().w&&k.st().st==='play'&&n++<400)k.step();k.K.r=0}"
    await pg.evaluate(go, s['w']); s2 = await pg.evaluate('__bk.st()'); assert s2['stage'] == 1 and not s2['w'] and s2['pw'] == s['w'], s2
    await pg.wait_for_timeout(1500); assert await pg.evaluate(OVER) == [], (vp, '力')
    await pg.wait_for_function("__bk.st().st==='play'", timeout=20000); await pg.evaluate("(()=>{const k=__bk;k.K.r=1;let n=0;while(!k.st().w&&n++<900)k.step();k.K.r=0})()")
    w = await pg.evaluate('__bk.st().w'); assert w and w != s['w']; await pg.evaluate(go, w)
    await pg.wait_for_selector('#o1.on', timeout=20000); assert await pg.evaluate(OVER) == [], (vp, 'おわり'); assert await pg.locator('#post').is_disabled(); assert not await pg.locator('#s2').is_visible()
    await pg.fill('#ta', '本を置いていける棚'); await pg.click('#post'); assert '本を置いていける棚' in await pg.inner_text('#o2'); await pg.click('#again2')
    s = await pg.evaluate('__bk.st()'); assert s['stage'] == 0 and s['x'] < 90 and not s['w'], s; assert not e, e; await c.close()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); await asyncio.gather(*[world(b, w) for w in ('conv', 'rain', 'lib', 'fest', 'eki')], fall(b), powers(b), music(b), flow(b, (390, 844), True), flow(b, (320, 568), False), flow(b, (1366, 768), True)); await b.close()
    print('ok')
asyncio.run(main())
