# 下げた品物のメダル返し：正しい額／1回だけ／ガチャ品と無料品は対象外／買っていない人には出ない／別の端末と二重に返さない
import asyncio,json,ibtest
from playwright.async_api import async_playwright
SHOP={'own':['pl_cyan','cat_white','gl_obsidian','win_warm','pp_kraft','th_xmas'],'eq':{'plate':'pl_cyan'},'u':5}  # 50+40=90 が返る
MED={'n':40,'total':200,'u':5}
G="(()=>{const m=JSON.parse(localStorage['ideabox.medal']);return [m.n,m.total,m.rf||[]]})()"
CL="document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'))"
# 出勤ボーナスは n と total の両方が増えるので、差し引いて比べる
async def dev(b,uid,shop,med,docs=None,vp=(390,844)):
    c,pg,e=await ibtest.mk(b,uid,docs=docs,vp=vp,box=True)
    await c.add_init_script("if(!localStorage.getItem('t.set')){localStorage.setItem('t.set','1');localStorage.setItem('ideabox.shop',%s);localStorage.setItem('ideabox.medal',%s)}"%(json.dumps(json.dumps(shop)),json.dumps(json.dumps(med))))
    await ibtest.enter(pg);await pg.wait_for_timeout(1200);await pg.evaluate(CL);return c,pg,e
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();bad=[]
    c,A,e=await dev(b,'rfA',SHOP,MED)
    await A.wait_for_selector('.thpv .rfn',timeout=9000);await A.wait_for_timeout(400);await A.screenshot(path=ibtest.OUT+'/refund.png')
    base=await A.evaluate(G);print('A',base,await A.text_content('.thpb'))
    if (base[0]-40)-(base[1]-200)!=90 or sorted(base[2])!=['cat_white','pl_cyan']:bad.append(('額',base))
    await A.click('.thpv .xgo');await A.wait_for_timeout(5000)
    if await A.evaluate(G)!=base or await A.locator('.thpv').count():bad.append('2回目が出た')
    await A.evaluate("IBS.pvPush()");await A.wait_for_function("[...__MOCK.docs.entries()].some(([k,v])=>/_medal$/.test(k)&&JSON.stringify(v).includes('pl_cyan'))",timeout=20000);await A.wait_for_timeout(300)  # 返した記録が、あずけ先に届くまで待つ
    sh=await A.evaluate("JSON.parse(localStorage['ideabox.shop'])")
    if not set(SHOP['own'])<=set(sh['own']) or sh['eq'].get('plate')!='pl_cyan':bad.append(('記録が消えた',sh))
    docs=await A.evaluate("[...__MOCK.docs.entries()]")
    # 同じ人の別の端末（返す前の古い残高のまま）：同期のあとも1回分だけ
    c2,B,e2=await dev(b,'rfA',SHOP,MED,docs=docs)
    await B.wait_for_timeout(5500);g=await B.evaluate(G);print('B',g,'窓',await B.locator('.thpv').count())
    if g[0]!=base[0] or await B.locator('.thpv').count():bad.append(('二重',g))
    # 買っていない人
    c3,N,e3=await dev(b,'rfN',{'own':['pp_kraft','gl_obsidian'],'eq':{}},MED,vp=(1280,720))
    await N.wait_for_timeout(5000);g=await N.evaluate(G);print('N',g)
    if (g[0]-40)-(g[1]-200)!=0 or await N.locator('.thpv').count():bad.append(('関係ない人',g))
    print('errors',bad+e+e2+e3);await b.close()
asyncio.run(main())
