# ふだんのテストには入れない。npm の firebase を IB_FB_DIR に、Firestoreエミュレータ（127.0.0.1:8099、firestore.rules つき）が要る
# 本物のfirebase（CDNと同じファイル）＋エミュレータで、電波を切ったときの動きを見る
import asyncio,json,sys,os,urllib.request
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ibtest;from playwright.async_api import async_playwright
FB=os.environ['IB_FB_DIR'].rstrip('/')+'/'
B='http://127.0.0.1:8099/v1/projects/test/databases/(default)/documents/'
op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def rest(p,body=None,m='GET'):
  r=urllib.request.Request(B+p,data=json.dumps(body).encode() if body else None,method=m,headers={'Authorization':'Bearer owner','Content-Type':'application/json'})
  return json.loads(op.open(r).read() or b'{}')
def texts():
  return sorted(json.loads(d['fields']['ij']['stringValue'])['text'] for d in rest('ideas?pageSize=100').get('documents',[]))
async def ctx(b,uid,**k):
  c,pg,e=await ibtest.mk(b,uid,None,box=True,**k)
  await c.unroute('https://www.gstatic.com/firebasejs/**');st={'cdn':True}
  async def rt(r):
    n=r.request.url.split('/')[-1].split('?')[0]
    if not st['cdn']:return await r.abort()
    if n=='firebase-auth.js':return await r.fulfill(path=ibtest.MOCK+n,content_type='text/javascript')
    if n=='firebase-firestore.js':
      v=r.request.url.replace('firebase-firestore.js','real-firestore.js')
      return await r.fulfill(content_type='text/javascript',body=f"export * from '{v}';import{{initializeFirestore as I,connectFirestoreEmulator as C}} from '{v}';export const initializeFirestore=(a,o)=>{{const d=I(a,{{...o}});C(d,window.__EMU||'127.0.0.1',8099,{{mockUserToken:{{user_id:window.__UID}}}});window.__DB=d;return d}}")
    if n=='real-firestore.js':n='firebase-firestore.js'
    import re;await r.fulfill(body=re.sub(r'firebasejs/[0-9.]+/','firebasejs/10.12.2/',open(FB+n).read()),content_type='text/javascript')
  await c.route('https://www.gstatic.com/firebasejs/**',rt)
  pg.on('console',lambda m:print('  [c]',m.text[:200]) if os.environ.get('DBG') and m.type in('warning','error') else None)
  return c,pg,e,st
async def post(pg,t):
  await pg.evaluate("document.querySelector('#postBtn').click()");await pg.wait_for_selector('#pad.on');await pg.fill('#tarea',t);await pg.click('#pSend')
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-proxy-server']);rest('members/u1',{'fields':{'t':{'integerValue':'1'}}},'PATCH')
    c,pg,e,st=await ctx(b,'u1');await pg.goto(ibtest.U);await pg.wait_for_function("window.IBS&&IBS.on",timeout=20000);print('開いた V2',await pg.evaluate('IBS.anonOK()'))
    await pg.wait_for_timeout(1500);await post(pg,'電波あり');await pg.wait_for_timeout(5000);print('1',texts())
    await c.set_offline(True);await post(pg,'途中で切れた');await pg.wait_for_timeout(4500);print('2 切れた時:',await pg.inner_text('#toast'),texts())
    await c.set_offline(False);await pg.wait_for_timeout(9000);print('3 戻した',texts())
    # 電波がないまま開く
    st['cdn']=False;await pg.goto(ibtest.U);await pg.wait_for_timeout(3000);print('4 開けたか',await pg.evaluate("[IBS.on,IBS.failed,document.documentElement.className]"))
    await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))");await post(pg,'切れたまま開いた');await pg.wait_for_timeout(4500);print('   案内:',await pg.inner_text('#toast'))
    st['cdn']=True;await pg.goto(ibtest.U);await pg.wait_for_timeout(9000);print('5 つながって開き直した',await pg.evaluate("[IBS.on,JSON.parse(localStorage['ideabox.v1']).map(x=>x.text)]"),texts());assert texts()==['切れたまま開いた','途中で切れた','電波あり'];print('errors',[x for x in e if 'ERR_' not in x][:3])
    await b.close()
if __name__=="__main__":asyncio.run(main())
