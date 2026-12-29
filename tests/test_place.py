# はじめる場所の案内（iPhoneのSafari・LINEの中・アプリ）と、みんなで使う端末の「使い終わる」。端末をつないだとき、貯めたメダルが少ないほうで上書きされない
import asyncio,json
from ibtest import *
from playwright.async_api import async_playwright
IP='Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1'
UA=lambda u:"Object.defineProperty(navigator,'userAgent',{get:()=>%s});"%json.dumps(u)
FIT="(()=>{const g=document.querySelector('.gate'),b=g.querySelector('.gbox').getBoundingClientRect();return [g.scrollWidth<=innerWidth,b.top,b.bottom,innerHeight,[...g.querySelectorAll('button')].every(x=>x.getBoundingClientRect().height>=44)]})()"
async def way(b,n,ua,vp,h,extra=''):
  c,pg,e=await mk(b,'u1',vp=vp,box=True);await c.add_init_script(UA(ua)+extra);await pg.goto(U);await pg.wait_for_selector('.gate');await pg.wait_for_timeout(700);t=await pg.inner_text('.gate');assert h in t,(n,t);assert not n.startswith('ios') or '表示を増やす' in t;await pg.screenshot(path=f'{OUT}/place_{n}.png');f=await pg.evaluate(FIT);assert f[0] and f[4] and f[1]>=0 and f[2]<=f[3],(n,f)
  if '.sub' and await pg.locator('.gate.way').count():
    assert not await pg.locator('.gate input').count();await pg.click('.gate .sub');await pg.wait_for_selector('.gate input');assert not await pg.locator('.gate .shr').count()
    await pg.fill('.gate input',WORD);await pg.click('.gate button');await pg.wait_for_function('IBS.on',timeout=15000)
  print(n,'errors',e);assert not e;await c.close()
docs="JSON.stringify([...__MOCK.docs.entries()])"
async def shared(b,vp,n):
  now=1000;D=[['members/a',{'t':1}],['people/a',{'uids':['a']}],['pv/a/i/k1',{'ij':json.dumps({'id':'k1','genre':'trouble','mode':'text','text':'スマホの紙','kind':'mine','t':5}),'u':now}],['pv/a/i/_medal',{'ij':json.dumps({'n':500,'total':900}),'u':now}],['pv/a/i/_shop',{'ij':json.dumps({'own':['ink_std','x1'],'eq':{}}),'u':now}],['xlink/AAAA-BBBB',{'pid':'a','by':'a','exp':9e15}]]
  c,pg,e=await mk(b,'pc1',vp=vp,box=True);await c.add_init_script("if(!sessionStorage.dk)sessionStorage.dk=%s;window.__MOCK={docs:new Map(JSON.parse(sessionStorage.dk)),ls:[],writes:0};if(sessionStorage.nu)window.__UID=sessionStorage.nu;addEventListener('pagehide',()=>{if(window.__OUT)sessionStorage.nu='pc_next';sessionStorage.dk=%s})"%(json.dumps(json.dumps(D)),docs))
  await pg.goto(U);await pg.wait_for_selector('.gate .shr');assert not await pg.locator('.shp').is_visible();await pg.click('.shr');assert await pg.locator('.shp').is_visible();await pg.wait_for_timeout(300);await pg.screenshot(path=f'{OUT}/place_shared_{n}.png')
  await pg.fill('.gate input',WORD);await pg.click('.gate button');await pg.wait_for_function('IBS.on',timeout=15000);await pg.wait_for_timeout(2500);assert await pg.locator('#shEnd').is_visible();await pg.screenshot(path=f'{OUT}/place_home_{n}.png')
  await pg.evaluate("localStorage.setItem('other.app','x');medalAdd(5)");await pg.wait_for_timeout(1800);assert await pg.evaluate("JSON.parse(localStorage['ideabox.medal']).total")<100
  # つないでいないときは、消える物を伝える。やめたら何も起きない
  await pg.click('#shEnd');await pg.wait_for_timeout(400);assert '戻せません' in await pg.inner_text('#ask');await pg.screenshot(path=f'{OUT}/place_ask_{n}.png');await pg.click('#askN');assert await pg.evaluate("localStorage['ib.member']")=='1'
  r=await pg.evaluate("IBS.linkTake('AAAABBBB')");assert r=={'ok':True};await pg.reload();await pg.wait_for_function('IBS.on&&IBS.pvReady',timeout=15000);await pg.wait_for_timeout(2500)
  m=await pg.evaluate("({m:JSON.parse(localStorage['ideabox.medal']),s:JSON.parse(localStorage['ideabox.shop']),v:JSON.parse(localStorage['ideabox.v1']).map(x=>x.text),r:JSON.parse(__MOCK.docs.get('pv/a/i/_medal').ij),pid:IBS.pid})");assert m['pid']=='a' and m['m']['total']>=900 and m['m']['n']>=500 and m['r']['total']>=900 and 'x1' in m['s']['own'] and m['v']==['スマホの紙'],m
  # しばらくさわらないと聞く。続きならそのまま
  await pg.evaluate("localStorage.setItem('ib.act',Date.now()-31*6e4);document.dispatchEvent(new Event('visibilitychange'))");await pg.wait_for_timeout(400);assert '前の人' in await pg.inner_text('#ask');await pg.click('#askN');await pg.wait_for_timeout(200)
  await pg.click('#shEnd');await pg.wait_for_timeout(400);assert 'つないだ端末に残ります' in await pg.inner_text('#ask');await pg.click('#askY');await pg.wait_for_selector('.gate input',timeout=15000);await pg.wait_for_timeout(2500)
  k=await pg.evaluate("({l:Object.keys(localStorage).sort(),pv:JSON.parse(sessionStorage.dk).filter(x=>x[0].startsWith('pv/a/')).map(x=>[x[0],!!x[1].del])})");assert 'other.app' in k['l'] and 'ib.shared' in k['l'] and not [x for x in k['l'] if x in('ideabox.pvh','ib.member','ideabox.stamp')] and not await pg.evaluate("JSON.parse(localStorage['ideabox.v1']||'[]').length") and await pg.evaluate("(JSON.parse(localStorage['ideabox.medal']||'{}').total||0)<100"),k
  assert ['pv/a/i/k1',False] in k['pv'],k # つないだスマホの保管庫は消えない
  assert await pg.get_attribute('.shr','aria-pressed')=='true';print('shared',n,'errors',e);assert not e;await c.close()
async def poor(b):
  # 逆：新しくつなぐ端末のほうが多く貯めていたら、そちらが残る
  D=[['members/a',{'t':1}],['people/a',{'uids':['a']}],['pv/a/i/_medal',{'ij':json.dumps({'n':10,'total':40}),'u':9e14}],['xlink/AAAA-BBBB',{'pid':'a','by':'a','exp':9e15}],['members/pc2',{'t':1}]]
  c,pg,e=await mk(b,'pc2',D,box=True);await c.add_init_script("if(!localStorage['ideabox.medal'])localStorage.setItem('ideabox.medal',JSON.stringify({n:300,total:700,u:5}))");await pg.goto(U);await pg.wait_for_function('IBS.on',timeout=15000);await pg.wait_for_timeout(1500);assert not await pg.locator('#shEnd').is_visible();await pg.evaluate("IBS.linkTake('AAAABBBB')");x=json.loads(await pg.evaluate("__MOCK.docs.get('pv/a/i/_medal').ij"));assert x['total']>=700,x;print('poor errors',e);assert not e;await c.close()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();await asyncio.gather(way(b,'ios',IP,(390,844),'ホーム画面に追加'),way(b,'ios_se',IP,(320,568),'ホーム画面に追加'),way(b,'line',IP.replace('Safari/604.1','Safari Line/14.1'),(390,844),'ブラウザで開く'));await asyncio.gather(way(b,'app',IP,(390,844),'端末をつなぐ',"Object.defineProperty(navigator,'standalone',{get:()=>true});"),shared(b,(1280,720),'pc'),poor(b));await b.close()
asyncio.run(main())
