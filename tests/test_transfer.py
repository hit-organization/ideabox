import asyncio,sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ibtest as xfertest
from ibtest import mk,enter
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    # 端末A
    ca,A,ea=await mk(b,'uidA');await enter(A)
    await A.click('#postBtn');await A.wait_for_timeout(700);await A.fill('#tarea','前の端末で書いたアイデア');await A.click('#pSend');await A.wait_for_timeout(4500)
    await A.evaluate("localStorage.setItem('chiouden.gods.r01.v1',JSON.stringify({lv:7}))")
    va=await A.evaluate("JSON.parse(localStorage.getItem('ideabox.v1')||'[]').length")
    await A.evaluate("location.hash='vault'");await A.wait_for_timeout(900)
    await A.evaluate("document.getElementById('xfOpen').click()");await A.wait_for_timeout(300);await A.click('#xMove');await A.click('#xMake');await A.wait_for_timeout(1500)
    code=await A.text_content('#xCode');print('A vault items',va,'code',code)
    await A.screenshot(path=xfertest.OUT+'/x_send.png')
    docs=await A.evaluate("[...__MOCK.docs.entries()]")
    print('xfer docs',[k for k,_ in docs if k.startswith('xfer')], 'size',len(json.dumps([d for k,d in docs if k.startswith('xfer')])))
    # 端末B（別のuid、同じデータベース）
    cb,B,eb=await mk(b,'uidB',docs);await enter(B)
    await B.evaluate("location.hash='vault'");await B.wait_for_timeout(900)
    vb0=await B.evaluate("JSON.parse(localStorage.getItem('ideabox.v1')||'[]').length")
    await B.evaluate("document.getElementById('xfOpen').click()");await B.wait_for_timeout(300);await B.click('#xMove');await B.click('.xseg [data-x=take]')
    await B.fill('#xIn',code.lower().replace('-',' '));await B.wait_for_timeout(100);print('input shown',await B.input_value('#xIn'))
    await B.click('#xTake');await B.wait_for_timeout(300);print('confirm msg',await B.text_content('#xMsg'))
    await B.screenshot(path=xfertest.OUT+'/x_take.png')
    await B.click('#xTake');await B.wait_for_timeout(600);print('msg',await B.text_content('#xMsg'))
    st=await B.evaluate("({mem:__MOCK.docs.get('members/uidB'),x:[...__MOCK.docs.keys()].filter(k=>k.startsWith('xfer')),v:JSON.parse(localStorage.getItem('ideabox.v1')||'[]').length,chio:localStorage.getItem('chiouden.gods.r01.v1')})")
    print('B before',vb0,'after',json.dumps(st,ensure_ascii=False))
    # 使ったコードはもう使えない
    cc,C,ec=await mk(b,'uidC',await B.evaluate("[...__MOCK.docs.entries()]"));await enter(C)
    r=await C.evaluate(f"IBS.xferTake('{code}')");print('reuse',r)
    print('errors',ea,eb,ec)
    await b.close()
if __name__=="__main__": asyncio.run(main())
