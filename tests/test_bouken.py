"""アイデア大冒険（試作）：自動で最後まで走れる・落ちても戻って立てる・ボタンで動く・画面からはみ出さない"""
import asyncio, ibtest
from playwright.async_api import async_playwright
U = ibtest.U.replace('index.html', 'games/bouken/index.html')
BOT = '''()=>{const k=__bk,K=k.K;let n=0,die=0,was=0,hold=0,tg=0;const LAND=[[-300,470],[640,1010],[1670,2300]];
 while(n<6000){n++;const s=k.st();if(s.st==='end')break;if(s.dead&&!was)die++;was=s.dead;const L=LAND.find(a=>s.x>=a[0]-8&&s.x<=a[1]+8&&s.y>=-.1),T=k.TR.filter(p=>p.x>s.x+22)[0],c=k.TR.find(p=>Math.abs(p.x-s.x)<24);
  let r=1,j=0;if(s.on){const e=L?L[1]:c?c.x+19:1e9;if(e<1700&&s.x>e-9){const g=LAND.find(a=>a[0]>s.x&&a[0]-e<34);if(g||(T&&T.on&&(T.i<1||T.i>2||s.t%236<100))){hold=26;tg=g?g[0]+14:T.x}else r=0}}
  if(hold>0){hold--;j=1}if(!s.on)r=s.x<tg-4?1:0;K.r=r;K.j=j;k.step()}K.r=K.j=0;return {sec:n/60,die,st:k.st().st}}'''
async def one(b, vp):
    c, pg, e = await ibtest.mk(b, 'u1', [], vp=vp); await pg.goto(U); await pg.wait_for_function('window.__bk', timeout=30000)
    over = "[...document.querySelectorAll('.on h1,.on p,.on .btn,.pad button')].filter(x=>{const r=x.getBoundingClientRect();return r.width&&(r.left<0||r.right>innerWidth+.5||r.bottom>innerHeight+.5)}).length"
    assert await pg.evaluate(over) == 0, ('はみ出し', vp)
    await pg.click('#start')
    if vp[0] < 800:                                            # 本物のボタンを押して右へ動く
        q = await pg.locator('#br').bounding_box(); await pg.mouse.move(q['x'] + 20, q['y'] + 20); await pg.mouse.down(); await pg.wait_for_function('__bk.st().x>75', timeout=15000); await pg.mouse.up()
        assert await pg.evaluate('__bk.K.r') == 0
    r = await pg.evaluate(BOT); assert r['st'] == 'end' and r['die'] == 0 and r['sec'] < 40, (vp, r)
    await pg.wait_for_selector('#o1.on', timeout=20000); assert await pg.evaluate(over) == 0; await pg.click('#again')
    # 水路に落ちたら、手前の岸に戻って立つ
    s = await pg.evaluate("(()=>{__bk.warp(460);for(let i=0;i<5;i++)__bk.step();__bk.K.r=1;for(let i=0;i<70;i++)__bk.step();const d=__bk.st().dead;__bk.K.r=0;for(let i=0;i<120;i++)__bk.step();return {d,...__bk.st()}})()")
    assert s['d'] and not s['dead'] and s['on'] and s['y'] == 0 and s['x'] < 470, s
    assert not e, e; await c.close()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); await asyncio.gather(*[one(b, v) for v in ((390, 844), (320, 568), (1366, 768))]); await b.close()
    print('ok')
asyncio.run(main())
