import os as _os
W=_os.environ.get('IB_VIDWORK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'work'))+'/'
_os.makedirs(W,exist_ok=True)
HERE=_os.path.dirname(_os.path.abspath(__file__))+'/'
# 実際のアプリを動かして、場面ごとにJPEGのコマ（時刻付き）を撮る
import asyncio,sys,json,base64,os,time
sys.path.insert(0,_os.path.join(HERE,'..','..','tests'))
import ibtest as xfertest
from playwright.async_api import async_playwright
OUT=W+'rec/'
T=1797480000000
def idea(i,g,t):return json.dumps({'id':'o'+str(i),'genre':g,'mode':'text','text':t,'ar':1.3,'date':'2026.12.16'},ensure_ascii=False)
IDEAS=[('ideal','部室の冷蔵庫の中身を、写真1枚で「誰の何がいつまで」か分かるようにする'),('trouble','バイトのシフト交代を頼むLINEが毎回気まずい。頼みやすい仕組みがほしい'),('trend','学食の新メニューを、学生の投票で決める日をつくる'),('news','市の補助金で、学生の小さな起業に数万円出してくれる制度があるらしい'),('other','忘れ物をしたら、家を出る前にスマホが教えてくれるタグ'),('ideal','夜中だけ開く、静かな自習カフェ')]
DOCS=[]
for i,(g,t) in enumerate(IDEAS):
  DOCS.append([f'ideas/o{i}',{'ij':idea(i,g,t),'genre':g,'by':f'u{i+2}','t':T-i*3600e3}])
REPS=[[{'by':'c:gear','text':'写真1枚ならすぐ作れそう。まず部室で試そう','t':T-50e5},{'by':'u7','text':'自分のプリンが毎回消えるの、これで解決する','t':T-30e5}],
 [{'by':'c:memo','text':'気まずさを減らすのが本体だね。定型文ボタンとかどうかな','t':T-80e5}],
 [{'by':'c:radio','text':'他大学で似た投票イベント、結構盛り上がってたよ','t':T-40e5},{'by':'u8','text':'カレーの日は絶対勝つ','t':T-20e5}]]
for i in range(3):
  DOCS.append([f'board/b{i}',{'key':f'o{i}','ij':idea(i,IDEAS[i][0],IDEAS[i][1]),'by':f'u{i+2}','t':T-i*7200e3,'rx':[{'like':5,'spark':3},{'same':6,'like':2},{'genius':2,'like':4,'spark':1}][i],'reps':REPS[i],'aiSeen':{}}])
SHOP="try{if(!localStorage.getItem('ideabox.shop'))localStorage.setItem('ideabox.shop',JSON.stringify({own:['th_xmas'],eq:{theme:'th_xmas'}}))}catch(e){}"
async def scene(b,name,url,prep,act,dur):
  c,pg,e=await xfertest.mk(b,'rec',DOCS)
  await c.add_init_script(SHOP)
  await xfertest.enter(pg);await pg.wait_for_timeout(2500)
  # 保管庫に紙を少し入れておく（引いた紙）
  if url: await pg.evaluate(f"location.hash='{url}'");await pg.wait_for_timeout(1500)
  if prep: await prep(pg)
  await pg.add_style_tag(content='#xx{}')
  cdp=await c.new_cdp_session(pg);frames=[];d=OUT+name;os.makedirs(d,exist_ok=True)
  for f in os.listdir(d): os.remove(d+'/'+f)
  def on(ev):
    frames.append((ev['metadata']['timestamp'],ev['data']));asyncio.ensure_future(cdp.send('Page.screencastFrameAck',{'sessionId':ev['sessionId']}))
  cdp.on('Page.screencastFrame',on)
  await cdp.send('Page.startScreencast',{'format':'jpeg','quality':92,'maxWidth':780,'maxHeight':1688,'everyNthFrame':1})
  t0=time.time()
  if act: await act(pg)
  rest=dur-(time.time()-t0)
  if rest>0: await pg.wait_for_timeout(int(rest*1000))
  await cdp.send('Page.stopScreencast')
  ts0=frames[0][0]
  for i,(ts,data) in enumerate(frames): open(f'{d}/{i:05d}.jpg','wb').write(base64.b64decode(data))
  json.dump([ts-ts0 for ts,_ in frames],open(f'{d}/ts.json','w'))
  print(name,'frames',len(frames),'span',round(frames[-1][0]-ts0,2),'errors',e)
  await c.close()
async def main():
  which=sys.argv[1:]
  async with async_playwright() as p:
    b=await p.chromium.launch()
    async def a_draw(pg):
      await pg.wait_for_timeout(600);await pg.click('#drawBtn')
    async def a_post(pg):
      await pg.wait_for_timeout(300);await pg.click('#postBtn');await pg.wait_for_timeout(700)
      await pg.type('#tarea','雨の日だけ光る傘立て',delay=80);await pg.wait_for_timeout(300);await pg.click('#pSend')
    async def a_club(pg):
      await pg.wait_for_timeout(700)
      for s in ['spark','genius']:
        try: await pg.click(f'#posts .post >> nth=0 >> [data-qs={s}]',timeout=1500)
        except Exception as ex: print('qs',ex)
        await pg.wait_for_timeout(600)
      await pg.mouse.wheel(0,380)
    async def p_lab(pg):
      # 紙を2枚持たせる
      await pg.evaluate("location.hash=''");await pg.wait_for_timeout(600)
      for i in range(2):
        await pg.click('#drawBtn');await pg.wait_for_timeout(2600);await pg.click('#rClose');await pg.wait_for_timeout(500)
      await pg.evaluate("location.hash='lab'");await pg.wait_for_timeout(1500)
    async def a_lab(pg):
      await pg.wait_for_timeout(400);await pg.click('#llamps [data-m=rand]');await pg.wait_for_timeout(500);await pg.click('#lever')
    async def p_mem(pg):
      await pg.click('#ctabs [data-t=m]');await pg.wait_for_timeout(1200)
    async def a_mem(pg):
      await pg.wait_for_timeout(1500);await pg.click('.mlist .mrow >> nth=0');await pg.wait_for_timeout(900)
      try: await pg.click('#msheet [data-k] >> nth=0',timeout=1500)
      except Exception as ex: print('talk',ex)
    async def a_arc(pg):
      await pg.wait_for_timeout(700);await pg.click('#anext');await pg.wait_for_timeout(1300);await pg.click('#aplay')
    async def a_link(pg):
      await pg.wait_for_timeout(500);await pg.evaluate("document.getElementById('xfOpen').click()");await pg.wait_for_timeout(1100);await pg.click('#lkMake')
    S={'draw':('',None,a_draw,9.5),'post':('',None,a_post,4.8),'club':('club',None,a_club,4.6),'lab':('lab',p_lab,a_lab,8.0),
       'mem':('club',p_mem,a_mem,5.2),'arc':('arcade',None,a_arc,8.6),'link':('vault',None,a_link,4.4)}
    for k in which:
      u,pr,ac,du=S[k];await scene(b,k,u,pr,ac,du)
    await b.close()
asyncio.run(main())
