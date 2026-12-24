# 部品屋（箱のホーム）：見えない品物を売らない／掛け値が3品出る／ガチャでも出ない／買った記録は残る
import asyncio,ibtest
from playwright.async_api import async_playwright
OFF=('pl_','gl_','win_','emb_','cat_','col')
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();errors=[]
    c,pg,e=await ibtest.mk(b,'ushop',vp=(390,844),box=True)
    await c.add_init_script("if(!localStorage.getItem('ideabox.shop'))localStorage.setItem('ideabox.shop',JSON.stringify({own:['pl_cyan','cat_white'],eq:{plate:'pl_cyan'}}))")
    await ibtest.enter(pg);await pg.wait_for_timeout(1000)
    await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'));openShop();document.querySelector('.shmc').click()");await pg.wait_for_timeout(1300)
    tabs=await pg.evaluate("[...document.querySelectorAll('.shtab')].map(t=>t.dataset.tab)");print('tabs',tabs)
    if set(tabs)&{'plate','glass','win','emb','masc','cat'} or len(tabs)!=9:errors.append(tabs)
    deal=await pg.evaluate("[...document.querySelectorAll('.shbody [data-id]')].map(t=>t.dataset.id)");print('deal',deal)
    if len(deal)!=3 or any(d.startswith(OFF) for d in deal):errors.append(deal)
    await pg.screenshot(path=ibtest.OUT+'/shop_deal.png')
    for t in tabs:
        await pg.evaluate("t=>document.querySelector('.shtab[data-tab='+t+']').click()",t);await pg.wait_for_timeout(250)
        bad=await pg.evaluate("[...document.querySelectorAll('.shbody img')].filter(i=>i.complete&&!i.naturalWidth).map(i=>i.src)")
        if bad:errors.append((t,bad))
        await pg.screenshot(path=ibtest.OUT+f'/shop_{t}.png')
    # ガチャを全部出るまで引く
    n=await pg.evaluate("""()=>{const K=Object.keys(localStorage).find(k=>{try{return 'n' in JSON.parse(localStorage[k])&&'day' in JSON.parse(localStorage[k])}catch(e){return false}});window.__K=K;const M=JSON.parse(localStorage[K]);M.tickets=99;localStorage[K]=JSON.stringify(M);
      document.querySelector('.shtab[data-tab=gacha]').click();for(let i=0;i<99;i++){const g=document.querySelector('.shgacha');if(!g||g.disabled)break;g.click()}return JSON.parse(localStorage['ideabox.shop'])}""")
    FREE={'pl_std','gl_std','win_warm','emb_none','cat_black','col_none'} # はじめから全員が持っている
    new=[x for x in n['own'] if x.startswith(OFF) and x not in FREE];print('gacha',len(n['own']),new)
    if sorted(new)!=['cat_white','pl_cyan'] or n['eq'].get('plate')!='pl_cyan' or len(n['own'])<15:errors.append(n)
    print('errors',errors+e);await b.close()
asyncio.run(main())
