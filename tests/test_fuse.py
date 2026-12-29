import asyncio,sys,os,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ibtest as xfertest
from playwright.async_api import async_playwright
MODE=sys.argv[1] if len(sys.argv)>1 else 'ai'
async def main():
  if MODE=='ai': pass
  async with async_playwright() as p:
    b=await p.chromium.launch()
    c,A,ea=await xfertest.mk(b,'uidA');await A.set_viewport_size({'width':390,'height':844})
    if MODE=='noai': await c.route('**/firebase-ai.js',lambda r:r.fulfill(status=404,body='x'))
    await xfertest.enter(A);await A.wait_for_timeout(1500)
    await A.evaluate("location.hash='lab'");await A.wait_for_timeout(1200)
    W=await A.evaluate("[...document.querySelectorAll('#kst .kc')].map(b=>b.dataset.id)");assert len(set(W))==2 and all(W),W   # 開いたら、ちがう2枚がもう置いてある
    await A.click('#kNew');await A.wait_for_timeout(800);await A.click('#kGo');await A.wait_for_selector('#fsheet .ftl b');await A.wait_for_timeout(2600)
    tx=await A.inner_text('#lbox');assert 'この2つで、何ができる？' in tx and '%' not in tx and 'ひらめき' not in tx,tx   # 点数・決まり文句は出さない
    assert not await A.evaluate('window.__aiCalls||0'),'押すまでAIは呼ばない'
    await A.screenshot(path=xfertest.OUT+f'/fuse_{MODE}_0.png')
    await A.click('#fsheet [data-x=src]') ;assert await A.locator('#fsheet [data-x=src] p, #fsheet .kxo p').count()==2
    if await A.locator('#fsheet [data-x=ai]').count():await A.click('#fsheet .kx [data-x=ai]');await A.wait_for_timeout(2500)
    fai=await A.evaluate("(()=>{const f=document.querySelector('#fsheet .kai');return f?f.className+' | '+f.innerText.slice(0,300):'none'})()")
    assert (('Gemini' in fai) if MODE=='ai' else ('Gemini' not in fai)),fai
    print('fai',fai)
    print('calls',await A.evaluate('window.__aiCalls'),'docs',await A.evaluate("[...__MOCK.docs.keys()].filter(k=>k.startsWith('aifuse')).length"))
    await A.evaluate("(document.querySelector('#fsheet .kai')||document.body).scrollIntoView()");await A.wait_for_timeout(300)
    await A.screenshot(path=xfertest.OUT+f'/fuse_{MODE}.png')
    print('saved ai',await A.evaluate("JSON.parse(localStorage.getItem('ideabox.v1')).filter(x=>x.ai).length"))
    # 思いつきを書く：重ねた2つの言葉が自由帳の上に出て、ふつうの紙として入る
    ti=await A.evaluate("[...document.querySelectorAll('#fsheet .ftl b')].map(b=>b.textContent)");await A.click('#fW');await A.wait_for_selector('#pad.on');assert await A.evaluate("[...document.querySelectorAll('#padW b')].map(b=>b.textContent)")==ti and not await A.is_visible('#odai')
    await A.fill('#tarea','重ねて思いついた');await A.click('#pSend');await A.wait_for_function("JSON.parse(localStorage.getItem('ideabox.v1')).some(x=>x.text==='重ねて思いついた'&&!x.parts)");await A.wait_for_timeout(4500)
    await A.evaluate("document.querySelector('#postBtn').click()");await A.wait_for_timeout(300);assert await A.evaluate("document.querySelector('#padW').hidden&&!document.querySelector('#pad').classList.contains('pair')");await A.click('#pCancel')
    # キャラ誕生：1枚の紙から1体。お別れもできる
    await A.evaluate("location.hash='lab'");await A.wait_for_timeout(1500);await A.click('#ltabs [data-t=b]');await A.click('#bPick');await A.click('#pkg .mini >> nth=0');await A.wait_for_timeout(900);await A.click('#bGo');await A.wait_for_selector('.ccard',timeout=15000);assert await A.locator('.ccstats').count()==0;await A.wait_for_timeout(700);await A.click('#cOk');await A.wait_for_function("document.querySelectorAll('#myc [data-fig]').length===1")
    await A.wait_for_timeout(700);await A.click('#myc [data-fig]');await A.click('#gsheet [data-m=d]');await A.click('#gsheet [data-m=y]');await A.wait_for_function("document.querySelectorAll('#myc [data-fig]').length===0")
    # 選ぶ：もう片方と同じ紙をえらんだら、もう片方が入れかわる
    await A.click('#ltabs [data-t=f]');k=await A.get_attribute('#kB','data-id');await A.click('#kA');await A.click(f'#pkg .mini[data-id="{k}"]');await A.wait_for_timeout(700);W=await A.evaluate("[...document.querySelectorAll('#kst .kc')].map(b=>b.dataset.id)");assert W[0]==k and W[1]!=k,W
    assert not ea,ea;print('errs',ea);await b.close()
asyncio.run(main())
