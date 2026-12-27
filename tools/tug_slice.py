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
import tug_color as TC
from PIL import Image,ImageEnhance,ImageFilter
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

def drop_edge(f):
  """となりのコマの綱が右はしに少しはみ出していたら消す（体から離れた小さなかたまりだけ）"""
  xs=np.where((f[...,3]>60).any(0))[0]
  if len(xs):
    g=np.split(xs,np.where(np.diff(xs)>3)[0]+1)
    if len(g)>1 and g[-1][-1]>=f.shape[1]-4 and len(g[-1])<f.shape[1]*.05:f[:,g[-1][0]-2:,3]=0
  return f

def cells(a,grid):
  c,r=grid;h,w=a.shape[:2];out=[]
  for j in range(r):
    for i in range(c):out.append(drop_edge(a[j*h//r:(j+1)*h//r,i*w//c:(i+1)*w//c].copy()))
  return out

def ropeband(f):
  """左はしの綱の、高さと太さ。衣や足が綱より左に出ていても数えないように、左はしの数列だけで決める"""
  al=f[...,3]>60;left=np.where(al.sum(0)>1)[0][0]
  ys=np.nonzero(al[:,left:left+8])[0]
  u=np.unique(ys);g=np.split(u,np.where(np.diff(u)>2)[0]+1)          # 衣のすそが同じ所まで出ていたら、いちばん左の列にある方を綱とみる
  if len(g)>1:
    y0=np.where(al[:,left])[0].mean();k=min(g,key=lambda q:abs(q.mean()-y0));ys=ys[(ys>=k[0])&(ys<=k[-1])]
  return left,float(ys.mean()),max(4,float(np.median(al[:,left:left+12].sum(0))))

def trim_rope(f,stub=.012):
  """絵に描かれた綱を、手のすぐ先で切る（長く残すと、体が傾いたときにゲームの綱とずれて見える）。綱の高さのまわりだけを見る"""
  al=f[...,3]>60
  if not al.any():raise SystemExit('空のコマがあります')
  left,ry,th=ropeband(f);y0,y1=int(max(0,ry-th*3)),int(ry+th*3)
  band=al[y0:y1].sum(0);body=np.where(band>th*1.9)[0];body=body[body>left]
  if len(body)==0:return f,(left,ry)
  rows=np.where(al.sum(1)>3)[0];cut=int(max(left,body[0]-(rows[-1]-rows[0])*stub));f=f.copy()
  r0,r1=int(max(0,ry-th*1.1)),int(ry+th*1.1);f[r0:r1,:cut,3]=0;return f,(cut,ry)

def measure(fr):
  f,rope=fr;al=f[...,3]>60;rows=al.sum(1);cols=al.sum(0)
  ys=np.where(rows>3)[0];xs=np.where(cols>1)[0]
  top,bot=ys[0],ys[-1];left,right=xs[0],xs[-1]
  band=al[max(top,bot-int((bot-top)*.12)):bot+1]
  yy,xx=np.nonzero(band);ax=xx.mean() if len(xx) else (left+right)/2
  return dict(top=top,bot=bot,left=left,right=right,ax=ax,rope=rope)

def find(gid,s):
  for ext in ('png','webp'):
    p=os.path.join(RAW,f'{gid}_{s}.{ext}')
    if os.path.exists(p):return p

GROWS,GCOLS=72,32      # 神はドット絵にする：1コマの高さ72ドット・全コマ共通の32色（2026-12-23 依頼者が選んだ見た目）
OL=(26,18,16,255)
SHARP=(45,1.1)             # くっきりさせる強さと、鮮やかさ
SOFT={'11':(20,1.0),'03':(20,1.0)}       # 肌と金の飾りの色が近い神は弱めにする（強いと混ざって見える）

def small(im,w):
  """透明な所の色がふちに混ざらないように縮め、くすむ分だけ、はっきりと鮮やかにする"""
  a=np.asarray(im).astype(np.float32);k=a[...,3:]/255
  ch=[np.asarray(Image.fromarray(c).resize((w,GROWS),Image.BOX)) for c in (*np.moveaxis(a[...,:3]*k,-1,0),k[...,0])]
  al=ch[3];rgb=np.stack(ch[:3],-1)/np.maximum(al,.01)[...,None]
  o=Image.fromarray(np.dstack([rgb.clip(0,255),al*255]).astype(np.uint8),'RGBA');r=o.convert('RGB')
  r=ImageEnhance.Color(r.filter(ImageFilter.UnsharpMask(1,SHARP[0],0))).enhance(SHARP[1]);r.putalpha(o.getchannel('A'));return r

# 縮めると消える目などを、手で打つ（帯の左上からのドットの位置 x,y と色）。絵を取りこみ直したら、位置を見直す
EYE=(38,20,26);BROW=(110,62,40);LASH=(74,30,28);GLOW=(255,232,96);K=(16,8,20);W=(255,250,246)
DOTS={'03':{'pull':[(30,18,EYE),(31,17,BROW),(23,19,EYE),(25,19,EYE), (85,16,EYE),(86,15,BROW),(79,18,EYE),(81,18,EYE),
                    (146,20,EYE),(147,19,BROW),(139,22,EYE),(141,22,EYE), (197,18,EYE),(198,17,BROW),(191,20,EYE),(193,20,EYE)]},
      '10':{'pull':[(27,14,GLOW),(83,11,GLOW),(131,19,GLOW),(191,11,GLOW)]},      # アヌビスの光る目
      # アマテラスは目を閉じている（まつげの線2ドット）
      '07':{'pull':[(28,14,LASH),(29,14,LASH), (75,15,LASH),(76,15,LASH), (128,13,LASH),(129,13,LASH), (175,15,LASH),(176,15,LASH)]},
      '09':{'pull':[(28,8,K),(29,8,K), (76,8,K),(77,8,K), (123,9,K),(124,9,K), (171,8,K),(172,8,K)]},
      # ロキは横目で後ろを見て笑う（黒目が左・白目が右）
      '06':{'pull':[(26,11,BROW),(27,11,BROW),(28,11,BROW),(27,12,K),(28,12,W), (81,11,BROW),(82,11,BROW),(83,11,BROW),(82,12,K),(83,12,W), (137,10,BROW),(138,10,BROW),(139,10,BROW),(138,11,K),(139,11,W), (191,11,BROW),(192,11,BROW),(193,11,BROW),(192,12,K),(193,12,W)]},
      # ハデスは黒い目の中に白い光
      '02':{'pull':[(33,10,K),(34,10,W),(35,10,K), (79,10,K),(80,10,W),(81,10,K), (136,9,K),(137,9,W),(138,9,K), (183,9,K),(184,9,W),(185,9,K)]},
      # ゼウスは白い太い眉と、その下の影
      '00':{'pull':[(25,5,W),(26,5,W),(27,5,W),(25,6,K),(26,6,K), (71,5,W),(72,5,W),(73,5,W),(71,6,K),(72,6,K), (118,4,W),(119,4,W),(120,4,W),(118,5,K),(119,5,K), (162,7,W),(163,7,W),(164,7,W),(162,8,K),(163,8,K)]}}
# ふちどりの前に押す小さな形。ツクヨミの三日月の飾りは、縮めると猫の耳に見えるので手で描く（帯の左上からの位置）
MOON=('.o...o.','o.....o','o.....o','ooo.ooo','.ooooo.')
STAMP={'09':{'pull':[(25,2),(73,2),(118,3),(168,1)]}}
STAMPC={'o':(252,244,240)}

def pixelize(strips,W,H,gid=''):
  """神の全コマを、本物のドット絵（高さ GROWS ドット・共通 GCOLS 色・1ドットのふちどり）にして返す。引きのばすのは画面の側（image-rendering:pixelated）。大きくして保存すると読み出しが重い"""
  w=max(1,round(W*GROWS/H));sm={}
  for s,(st,n) in strips.items():sm[s]=[small(st.crop((i*W,0,(i+1)*W,H)),w) for i in range(n)]
  allf=[f for v in sm.values() for f in v]
  pal=TC.palette(np.concatenate([np.asarray(f)[np.asarray(f)[...,3]>120][:,:3] for f in allf]),GCOLS)
  out={}
  for s,v in sm.items():
    fs=[]
    for i,f in enumerate(v):
      a=np.asarray(f);q=TC.paint(a[...,:3],pal);al=a[...,3]>120
      for x0,y0 in [(x-i*w,y) for x,y in STAMP.get(gid,{}).get(s,[]) if x//w==i]:
        al[:y0+3,x0-1:x0+8]=False
        for j,row in enumerate(MOON):
          for k,c in enumerate(row):
            if c!='.':al[y0+j,x0+k]=True;q[y0+j,x0+k]=STAMPC[c]
      o=np.zeros((GROWS,w,4),np.uint8);o[al,:3]=q[al];o[al,3]=255
      sol=np.zeros_like(al);sol[1:]|=al[:-1];sol[:-1]|=al[1:];sol[:,1:]|=al[:,:-1];sol[:,:-1]|=al[:,1:]
      o[sol&~al]=OL;fs.append(o)
    st=np.concatenate(fs,1)
    for x,y,c in DOTS.get(gid,{}).get(s,[]):st[y,x,:3]=c
    out[s]=Image.fromarray(st)
  return out,w*8,GROWS*8

def main(gid,grid=(2,2)):
  global SHARP
  SHARP=SOFT.get(gid,SHARP);crew=gid in CREW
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
    for i,((f,_),m) in enumerate(zip(v,ms[s])):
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
    px,meta['w'],meta['h']=pixelize(strips,W,H,gid);meta['rows']=GROWS
    for s,st in px.items():st.save(os.path.join(OUT,f'{gid}_{s}.webp'),lossless=True)
  jp=os.path.join(OUT,'tug.json');j=json.load(open(jp)) if os.path.exists(jp) else {}
  key=gid if crew else str(int(gid));old=j.get(key,{})
  for k in ('stage','head'):                 # 舞台・頭の位置は取りこみ直しても残す
    if k in old:meta[k]=old[k]
  if not crew and 'head' not in meta:        # 頭の位置（マンガの記号を出す所）を、1コマ目から目安で決める
    f0=np.asarray(px['pull'].resize((px['pull'].width*8,px['pull'].height*8),Image.NEAREST).crop((0,0,meta['w'],meta['h'])))[...,3]>0;wid=f0.sum(1);mx=wid.max()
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
