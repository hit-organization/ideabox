import asyncio,sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ibtest as xfertest
from playwright.async_api import async_playwright
T=1797480000000
def idea(i,t):return json.dumps({'id':'o'+str(i),'genre':'ideal','mode':'text','text':t,'ar':1.3,'date':'2026.12.16'},ensure_ascii=False)
DOCS=[[f'ideas/o{i}',{'ij':idea(i,'テスト紙%d'%i),'genre':'ideal','by':f'u{i+2}','t':T-i}] for i in range(4)]
DOCS+=[[f'board/b{i}',{'key':f'o{i}','ij':idea(i,'掲示%d'%i),'by':f'u:u{i+2}','t':T-i,'rx':{},'reps':[],'aiSeen':{}}] for i in range(2)]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    c,B,eb=await xfertest.mk(b,'uidB',DOCS);await xfertest.enter(B);await B.wait_for_timeout(2000)
    await B.click('#postBtn');await B.wait_for_timeout(600);await B.fill('#tarea','Bの紙');await B.click('#pSend');await B.wait_for_timeout(3000)
    await B.click('#drawBtn');await B.wait_for_timeout(3000);await B.click('#rClose');await B.wait_for_timeout(2500)
    v=await B.evaluate("JSON.parse(localStorage.getItem('ideabox.v1')||'[]').length")
    pv=await B.evaluate("[...__MOCK.docs.keys()].filter(k=>k.startsWith('pv/')).length")
    print('B vault',v,'pv docs',pv,'elec key',await B.evaluate("mkey&&0")if False else '')
    st=json.loads(await B.evaluate("JSON.stringify([...__MOCK.docs.entries()])"))
    # admin
    c2,A,ea=await xfertest.mk(b,'uidA',st);await xfertest.enter(A);await A.wait_for_timeout(2000)
    await A.evaluate("location.hash='kanri'");await A.wait_for_timeout(900);await A.fill('#axW','kanri');await A.click('#axGo');await A.wait_for_timeout(800);await A.screenshot(path=xfertest.OUT+'/ra.png');print('isadmin',await A.evaluate('IBS.isAdmin()'),await A.evaluate("!!document.querySelector('#axRs')"))
    await A.evaluate("window.__rl=0;location.reload=()=>{window.__rl=1}")
    await A.click('#axRs');await A.wait_for_timeout(700);await A.click('#askY');await A.wait_for_timeout(1200);# 押す前から待ちかまえる（重いときでも、画面が開き直る前に文字を読めるように）
    w=asyncio.create_task(A.wait_for_function("(t=>/^リセット/.test(t)&&t)(document.querySelector('#toast')?.textContent||'')"));await A.wait_for_timeout(50);await A.click('#askY')
    print('reset result:',await(await w).json_value())
    # ↑ 'ks mid' の行に「リセットしました（N件消去）」と出れば、管理者側の削除は成功（このあと画面が開き直り、偽Firebaseは初期状態に戻る）
    # B receives reset live
    await B.evaluate("location.reload=()=>{window.__rl=1}")
    await B.evaluate("IBS.admSet({reset:Date.now()})");await B.wait_for_timeout(2000)
    print('B after: vault',await B.evaluate("JSON.parse(localStorage.getItem('ideabox.v1')||'[]').length"),'pv docs',await B.evaluate("[...__MOCK.docs.keys()].filter(k=>k.startsWith('pv/')&&!k.split('/').pop().startsWith('_')).length"),'reload',await B.evaluate("window.__rl"),'resetAt',await B.evaluate("localStorage.getItem('ideabox.resetAt')"))
    print('errors',ea,eb);await b.close()
asyncio.run(main())
