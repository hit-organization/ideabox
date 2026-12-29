import asyncio,sys,os,json,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ibtest as xfertest
from playwright.async_api import async_playwright
P='<img src=x onerror="window.__pwn=1">'
T=int(time.time()*1000)
idea={'id':'evil1','t':P+'たいとる','g':'ゲーム','body':P,'title':P}
docs=[
 ['members/evil',{'code':'x'}],
 ['board/b1',{'key':'k1','ij':json.dumps(idea),'by':'u:evil','t':T,'rx':{},'reps':[{'by':'evil','s':P,'t':T,'text':P}],'aiSeen':{}}],
 ['ideas/i1',{'ij':json.dumps(idea),'by':'evil','t':T}],
 ['chars/c1',{'name':P,'img':'x" onerror="window.__pwn=2','by':'evil','t':T,'tone':'cool','col':0,'body':0}],
]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    c,pg,e=await xfertest.mk(b,'u1',docs);await xfertest.enter(pg);await pg.wait_for_timeout(2500)
    for nav in ['club','vault','lab','home']:
      await pg.evaluate(f"location.hash='#{nav}'");await pg.wait_for_timeout(1200)
      await pg.evaluate("document.querySelectorAll('.room.on button, .room.on .card').forEach((x,i)=>{if(i<40&&!/del|削除|消/.test(x.className+x.textContent))try{x.click()}catch(e){}})");await pg.wait_for_timeout(600)
      print(nav, await pg.evaluate("document.body.innerHTML.includes('＜img')"), await pg.evaluate("document.body.innerHTML.includes('onerror')"))
    print('pwn',await pg.evaluate("window.__pwn"), 'errors',e[:5])
    assert not e and not await pg.evaluate('window.__pwn'),e
    print('board has evil text',await pg.evaluate("document.body.innerText.includes('＜img')"))
    await b.close()
asyncio.run(main())
