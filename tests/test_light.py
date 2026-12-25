# 軽さ：星空の会場で、昔の見た目の絵と字を読みこまない。知王伝は、絵と音のファイルが全部あり、最初に全部は読まない
import asyncio,os,re
from ibtest import *
from playwright.async_api import async_playwright
OLD=re.compile(r'/img/(craft/|hp_|box/(top|front)|(lab|vault|arcade|club|home|home_room)_[vh]\.webp|chio_screen|scr_|lab_dev|shop_merchant)|Dela\+Gothic|Zen\+Kaku')
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    c,pg,er=await mk(b,'u1',[['members/u1',{'t':1}]],box=True);L=[];bad=[]
    pg.on('request',lambda r:L.append(r.url));pg.on('response',lambda r:bad.append(r.url) if r.status>=400 and 'localhost' in r.url else None)
    await enter(pg);await pg.wait_for_timeout(3500)
    ng=[u.split('/')[-1] for u in L if OLD.search(u) and 'pap_s' not in u];assert not ng,ng
    assert any('Shippori' in u for u in L)
    for h in ('lab','vault','arcade'):
      await pg.evaluate("h=>location.hash=h",h);await pg.wait_for_timeout(1500)
    ng=[u for u in L if re.search(r'(lab|vault|arcade)_[vh]\.webp|chio_screen|scr_',u)];assert not ng,ng
    assert not bad and not er,(bad,er);await c.close()
    # 知王伝：ファイルがそろっている・最初に読むのは一部だけ・音が鳴らせる・2回目も絵が出る
    D=os.path.join(ROOT,'games/chioden');s=open(D+'/index.html',encoding='utf-8').read();F=set(re.findall(r'a/[0-9a-f]{12}\.\w+',s))
    assert len(F)>600 and all(os.path.exists(f'{D}/{f}') for f in F) and len(s)<5e6
    c=await b.new_context(viewport={'width':390,'height':844});pg=await c.new_page();n=[];E=[];pg.on('response',lambda r:n.append(r.url) if '/chioden/a/' in r.url else None);pg.on('pageerror',lambda e:E.append(str(e)))
    await pg.goto(U);await pg.wait_for_function("navigator.serviceWorker.ready.then(()=>true)")
    for k in range(2):
      await pg.goto(U.replace('index.html','games/chioden/index.html'));await pg.wait_for_selector('.nx-go',timeout=30000);await pg.wait_for_timeout(2500)
      assert not await pg.evaluate("[...document.images].filter(i=>i.complete&&!i.naturalWidth&&i.getAttribute('src')).length")
    assert len(set(n))<250 and not [u for u in n if re.search(r'(wav|mp4)$',u)],len(set(n))
    assert await pg.evaluate("(async()=>{for(const id of Object.keys(AUDIO6).slice(0,6))await sound6.load(id);return 1})()")==1
    print('errors',E);assert not E;await b.close()
asyncio.run(main())
