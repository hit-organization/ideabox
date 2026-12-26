# ふだんのテストには入れない（準備は net_real.py と同じ）。本物のfirebaseで、共用のPCを「使い終わる」にしても、つないだスマホの保管庫・メダルが残るか
import asyncio,json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import net_real as N;from net_real import rest,ibtest,async_playwright
from reads_real import put
async def main():
  put('members/a',{'t':1});put('members/pc',{'t':1,'pid':'a'});put('people/a',{'uids':['a','pc']});put('pv/a/i/_medal',{'ij':json.dumps({'n':500,'total':900}),'u':1000})
  for k in range(3):put(f'pv/a/i/k{k}',{'ij':json.dumps({'id':f'k{k}','genre':'trouble','mode':'text','text':f'スマホの紙{k}','kind':'mine','t':k+1}),'u':1000})
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-proxy-server']);c,pg,e,st=await N.ctx(b,'pc');await c.route('**/sky.js*',lambda r:r.fulfill(body='',content_type='text/javascript'));await c.add_init_script("localStorage.setItem('ib.shared','1')")
    await pg.goto(ibtest.U);await pg.wait_for_function('window.IBS&&IBS.on&&IBS.pvReady',timeout=30000);await pg.wait_for_timeout(2500);n=await pg.evaluate("JSON.parse(localStorage['ideabox.v1']).length");assert n==3,n
    p2=await c.new_page();await p2.goto(ibtest.U);await p2.wait_for_function('window.IBS&&IBS.on',timeout=30000) # 2つ目のタブが開いていても
    await pg.evaluate("IBS.leave().then(()=>window.__L=1,x=>window.__L=String(x))");await pg.wait_for_function('window.__L',timeout=25000);print('leave',await pg.evaluate('__L'),await pg.evaluate("Object.keys(localStorage)"));await pg.evaluate("document.dispatchEvent(new Event('visibilitychange'));IBS.pvPush()");await pg.wait_for_timeout(4000)
    d={x['name'].split('/')[-1]:x['fields'] for x in rest('pv/a/i')['documents']};print({k:('del' if 'del' in v else 'ある') for k,v in d.items()});assert all('del' not in d[f'k{k}'] for k in range(3)) and json.loads(d['_medal']['ij']['stringValue'])['total']>=900
    assert await pg.evaluate('__L')==1;print('OK',e);await b.close()
if __name__=='__main__':asyncio.run(main())
