# 知王伝「神との綱引き」：チャッピーが描いた連番の絵（2×2の4コマ）を、ゲームで使える帯に切り分ける
#
# 使い方：
#   1) 届いた絵を tools/tug_raw/{神の番号2けた}_{状態}.png に置く（例：01_pull.png）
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

def measure(f):
  al=f[...,3]>60;rows=al.sum(1);cols=al.sum(0)
  ys=np.where(rows>3)[0];xs=np.where(cols>1)[0]
  if len(ys)==0:raise SystemExit('空のコマがあります')
  top,bot=ys[0],ys[-1];left,right=xs[0],xs[-1]
  band=al[max(top,bot-int((bot-top)*.12)):bot+1]
  yy,xx=np.nonzero(band);ax=xx.mean() if len(xx) else (left+right)/2
  cy,_=np.nonzero(al[:,left:left+8]);ry=cy.mean() if len(cy) else (top+bot)/2
  return dict(top=top,bot=bot,left=left,right=right,ax=ax,rope=(left,ry))

def main(gid,grid=(2,2)):
  files={s:os.path.join(RAW,f'{gid}_{s}.png') for s in STATES}
  files={s:p for s,p in files.items() if os.path.exists(p)}
  if 'pull' not in files:raise SystemExit(f'{gid}_pull.png がありません（最低限 pull は必要）')
  fr={s:[x for x in cells(unbg(Image.open(p)),grid)] for s,p in files.items()}
  ms={s:[measure(f) for f in v] for s,v in fr.items()}
  sc=CHAR_H/np.median([m['bot']-m['top'] for m in ms['pull']])
  L=max(m['ax']-m['left'] for v in ms.values() for m in v)*sc
  Rr=max(m['right']-m['ax'] for v in ms.values() for m in v)*sc
  U=max(m['bot']-m['top'] for v in ms.values() for m in v)*sc
  W=int(L+Rr+PAD*2);H=int(U+PAD);AX=L+PAD
  os.makedirs(OUT,exist_ok=True);meta={'id':gid,'w':W,'h':H,'ax':round(AX/W,4),'v':int(time.time()),'s':{}}
  for s,v in fr.items():
    strip=Image.new('RGBA',(W*len(v),H),(0,0,0,0));rope=[]
    for i,(f,m) in enumerate(zip(v,ms[s])):
      im=Image.fromarray(f.astype(np.uint8),'RGBA');im=im.resize((max(1,int(im.width*sc)),max(1,int(im.height*sc))),Image.LANCZOS)
      ox=int(AX-m['ax']*sc);oy=int(H-m['bot']*sc)-1
      tile=Image.new('RGBA',(W,H),(0,0,0,0));tile.alpha_composite(im,(ox,oy)) if ox>=0 and oy>=0 else tile.paste(im,(ox,oy),im)
      strip.paste(tile,(i*W,0))
      rope.append([round((m['rope'][0]*sc+ox)/W,4),round((m['rope'][1]*sc+oy)/H,4)])
    strip.save(os.path.join(OUT,f'{gid}_{s}.webp'),quality=90,method=6)
    meta['s'][s]={'n':len(v),'rope':rope};print(s,len(v),'コマ',W,'x',H)
  jp=os.path.join(OUT,'tug.json');j=json.load(open(jp)) if os.path.exists(jp) else {}
  j[str(int(gid))]=meta;json.dump(j,open(jp,'w'),ensure_ascii=False,indent=1)
  print('tug.json に登録：神',gid,'状態',list(meta['s']))

if __name__=='__main__':
  if len(sys.argv)<2:raise SystemExit(__doc__ or '使い方：python3 tools/tug_slice.py 01 [列x行 例 2x2]')
  g=sys.argv[1].zfill(2);grid=tuple(int(x) for x in sys.argv[2].split('x')) if len(sys.argv)>2 else (2,2)
  main(g,grid)
