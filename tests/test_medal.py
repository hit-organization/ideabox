# メダルの配り方：投稿10枚（お題つき20枚）×3回／一言3枚×5回・届かなかったら付かない／ゲームは知王伝も合わせて1日15枚／前の日の記録・持っている枚数はそのまま／メダル帳の表示
import asyncio
from ibtest import *
from playwright.async_api import async_playwright
N="IB.medal.get().n"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();c,pg,e=await mk(b,'u1',[['members/u1',{'t':1}],*[[f'ideas/{k}',{'t':1798178400000,'ij':json.dumps({'id':k,'genre':'ideal','mode':'text','text':'返す紙'+k}),'genre':'ideal'}] for k in ('p1','p2')]],box=True)
    # 2.11.0 までの今日の記録がある人
    await c.add_init_script("if(!localStorage.getItem('t.s')){localStorage.setItem('t.s','1');const d=new Date();localStorage.setItem('ideabox.medal',JSON.stringify({n:500,total:900,chioN:0,day:{d:d.getFullYear()+'-'+(d.getMonth()+1)+'-'+d.getDate(),game:5,chio:4}}))}")
    await enter(pg);await pg.wait_for_timeout(4500);ev=pg.evaluate
    m=await ev(N);assert m>=500,m
    # ゲーム：5→10→15でとまる。知王伝も同じ枠
    r=await ev("[IB.medal.add(6,'game'),IB.medal.add(5,'chio'),IB.gameLeft(),IB.medal.add(6,'game'),IB.medal.add(5,'chio'),IB.gamePay(10),IB.gameLeft()]");assert r==[6,5,4,4,0,0,0],r;assert await ev(N)==m+15
    # 投稿：ふつう10、お題つき20、4回目は0（今週のミッションは別に数える）
    m=await ev(N);await ev("window.__lastOdai=0;dispatchEvent(new Event('ib-posted'));0");assert await ev(N)==m+10
    await ev("window.__lastOdai=1;dispatchEvent(new Event('ib-posted'));0");assert await ev(N)==m+30
    await ev("window.__lastOdai=0;dispatchEvent(new Event('ib-posted'));0");await pg.wait_for_timeout(1500);m=await ev(N)
    await ev("dispatchEvent(new Event('ib-posted'));0");assert await ev(N)==m
    # 一言：届かなかったら付かない。届いたら+3、1日5回まで
    for bad in (True,False):
      if not await pg.locator('#reader.on').count():
        await ev("document.querySelector('#drawBtn').click()");await pg.wait_for_selector('#reader.on',timeout=20000);await pg.wait_for_function("!document.querySelector('#skip.on')",timeout=15000);await pg.wait_for_timeout(3500)
      if bad:await ev("window.__say=IBS.say;IBS.say=async()=>{throw new Error('x')};0")
      else:await ev("IBS.say=window.__say;0")
      m=await ev("(IB.medal.get().day.word||0)");await pg.click('#rSay');await pg.click('.wdk button >> nth=0');await pg.click('#wdSend');await pg.wait_for_timeout(2500);assert await ev("(IB.medal.get().day.word||0)")==m+(0 if bad else 1),bad
    assert await ev("[1,2,3,4,5].map(()=>IB.medal.add(3,'word'))")==[3,3,3,3,0]
    # メダル帳
    await ev("document.querySelector('#mdc').click()");await pg.click('.mdhow summary');await pg.wait_for_timeout(400);t=await ev("document.querySelector('.mdways').textContent")
    for w in ('お題つきは2倍）+10今日 3/3','一言返す+3今日 5/5','ゲームで遊ぶ+1〜今日 15/15枚'):assert w in t,(w,t)
    await pg.locator('.mdways').scroll_into_view_if_needed();await ev("document.querySelector('.mdhow').scrollIntoView();0");await pg.wait_for_timeout(300);await pg.screenshot(path=OUT+'/medal.png')
    # 日が変わったら、また15枚
    assert await ev("(()=>{const o=JSON.parse(localStorage['ideabox.medal']);o.day.d='2020-1-1';localStorage['ideabox.medal']=JSON.stringify(o);return IB.gameLeft()})()")==15
    print('errors',e);assert not e;await b.close()
asyncio.run(main())
