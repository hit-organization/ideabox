# 知王伝「神々の試練」をIDEA BOXの中で遊ぶ：
# 勝つ → メダル+5（初めての神は+15）→ 神のお題で投稿 → ゲームが閉じて投稿画面 → 投稿でメダル+10（1日1回）
import asyncio,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ibtest
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    c,pg,e=await ibtest.mk(b,'u1');await c.add_init_script("localStorage.setItem('chiouden.nx.on','1')");await ibtest.enter(pg);await pg.wait_for_timeout(2000)
    m0=await pg.evaluate("IB.medal.get().n")
    await pg.evaluate("location.hash='#arcade'");await pg.wait_for_timeout(1200)
    await pg.keyboard.press('ArrowRight');await pg.wait_for_timeout(700)
    await pg.click('#aplay');await pg.wait_for_timeout(6000)
    fr=[f for f in pg.frames if 'chioden' in f.url][0]
    print('home buttons',await fr.evaluate("[...document.querySelectorAll('button')].filter(b=>b.offsetParent).map(b=>b.textContent.trim())"))
    await fr.click('.nx-go');await fr.wait_for_timeout(800)
    for t in range(30):
      if not await fr.query_selector('.nx-battle'):break
      assert await fr.evaluate("(()=>{const L=[...document.querySelectorAll('.nx-opt')],s=L[0].querySelector('span'),t=s.textContent;s.textContent='国際連合教育科学文化機関のことである';const ok=L.every(o=>{const r=o.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+1});s.textContent=t;return ok})()") # 長い答えでも画面からはみ出さない
      a=await fr.evaluate("nxState().m.q.a");await fr.click(f'.nx-opt[data-i="{a}"]',force=True);await fr.wait_for_timeout(900)
    await fr.wait_for_timeout(2500)
    res=await fr.evaluate("document.querySelector('.nx-result h1')?.textContent")
    await pg.screenshot(path=ibtest.OUT+'/chionx_result.png')
    await pg.wait_for_timeout(800)
    m1=await pg.evaluate("IB.medal.get().n")
    await fr.click('.nx-oracle .nx-go');await pg.wait_for_timeout(1200)
    gv=await pg.evaluate("document.querySelector('#gview').classList.contains('on')")
    pad=await pg.evaluate("document.querySelector('#pad').classList.contains('on')")
    ph=await pg.evaluate("document.querySelector('#tarea').placeholder")
    await pg.screenshot(path=ibtest.OUT+'/chionx_post.png')
    await pg.fill('#tarea','ポセイドンのお題：大学の雨の日に傘をシェアする仕組み');await pg.click('#pSend');await pg.wait_for_timeout(8000)
    m2=await pg.evaluate("IB.medal.get().n")
    print('result',res,'medals',m0,m1,m2,'game open',gv,'pad',pad)
    print('hint',ph)
    print('errors',e)
    await b.close()
asyncio.run(main())
