# 知王伝の音：曲も効果音も snd/ の録音だけ。計算で作る音は1つも鳴らない。はじめの画面・戦い・勝ち・音の部屋・古い画面
import asyncio,sys,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ibtest
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();c,pg,e=await ibtest.mk(b,'u1',[],vp=(390,844));got=[]
    await c.add_init_script("window.__osc=0;for(const K of [window.AudioContext]){const f=K.prototype.createOscillator;K.prototype.createOscillator=function(){__osc++;return f.call(this)}}")
    pg.on('request',lambda r:got.append(r.url) if re.search(r'\.(mp3|ogg|wav)',r.url) else None)
    await pg.goto(re.sub(r'[^/]*$','',ibtest.U)+'games/chioden/index.html');await pg.wait_for_selector('.nx-go',timeout=60000)
    G=ibtest.ROOT+'/games/chioden/'
    src=await pg.evaluate("Object.fromEntries(Object.keys(AUDIO6).map(k=>[k,AUDIO6[k].src]))")
    bad=[k for k,v in src.items() if v.startswith('a/') or not os.path.exists(os.path.normpath(G+v))];assert not bad and len(src)>80,bad
    now=lambda i:pg.wait_for_function("i=>sound6.music&&sound6.music.id===i&&sound6.music.source",arg=i,timeout=30000)
    await pg.evaluate("state.sound=true");await pg.mouse.click(5,5);await now('title')
    d=await pg.evaluate("[sound6.music.buffer.duration,sound6.music.source.loop]");assert abs(d[0]-136.2576)<.01 and d[1],d
    await pg.click('.nx-go');await pg.wait_for_selector('.nx-opt');g=await pg.evaluate("'g'+String(nxState().m.god+1).padStart(2,'0')");await now(g)
    for i in range(20):
      if await pg.evaluate("nxState().m.phase==='over'||state.screen!=='nxBattle'"):break
      await pg.wait_for_function("nxState().m.phase!=='answer'||performance.now()-nxState().m.t0>320")
      await pg.evaluate("(()=>{const m=nxState().m;if(m.phase==='answer')nxAns(m.q.a)})()");await pg.wait_for_timeout(800)
    await now('win');log=await pg.evaluate("sound6.playLog.map(x=>x.id)");assert {'ui_ready','ui_correct','ui_ko'}<=set(log),log
    await pg.evaluate("go('soundRoom')");await pg.wait_for_selector('.r06-track');assert await pg.evaluate("document.querySelectorAll('.r06-track').length")==5
    await pg.click('.r06-track:nth-child(3) button');await now('m_norse');assert await pg.evaluate("sound6.songs.length")<=2;await pg.screenshot(path=ibtest.OUT+'/chio_oto.png')
    await pg.evaluate("beep('attack');beep('ko');synthNote(60,.2);r08Noise(.1,.1,500);r08Cue(0,1,1)");await pg.wait_for_timeout(300)
    await pg.evaluate("state.sound=false;render()");await pg.wait_for_function("!sound6.music")
    assert await pg.evaluate("__osc")==0 and not [u for u in got if '/a/' in u],got;assert await pg.evaluate("sound6.error")is None;assert not e,e
    print('ok',g,len(set(log)));await b.close()
asyncio.run(main())
