# 知王伝の奥の画面（神を選ぶ・図鑑・博物館など）で使う神の絵を、綱引きのドット絵から切り出す。
#   tug/h_番号.webp … 胸から上（舞台の色の上に置いた正方形）   tug/b_番号.webp … 立ち姿（1コマ・まわりを切る）
# 使い方： python3 tools/chio_bust.py   （tug.json の head＝頭の位置を使う）
import json,os
import numpy as np
from PIL import Image
T=os.path.join(os.path.dirname(__file__),'..','games','chioden','tug')
J=json.load(open(os.path.join(T,'tug.json')));N=34
# 頭の位置の手直し（右へ・下へ、ドット数）
FIX={}
for g in range(12):
  t=J[str(g)];a=Image.open(os.path.join(T,f"{t['id']}_pull.webp")).convert('RGBA');w=a.width//4;f=a.crop((0,0,w,a.height))
  b=f.getbbox();body=f.crop(b);body.save(os.path.join(T,f'b_{g:02}.webp'),lossless=True)
  hx=t['head'][0]*w;m=np.array(f)[...,3]>0;dx,dy=FIX.get(g,(0,0))
  cols=slice(max(0,int(hx)-7),int(hx)+7);top=int(np.argmax(m[:,cols].any(1)))
  x=int(round(hx-N/2))+dx;y=max(top-3,0)+dy
  st=Image.open(os.path.join(T,f'stage_{g:02}_n.webp')).convert('RGB');s=min(st.size);bg=st.crop(((st.width-s)//2,int((st.height-s)*.3),(st.width+s)//2,int((st.height-s)*.3)+s)).resize((N,N),Image.BOX).convert('RGBA')
  bg=Image.blend(bg,Image.new('RGBA',(N,N),(8,9,14,255)),.35)
  c=Image.new('RGBA',(N,N));c.paste(f.crop((x,y,x+N,y+N)),(0,0));bg.alpha_composite(c)
  bg.convert('RGB').save(os.path.join(T,f'h_{g:02}.webp'),lossless=True)
