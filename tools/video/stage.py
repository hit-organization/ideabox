import os as _os
W=_os.environ.get('IB_VIDWORK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'work'))+'/'
_os.makedirs(W,exist_ok=True)
HERE=_os.path.dirname(_os.path.abspath(__file__))+'/'
import asyncio,sys,os,shutil,subprocess,socket,time
for _f in ('stage.html','google.css'):shutil.copy(HERE+_f,W+_f)
try:socket.create_connection(('127.0.0.1',8768),timeout=.3).close()
except Exception:
  subprocess.Popen([sys.executable,'-m','http.server','8768'],cwd=W,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
from playwright.async_api import async_playwright
async def ff(route):
  u=route.request.url.split('fontfiles.local/')[1].split('?')[0]
  await route.fulfill(path=_os.path.join(_os.environ.get('IB_FONTDIR',''),u),content_type='font/woff2',headers={'Access-Control-Allow-Origin':'*'})
async def main():
  mode=sys.argv[1]
  async with async_playwright() as p:
    b=await p.chromium.launch();ctx=await b.new_context(viewport={'width':1920,'height':1080})
    await ctx.route('**/fontfiles.local/**',ff)
    pg=await ctx.new_page();await pg.goto('http://localhost:8768/stage.html');await pg.evaluate('ready()')
    total=await pg.evaluate('TOTAL');print('total',round(total,2))
    if mode=='shots':
      for t in sys.argv[2:]:
        await pg.evaluate(f'render({t})');await pg.evaluate('ready()');await pg.screenshot(path=W+f'prev_{t}.jpg',type='jpeg',quality=90)
    else:
      od=W+'frames';os.makedirs(od,exist_ok=True)
      N=int(total*30)
      for k in range(N):
        await pg.evaluate(f'render({k/30})');await pg.evaluate('ready()')
        await pg.screenshot(path=f'{od}/{k:05d}.jpg',type='jpeg',quality=92)
      print('frames',N)
    await b.close()
asyncio.run(main())
