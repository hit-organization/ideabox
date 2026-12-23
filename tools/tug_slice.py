# 知王伝「神との綱引き」：チャッピーが描いた連番の絵（2×2の4コマ）を、ゲームで使える帯に切り分ける
#
# 使い方：
#   1) 届いた絵を tools/tug_raw/{神の番号2けた}_{状態}.png（.webp も可）に置く（例：01_pull.png）。AI部員は gear_pull.png など
#      神の番号：00ゼウス 01ポセイドン 02ハデス 03アテナ 04オーディン 05トール 06ロキ
#               07アマテラス 08スサノオ 09ツクヨミ 10アヌビス 11ラー
#      状態：pull push strain yanked heave special down gloat（意味は docs/tug_prompts.md）
#   2) python3 tools/tug_slice.py 01        （その神の絵を全部まとめて処理）
#   3) games/chioden/tug/01_pull.webp などと tug.json ができる。ゲームは tug.json を見て勝手に使う
#
# やること：背景が透明でなければ抜く → 4コマに分ける → 足の位置をそろえる → 大きさを神ごとにそろえる
#          → 綱の端（一番左）の位置をコマごとに記録（ゲームの綱をそこにつなぐ）
import sys,os,json,glob,time
import numpy as np
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW=os.path.join(ROOT,'tools','tug_raw');OUT=os.path.join(ROOT,'games','chioden','tug')
STATES=['pull','push','strain','yanked','heave','special','down','gloat']
CREW=['gear','memo','radio']               # AI部員（プレイヤー側。右を向き、綱は右へ）
CREW_STATES=['pull','yank','slip','win','lose']
CHAR_H=520   # 「pull」の神の背の高さ（px）。表示は最大 280px×2倍 なので足りる
PAD=12

def unbg(im):
  a=np.asarray(im.convert('RGBA')).astype(np.float32)
  if (a[...,3]<250).mean()>.05:return a           # もう透明
  rgb=a[...,:3];h,w=rgb.shape[:2]
  edge=np.concatenate([rgb[0],rgb[-1],rgb[:,0],rgb[:,-1]])
  bg=np.median(edge,axis=0);d=np.sqrt(((rgb-bg)**2).sum(-1))
  a[...,3]=np.clip((d-30)/30,0,1)*255;return a

def cells(a,grid):
  c,r=grid;h,w=a.shape[:2];out=[]
  for j in range(r):
    for i in range(c):out.append(a[j*h//r:(j+1)*h//r,i*w//c:(i+1)*w//c])
  return out

def trim_rope(f,stub=.10):
  """絵に描かれた綱を、手の少し先まで短くする（長い綱はゲームの綱で描く）"""
  al=f[...,3]>60;cols=al.sum(0);xs=np.where(cols>1)[0]
  if len(xs)==0:return f
  left=xs[0];th=max(2,np.median(cols[left:left+12]))
  body=np.where(cols>th*2.2)[0];body=body[body>left]
  if len(body)==0:return f
  rows=np.where(al.sum(1)>3)[0];hgt=rows[-1]-rows[0]
  cut=int(body[0]-hgt*stub)
  if cut>left:f=f.copy();f[:,:cut,3]=0
  return f

def measure(f):
  al=f[...,3]>60;rows=al.sum(1);cols=al.sum(0)
  ys=np.where(rows>3)[0];xs=np.where(cols>1)[0]
  if len(ys)==0:raise SystemExit('空のコマがあります')
  top,bot=ys[0],ys[-1];left,right=xs[0],xs[-1]
  band=al[max(top,bot-int((bot-top)*.12)):bot+1]
  yy,xx=np.nonzero(band);ax=xx.mean() if len(xx) else (left+right)/2
  cy,_=np.nonzero(al[:,left:left+8]);ry=cy.mean() if len(cy) else (top+bot)/2
  return dict(top=top,bot=bot,left=left,right=right,ax=ax,rope=(left,ry))

def find(gid,s):
  for ext in ('png','webp'):
    p=os.path.join(RAW,f'{gid}_{s}.{ext}')
    if os.path.exists(p):return p

GROWS,GCOLS=72,24      # 神はドット絵にする：1コマの高さ72ドット・全コマ共通の24色（2026-12-23 依頼者が選んだ見た目）
OL=(26,18,16,255)

def pixelize(strips,W,H):
  """神の全コマを、本物のドット絵（高さ GROWS ドット・共通 GCOLS 色・1ドットのふちどり）にして、8倍で返す"""
  w=max(1,round(W*GROWS/H));sm={}
  for s,(st,n) in strips.items():sm[s]=[st.crop((i*W,0,(i+1)*W,H)).resize((w,GROWS),Image.LANCZOS) for i in range(n)]
  allf=[f for v in sm.values() for f in v];ref=Image.new('RGB',(w*len(allf),GROWS))
  for i,f in enumerate(allf):ref.paste(f.convert('RGB'),(i*w,0))
  pal=ref.quantize(colors=GCOLS,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
  out={}
  for s,v in sm.items():
    fs=[]
    for f in v:
      a=np.asarray(f);q=np.asarray(f.convert('RGB').quantize(palette=pal,dither=Image.Dither.NONE).convert('RGB'))
      al=a[...,3]>120;o=np.zeros((GROWS,w,4),np.uint8);o[al,:3]=q[al];o[al,3]=255
      sol=np.zeros_like(al);sol[1:]|=al[:-1];sol[:-1]|=al[1:];sol[:,1:]|=al[:,:-1];sol[:,:-1]|=al[:,1:]
      o[sol&~al]=OL;fs.append(o)
    out[s]=Image.fromarray(np.concatenate(fs,1)).resize((w*8*len(fs),GROWS*8),Image.NEAREST)
  return out,w*8,GROWS*8

def main(gid,grid=(2,2)):
  crew=gid in CREW
  files={s:find(gid,s) for s in (CREW_STATES if crew else STATES)}
  files={s:p for s,p in files.items() if p}
  if 'pull' not in files:raise SystemExit(f'{gid}_pull.png がありません（最低限 pull は必要）')
  fr={s:[trim_rope(x[:,::-1].copy() if crew else x) for x in cells(unbg(Image.open(p)),grid)] for s,p in files.items()}
  if crew:CH=CHAR_H*.42                     # 部員は神より小さい
  else:CH=CHAR_H
  ms={s:[measure(f) for f in v] for s,v in fr.items()}
  sc=CH/np.median([m['bot']-m['top'] for m in ms['pull']])
  L=max(m['ax']-m['left'] for v in ms.values() for m in v)*sc
  Rr=max(m['right']-m['ax'] for v in ms.values() for m in v)*sc
  U=max(m['bot']-m['top'] for v in ms.values() for m in v)*sc
  W=int(L+Rr+PAD*2);H=int(U+PAD);AX=L+PAD
  os.makedirs(OUT,exist_ok=True);meta={'id':gid,'w':W,'h':H,'ax':round((W-AX)/W if crew else AX/W,4),'v':int(time.time()),'s':{}}
  strips={}
  for s,v in fr.items():
    strip=Image.new('RGBA',(W*len(v),H),(0,0,0,0));rope=[]
    for i,(f,m) in enumerate(zip(v,ms[s])):
      im=Image.fromarray(f.astype(np.uint8),'RGBA');im=im.resize((max(1,int(im.width*sc)),max(1,int(im.height*sc))),Image.LANCZOS)
      ox=int(AX-m['ax']*sc);oy=int(H-m['bot']*sc)-1
      tile=Image.new('RGBA',(W,H),(0,0,0,0));tile.alpha_composite(im,(ox,oy)) if ox>=0 and oy>=0 else tile.paste(im,(ox,oy),im)
      rx=(m['rope'][0]*sc+ox)/W
      if crew:tile=tile.transpose(Image.FLIP_LEFT_RIGHT);rx=1-rx
      strip.paste(tile,(i*W,0))
      rope.append([round(rx,4),round((m['rope'][1]*sc+oy)/H,4)])
    strips[s]=(strip,len(v))
    meta['s'][s]={'n':len(v),'rope':rope};print(s,len(v),'コマ',W,'x',H)
  if crew:
    for s,(st,n) in strips.items():st.save(os.path.join(OUT,f'{gid}_{s}.webp'),quality=90,method=6)
  else:
    px,meta['w'],meta['h']=pixelize(strips,W,H);meta['rows']=GROWS
    for s,st in px.items():st.save(os.path.join(OUT,f'{gid}_{s}.webp'),lossless=True)
  jp=os.path.join(OUT,'tug.json');j=json.load(open(jp)) if os.path.exists(jp) else {}
  key=gid if crew else str(int(gid));old=j.get(key,{})
  for k in ('stage','head'):                 # 舞台・頭の位置は取りこみ直しても残す
    if k in old:meta[k]=old[k]
  if not crew and 'head' not in meta:        # 頭の位置（マンガの記号を出す所）を、1コマ目から目安で決める
    f0=np.asarray(px['pull'].crop((0,0,meta['w'],meta['h'])))[...,3]>0;wid=f0.sum(1);mx=wid.max()
    best=None                               # 上のほう（高さの12〜35%）で、いちばん幅の広いかたまり＝頭と髪（槍などの細い棒はよける）
    for y in range(int(meta['h']*.12),int(meta['h']*.35)):
      xs=np.where(f0[y])[0]
      if len(xs)==0:continue
      r=max(np.split(xs,np.where(np.diff(xs)>1)[0]+1),key=len)
      if best is None or len(r)>best[0]:best=(len(r),y,float(r.mean()))
    if best:meta['head']=[round(best[2]/meta['w'],3),round((best[1]-meta['h']*.06)/meta['h'],3)]
  j[key]=meta;json.dump(j,open(jp,'w'),ensure_ascii=False,indent=1)
  print('tug.json に登録：神',gid,'状態',list(meta['s']))

if __name__=='__main__':
  if len(sys.argv)<2:raise SystemExit(__doc__ or '使い方：python3 tools/tug_slice.py 01 [列x行 例 2x2]')
  g=sys.argv[1] if sys.argv[1] in CREW else sys.argv[1].zfill(2);grid=tuple(int(x) for x in sys.argv[2].split('x')) if len(sys.argv)>2 else (2,2)
  main(g,grid)
