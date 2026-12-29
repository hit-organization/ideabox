# はじめの紙：管理画面のボタンで15枚（各ジャンル3枚）が箱に入る／2回押しても増えない／部員が引ける・「はじめの紙」と付く・一言を返せて管理者に届く／お題の候補にならない
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();c,A,e=await mk(b,'uA',box=True);await enter(A)
    await A.evaluate("location.hash='#kanri'");await A.wait_for_selector('#axW');await A.wait_for_timeout(1500);await A.fill('#axW','kanri');await A.click('#axGo');await A.wait_for_selector('#axSd')
    await A.click('.adsd summary');await A.locator('.adsd').scroll_into_view_if_needed();await A.screenshot(path=OUT+'/seed_adm.png')
    await A.click('#axSd');await A.wait_for_selector('#askY');await A.wait_for_timeout(300);await A.click('#askY');await A.wait_for_function("/15枚とも入っています/.test(document.querySelector('#admw').textContent)",timeout=15000)
    st=json.loads(await A.evaluate("JSON.stringify([...__MOCK.docs.entries()])"));I=[json.loads(v['ij']) for k,v in st if k.startswith('ideas/')]
    g={};[g.update({x['genre']:g.get(x['genre'],0)+1}) for x in I];print(g);assert len(I)==15 and set(g.values())=={3} and len(g)==5 and all(x['seed']==1 for x in I)
    assert sum(k.startswith('own/i_hajime') for k,_ in st)==15
    assert await A.evaluate("IBSeed.put()")==0 and await A.evaluate("JSON.parse(localStorage['ideabox.v1']).filter(x=>x.seed).length")==15
    assert not await A.evaluate("IBS.odaiNext&&IBS.odaiNext()||''")
    c2,B,e2=await mk(b,'uB',docs=[x for x in st if not x[0].startswith('admins/')],box=True);await enter(B)
    assert await B.evaluate("(()=>{for(let i=0;i<100;i++)if(!pick().seed)return 0;return 1})()")
    await B.evaluate("document.querySelector('#drawBtn').click()");await B.wait_for_selector('#reader.on',timeout=20000);await B.wait_for_function("/まだ引いていない紙は あと14枚/.test(document.body.innerText)",timeout=15000)
    assert await B.inner_text('#sheet .smp')=='はじめの紙';assert await B.inner_text('#rSay')=='一言返す';await B.wait_for_timeout(1500);await B.screenshot(path=OUT+'/seed_draw.png')
    k=await B.evaluate("IB.current.id");await B.evaluate("IBS.say(IB.current.id,'やってみたい')")
    assert await B.evaluate("JSON.parse(localStorage['ideabox.v1'])[0].seed")==1
    w=json.loads(await B.evaluate("JSON.stringify([...__MOCK.docs.entries()].filter(x=>x[0].startsWith('wd/')||x[0].startsWith('said/')))"))
    c3,D,e3=await mk(b,'uA',docs=st+w,box=True);await enter(D);await D.wait_for_function("IBS.words().length===1",timeout=15000);assert (await D.evaluate("IBS.words()[0].x"))=='やってみたい'
    print('errors',e,e2,e3);assert not e+e2+e3;await b.close()
asyncio.run(main())
