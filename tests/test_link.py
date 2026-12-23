import os
import asyncio,json,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ibtest as xfertest
from playwright.async_api import async_playwright
async def dev(b,uid,docs,state=None):
  ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,storage_state=state)
  M=xfertest.MOCK
  await ctx.route('https://www.gstatic.com/firebasejs/**',lambda r:r.fulfill(path=M+r.request.url.split('/')[-1],content_type='text/javascript'))
  await ctx.route('https://fonts.googleapis.com/**',lambda r:r.fulfill(body='',content_type='text/css'))
  await ctx.route('**/config.js',lambda r:r.fulfill(body="window.IB_FB={apiKey:'test',projectId:'test'};",content_type='text/javascript'))
  init=f"window.__UID={json.dumps(uid)};window.__MOCK={{docs:new Map({json.dumps(docs)}),ls:[],writes:0}};"
  init+="try{localStorage.setItem('ideabox.machine','1')}catch(e){};"
  await ctx.add_init_script(init)
  pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.on('console',lambda m:errs.append(m.text) if m.type=='error' and 'fonts' not in m.text and 'gstatic' not in m.text else None)
  await xfertest.enter(pg);await pg.wait_for_timeout(2500)
  return ctx,pg,errs
D=lambda pg:pg.evaluate("[...__MOCK.docs.entries()]")
V=lambda pg:pg.evaluate("JSON.parse(localStorage.getItem('ideabox.v1')||'[]').map(x=>x.text||x.title||x.id)")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    # A: PC
    ca,A,ea=await dev(b,'uidA',[])
    await A.click('#postBtn');await A.wait_for_timeout(700);await A.fill('#tarea','PCで書いた紙');await A.click('#pSend');await A.wait_for_timeout(4500)
    await A.evaluate("IBS.pvPush()");await A.wait_for_timeout(500)
    print('A vault',await V(A),'pv docs',[k for k,_ in await D(A) if k.startswith('pv/')])
    await A.evaluate("document.getElementById('xfOpen').click()");await A.wait_for_timeout(300)
    await A.click('#lkMake');await A.wait_for_timeout(800);code=await A.text_content('#lkCode');print('code',code)
    await A.screenshot(path=xfertest.OUT+'/link_make.png')
    # B: スマホ（自分の紙が1枚ある）
    cb,B,eb=await dev(b,'uidB',await D(A))
    await B.click('#postBtn');await B.wait_for_timeout(700);await B.fill('#tarea','スマホで書いた紙');await B.click('#pSend');await B.wait_for_timeout(4500)
    await B.evaluate("document.getElementById('xfOpen').click()");await B.wait_for_timeout(300)
    await B.fill('#lkIn',code);await B.evaluate("window.location.replace=()=>{}");await B.click('#lkTake');await B.wait_for_timeout(1000)
    print('B msg',await B.text_content('#xMsg'))
    st=await cb.storage_state();docsB=await D(B);await cb.close()
    # Bを開き直す
    cb2,B2,eb2=await dev(b,'uidB',docsB,st);await B2.wait_for_timeout(1500)
    print('B2 pid',await B2.evaluate('IBS.pid'),'linked',await B2.evaluate('IBS.linked'),'vault',await V(B2))
    # Aを開き直す（Bのあずけた紙が来る）
    cb3,A2,ea2=await dev(b,'uidA',await D(B2),await ca.storage_state());await A2.wait_for_timeout(1500)
    print('A2 vault',await V(A2),'isMe(uidB)',await A2.evaluate("IBS.isMe('u:uidB')"))
    print('stock A2',await A2.evaluate('stockN()'),'B2',await B2.evaluate('stockN()'),'gotx', await A2.evaluate("localStorage.getItem('ideabox.gotx')"))
    print('resync',await A2.evaluate('IBS.pvResync()'),await V(A2))
    # A2で1枚ごみ箱→完全に消す、をB側に反映
    await A2.evaluate("(()=>{const L=JSON.parse(localStorage.getItem('ideabox.v1'));const x=L.find(y=>y.text==='スマホで書いた紙');x.deleted=true;IB.store.set(L)})()");await A2.wait_for_timeout(2500)
    cb4,B3,eb3=await dev(b,'uidB',await D(A2),await cb2.storage_state());await B3.wait_for_timeout(1500)
    print('B3 deleted flag',await B3.evaluate("JSON.parse(localStorage.getItem('ideabox.v1')).filter(x=>x.deleted).map(x=>x.text)"))
    print('errs',ea,eb,eb2,ea2,eb3)
    await b.close()
asyncio.run(main())
