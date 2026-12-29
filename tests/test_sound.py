# 音：録音された6つだけを鳴らす（計算で作った音とBGMは「不快」と言われてやめた。2026-12-29）。スピーカーで消せて、開き直しても消えたまま
import asyncio,re
from ibtest import *
from playwright.async_api import async_playwright
H="""(()=>{window.__s=[];window.__o=0;const A=AudioContext.prototype,d=A.decodeAudioData,st=AudioBufferSourceNode.prototype.start,co=BaseAudioContext.prototype.createOscillator;
BaseAudioContext.prototype.createOscillator=function(){window.__o++;return co.call(this)};
AudioBufferSourceNode.prototype.start=function(...a){if(this.buffer&&this.buffer.length>1)window.__s.push(+this.buffer.duration.toFixed(1));return st.apply(this,a)}})()"""
async def main():
  s=open(ROOT+'/index.html').read() if 'ROOT' in globals() else open('../index.html').read()
  assert s.count('createOscillator')==1 and 'bgm_' not in s,'合成した音が戻っている'
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);c,pg,e=await mk(b,'u1',box=True);await c.add_init_script(H);await pg.reload();await enter(pg);ev=pg.evaluate
    await pg.mouse.click(5,400);await pg.wait_for_function("IB.snd.loaded().length===6",timeout=9000)
    got=lambda:ev("(()=>{const r=__s.slice();__s.length=0;return r})()")
    await pg.wait_for_timeout(3000);await got()
    for f,n in (('click()',.2),('shh()',.4),('charin()',.5),('gashan()',.4),("snd('box')",.1),("snd('win')",2.5)):
      await ev('IB.'+f+';IB.'+f);r=await got();assert len(r)==1 and abs(r[0]-n)<.11,(f,r)  # 重ねて呼んでも1回
      await pg.wait_for_timeout(120)
    await ev("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'));document.querySelector('#bgmb').click()")
    await pg.wait_for_timeout(100);await got();await ev("IB.click();IB.charin();IB.tone('sine',400,500,.1,.1)");await pg.wait_for_timeout(100)
    assert await got()==[] and await ev('__o')==0
    assert await ev("[localStorage['ideabox.se'],localStorage['ideabox.bgm'],bgmb.getAttribute('aria-label')].join()")=='off,off,音を鳴らす'
    await pg.reload();await enter(pg);assert not await ev('IB.sndOn()');await ev('bgmb.click()');assert await ev("IB.sndOn()&&localStorage['ideabox.bgm']")=='on'
    # 全部の部屋を回っても、計算で作った音は鳴らない
    for r in ('vault','club','lab','arcade','settings'):
      await ev(f"location.hash='{r}'");await pg.wait_for_timeout(1800);await ev("location.hash=''");await pg.wait_for_timeout(1200)
    assert await ev('__o')==0 and await got();assert not e,e;await b.close();print('ok')
asyncio.run(main())
