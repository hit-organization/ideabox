# 箱のホームの保管庫：いつも一覧。ディグ・一覧の切り替え・検索は無い。しぼりこみ・並び順・片づけ・ごみ箱は「…」から
import asyncio,json
from ibtest import *
from playwright.async_api import async_playwright
T=[('trouble','学食の席が昼にすぐ埋まる'),('ideal','空きコマに寝られる場所'),('trend','推しの色で部室を飾る')]
V=[{'id':f'i{i}','text':x,'mode':'text','genre':g,'t':1798000000000-i*9000000,'kind':'mine'} for i,(g,x) in enumerate(T)]
async def main():
  bad=[]
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for vp in ((390,844),(1280,720)):
      ctx,pg,errs=await mk(b,'v%d'%vp[0],vp=vp,box=True)
      await ctx.add_init_script("if(!localStorage.getItem('t.s')){localStorage.setItem('t.s','1');localStorage.setItem('ideabox.v1',%s);localStorage.setItem('ideabox.inbox','9999')}"%json.dumps(json.dumps(V)))
      await enter(pg);await pg.wait_for_timeout(900);await pg.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'));location.hash='vault'")
      await pg.wait_for_selector('#vout .mini');await pg.wait_for_timeout(1500)
      n=lambda:pg.locator('#vout .mini').count()
      def ok(c,m):
        if not c:bad.append((vp[0],m))
      async def menu(k):await pg.click('#vmore');await pg.wait_for_timeout(300);await pg.click(f'[data-m={k}]');await pg.wait_for_timeout(300)
      ok(await n()==3,'一覧に3枚')
      ok(await pg.locator('#vsw,#vqb,#vsrch,.dig').count()==0,'ディグと検索が無い')
      ok(await pg.locator('#vault .tools').is_hidden(),'道具の列は出さない')
      await pg.screenshot(path=f'out/vault_{vp[0]}.png')
      await menu('o');ok('推し' in await pg.locator('#vout .mini').first.inner_text(),'古い順');await pg.click('#vclr')
      await menu('g');await pg.click('#gsheet [data-g=trouble]');await pg.wait_for_timeout(200);ok(await n()==1,'ジャンル');await pg.click('#vclr');ok(await n()==3,'戻す')
      await menu('s');await pg.click('#vout .mini >> nth=0');await pg.click('#vbDel');await pg.wait_for_timeout(700);await pg.click('#vbEnd');ok(await n()==2,'片づけ')
      await menu('t');ok(await n()==1,'ごみ箱に1枚');await pg.click('#vclr');ok(await n()==2,'ごみ箱から戻る')
      await pg.click('#vout .mini >> nth=0');await pg.wait_for_timeout(700);ok(await pg.locator('#pview.on').count()==1,'紙が開く')
      ok(await pg.evaluate("document.querySelector('#vault .rbody').scrollWidth<=document.querySelector('#vault .rbody').clientWidth"),'横にはみ出さない')
      # 部室に貼った紙は、サーバーから読み直しても字が消えない
      await pg.click('#sShare');await pg.wait_for_timeout(1500);await pg.click('#pvBack');await pg.wait_for_timeout(400);await pg.evaluate("location.hash='club'");await pg.wait_for_timeout(2200)
      ok((await pg.locator('.post .mini .mt').first.inner_text()).strip() in [x[1] for x in T],'部室の紙の字')
      # 掲示板：並び順とジャンルは「…」。反応ボタンは一覧に出さず、開いた先で押せる。ステッカーは字に重ねない
      ok(await pg.locator('#club .qbar').first.is_hidden(),'一覧に反応ボタンを出さない')
      await pg.click('#cmore');await pg.wait_for_timeout(300);await pg.click('[data-m=o]');await pg.wait_for_timeout(300);ok('人気順' in await pg.locator('#ccount').inner_text(),'人気順');await pg.click('#cclr')
      await pg.click('#club .post .mini >> nth=0');await pg.wait_for_timeout(500);await pg.click('#stks .stkb >> nth=0');await pg.wait_for_timeout(1500)
      ok(await pg.evaluate("[...document.querySelectorAll('#csheet .slap')].every(s=>s.getBoundingClientRect().top>=(()=>{const r=document.createRange();r.selectNodeContents(document.querySelector('#csheet .tx'));return r.getBoundingClientRect().bottom})()-2)&&document.querySelectorAll('#csheet .slap').length>0"),'ステッカーが字に重ならない')
      bad+=errs;await ctx.close()
    await b.close()
  print('errors',bad)
asyncio.run(main())
