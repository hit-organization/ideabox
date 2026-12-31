# IDEA BOX の自動テスト共通部品
# 本物のFirebaseの代わりに tests/mock/ の偽物を使い、ブラウザ(Playwright/Chromium)で実際にアプリを動かす。
# 偽物の合言葉は 'test-aikotoba'、管理者の合言葉は 'kanri'（本物とは無関係）。
import asyncio,json,os,socket,subprocess,sys,time
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE)
PORT=int(os.environ.get('IB_PORT','8765'));U=f'http://localhost:{PORT}/index.html'
MOCK=os.path.join(HERE,'mock')+'/'
OUT=os.path.join(HERE,'out');os.makedirs(OUT,exist_ok=True)
WORD='test-aikotoba'
# フォント：手元に @fontsource があれば使う（なくても動く。見た目だけ変わる）
FONTDIR=os.environ.get('IB_FONTDIR','')
CSSF=os.environ.get('IB_FONTCSS',os.path.join(HERE,'fonts.css'))
def serve():
  s=socket.socket()
  try:
    s.connect(('127.0.0.1',PORT));s.close();return
  except Exception:pass
  subprocess.Popen([sys.executable,'-m','http.server',str(PORT)],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  for _ in range(40):
    try:
      socket.create_connection(('127.0.0.1',PORT),timeout=.2).close();return
    except Exception:time.sleep(.1)
serve()
async def mk(b,uid,docs=None,vp=(390,844),box=False,guide=False):
  ctx=await b.new_context(viewport={'width':vp[0],'height':vp[1]},device_scale_factor=2)
  async def route_fb(route):
    await route.fulfill(path=MOCK+route.request.url.split('/')[-1].split('?')[0],content_type='text/javascript')
  await ctx.route('https://www.gstatic.com/firebasejs/**',route_fb)
  css=open(CSSF,encoding='utf-8').read() if CSSF and os.path.exists(CSSF) else ''
  await ctx.route('https://fonts.googleapis.com/**',lambda r:r.fulfill(body=css,content_type='text/css',headers={'Access-Control-Allow-Origin':'*'}))
  await ctx.route('https://fonts.gstatic.com/**',lambda r:r.abort())
  if FONTDIR:
    async def ff(route):
      u=route.request.url.split('fontfiles.local/')[1].split('?')[0]
      await route.fulfill(path=os.path.join(FONTDIR,u),content_type='font/woff2',headers={'Access-Control-Allow-Origin':'*'})
    await ctx.route('**/fontfiles.local/**',ff)
  await ctx.route('**/config.js',lambda r:r.fulfill(body="window.IB_FB={apiKey:'test',projectId:'test'};",content_type='text/javascript'))
  init=f"window.__UID={json.dumps(uid)};"
  # ふだんのテストは昔の機械の画面のボタンを直接押す。箱のホームは test_boxhome.py で確かめる
  if not box: init+="try{localStorage.setItem('ideabox.machine','1')}catch(e){};"
  # はじめての案内は test_guide.py で確かめる。ほかのテストでは、もう見た人として始める
  if not guide: init+="try{localStorage.setItem('ideabox.guide','done')}catch(e){};"
  # IB_NOPHRASE=1 で、iPhone のように phrase.js が働く側で全部のテストを回せる
  if os.environ.get('IB_NOPHRASE'): init+='window.__noPhrase=1;'
  if docs: init+=f"window.__MOCK={{docs:new Map({json.dumps(docs)}),ls:[],writes:0}};"
  await ctx.add_init_script(init)
  pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.on('console',lambda m:errs.append(m.text) if m.type=='error' and 'font' not in m.text and 'gstatic' not in m.text and 'Failed to load resource' not in m.text else None)
  return ctx,pg,errs
async def enter(pg,url=None):
  await pg.goto(url or U);await pg.wait_for_timeout(1200)
  if await pg.locator('.gate input').count():
    await pg.fill('.gate input',WORD);await pg.click('.gate button');await pg.wait_for_timeout(1600)
