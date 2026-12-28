"""綱・ゲージ・踏ん張りの演出（12柱分が1枚ずつ：tools/tug_raw/parts_{rope,gauge,power}.webp）を切り分けて、ドット絵にそろえる
  使い方：python3 tools/tug_parts.py   （頼み方は docs/tug_parts_prompts.md）
  出るもの：games/chioden/tug/p_番号.webp（綱・目印・汗・力・足もとを1枚に並べたもの）、g_番号.webp（ゲージのわくとつまみ）、f_番号.webp（ゲージの中身。上が自分、下が神）、m_番号.webp（勝利の画面の目印）、tug.json の "parts"
"""
import colorsys,json,math,os,time
import numpy as np
from PIL import Image,ImageFilter,ImageEnhance
import tug_color as TC
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));RAW=os.path.join(ROOT,'tools','tug_raw');OUT=os.path.join(ROOT,'games','chioden','tug')
ORDER='01 08 05 11 03 07 10 09 06 02 04 00'.split()          # 絵の上から（左上から）の順＝出てくる順
OL=(26,18,16)
src=lambda n:np.asarray(Image.open(os.path.join(RAW,f'parts_{n}.webp')).convert('RGBA')).copy()
def box(a):
  m=a[...,3]>150;y=np.where(m.sum(1)>1)[0];x=np.where(m.sum(0)>1)[0];return a[y[0]:y[-1]+1,x[0]:x[-1]+1]
def cut(a,mid,r=10):
  """段の境目：mid の近くで、いちばん絵の少ない行"""
  m=(a[...,3]>150).sum(1);lo=max(0,mid-r);return lo+int(np.argmin(m[lo:mid+r+1]+np.abs(np.arange(lo,lo+len(m[lo:mid+r+1]))-mid)*.05))
def shrink(a,k,sharp=45,sat=1.1):
  """k分の1に縮める（透明な所の色を混ぜない）→ くっきり"""
  w,h=max(1,round(a.shape[1]/k)),max(1,round(a.shape[0]/k));f=a.astype(np.float32);al=f[...,3:]/255
  ch=[np.asarray(Image.fromarray(c).resize((w,h),Image.BOX)) for c in (*np.moveaxis(f[...,:3]*al,-1,0),al[...,0])]
  rgb=np.stack(ch[:3],-1)/np.maximum(ch[3],.01)[...,None];o=Image.fromarray(rgb.clip(0,255).astype(np.uint8))
  o=np.asarray(ImageEnhance.Color(o.filter(ImageFilter.UnsharpMask(1,sharp,0))).enhance(sat));return np.dstack([o,np.where(ch[3]>.47,255,0).astype(np.uint8)])
def pal(parts,n):
  P=TC.palette(np.concatenate([p[p[...,3]>0][:,:3] for p in parts]),n)
  for p in parts:p[...,:3]=TC.paint(p[...,:3],P)
def outline(a,wrap=False):
  """1ドットのふちどり。wrap：左右につなぐ絵（綱）は、左右のはしにふちを付けない"""
  a=np.pad(a,((1,1),(0,0) if wrap else (1,1),(0,0)));al=a[...,3]>0;s=np.zeros_like(al);s[1:]|=al[:-1];s[:-1]|=al[1:]
  if wrap:s|=np.roll(al,1,1)|np.roll(al,-1,1)
  else:s[:,1:]|=al[:,:-1];s[:,:-1]|=al[:,1:]
  a[s&~al]=(*OL,255);return a

def rows(a,x0,x1,n=2):
  """x0〜x1 の列だけを見て、12段それぞれの上と下"""
  m=(a[:,x0:x1,3]>150).sum(1)>n;y=np.where(m)[0];g=[(q[0],q[-1]) for q in np.split(y,np.where(np.diff(y)>3)[0]+1) if q[-1]-q[0]>20];assert len(g)==12,len(g);return g
def between(a,g):
  """段と段の間で、いちばん絵の少ない行で分ける"""
  m=(a[...,3]>150).sum(1);return [0]+[p[1]+int(np.argmin(m[p[1]:q[0]+1])) for p,q in zip(g,g[1:])]+[a.shape[0]]

ROPEK=7.4        # 綱：もとの絵の何ドットを1ドットにするか
PWK,FTK=3.1,4.6     # 力・足もと
def rope():
  a=src('rope');A,B=rows(a,0,850),rows(a,860,a.shape[1],1);o=[]
  for i in range(12):
    L=a[A[i][0]:A[i][1]+1,:850];x=np.where((L[...,3]>150).sum(0)>8)[0];f=L[:,x[0]:x[-1]+1].astype(np.float32)
    # くり返しの幅：ずらして重ねて、いちばん合う幅
    e=[np.abs(f[:,20:220]-f[:,20+p:220+p]).mean() for p in range(150,240)];P=150+int(np.argmin(e))
    s=[np.abs(f[:,q:q+6]-f[:,q+P:q+P+6]).mean() for q in range(30,150)];q=30+int(np.argmin(s))    # 継ぎ目が目立たない所から切る
    t=f[:,q:q+P].astype(np.uint8);w=round(P/ROPEK);y=np.where((t[...,3]>150).sum(1)>2)[0];t=t[y[0]:y[-1]+1]
    body=np.where((L[:,x[0]:x[0]+14,3]>150).sum(1)>7)[0];cy=(body.mean()-y[0])/ROPEK                # 綱の芯の高さ（飾りを除く）
    t=np.asarray(Image.fromarray(t).resize((round(w*ROPEK),t.shape[0]),Image.LANCZOS));o.append((t,cy,box(a[B[i][0]:B[i][1]+1,860:])))
    print('綱',ORDER[i],'くり返し',P,'芯',round(cy,1))
  return o
def power():
  a=src('power');W=a.shape[1]//3;B=[(0,68,204,280),(280,346,488,560),(560,625,765,836),(836,908,1043,a.shape[0])];o=[]
  for i in range(12):
    c=a[:,(i%3)*W:(i%3+1)*W];b=B[i//3];y1,y2=cut(c,b[1],4),cut(c,b[2],6)
    s=box(c[b[0]:y1]);x=np.where((s[...,3]>150).any(0))[0];one=np.split(x,np.where(np.diff(x)>3)[0]+1)[0];o.append((box(s[:,one[0]:one[-1]+1]),box(c[y1:y2]),box(c[y2:b[3]])))
  return o
def gauge():
  a=src('gauge');F=a[:,:860];K=a[:,865:];Y=between(F,rows(F,250,480,60));Z=rows(K,0,K.shape[1],1);o=[]
  for i in range(12):
    f=box(F[Y[i]:Y[i+1]]);k=box(K[Z[i][0]:Z[i][1]+1])
    # みぞ：まん中の黒からつながる黒を透明にする（ゲームが下に青と赤をしく）
    dark=f[...,:3].max(-1)<26;cy,cx=f.shape[0]//2,int(f.shape[1]*.45)
    cy=min(np.where(dark[:,cx])[0],key=lambda v:abs(v-cy));fill=np.zeros_like(dark);fill[cy,cx]=True
    while True:
      n=fill.copy();n[1:]|=fill[:-1];n[:-1]|=fill[1:];n[:,1:]|=fill[:,:-1];n[:,:-1]|=fill[:,1:];n&=dark
      if (n==fill).all():break
      fill=n
    full=np.where(fill.sum(0)>fill.sum(0).max()*.75)[0];rr=np.where(fill.sum(1)>fill.sum(1).max()*.5)[0];f[fill,3]=0
    o.append((f,k,[int(v) for v in (full[0],rr[0],full[-1]+1,rr[-1]+1)]));print('ゲージ',ORDER[i],f.shape,'みぞ',o[-1][2])
  return o
# ゲージの中身（2026-12-28）：赤と青のベタ塗りは安っぽいので、自分の側＝金の光、神の側＝その神の色を深く沈めた闇
HUE={1:.57,8:.63,5:.76,11:.02,3:.55,7:.95,10:.78,9:.61,6:.39,2:.66,4:.54,0:.70}
GOLD=np.array([[58,34,14],[116,71,22],[172,116,32],[219,163,58],[244,207,112],[255,241,190]])
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
def fill(R,h,w=48,way=1,amp=1):
  """管の中をゆっくり流れる光。左右にくり返せる"""
  o=np.zeros((h,w,4),np.uint8)
  for y in range(h):
    for x in range(w):
      u=(y+.5)/h;b=.75+3.2*math.exp(-((u-.43)/.30)**2)+amp*(.7*math.sin(2*math.pi*(x/w+u*.35*way))*math.exp(-((u-.45)/.3)**2)+.25*math.sin(2*math.pi*(2*x/w-u*way)+1))
      if y in(2,3) and amp>.5:b=max(b,4.3 if y==2 and x%48<31 else 3.2)
      if y<1 or y>=h-2:b=.3
      o[y,x]=(*R[int(max(0,min(5,round(b+B4[y%4,x%4]*.45))))],255)
  return o
def main():
  R,Pw,G=rope(),power(),gauge();meta={'v':int(time.time()),'g':{}}
  for i,g in enumerate(ORDER):
    t,cy,mk=R[i];sw,pw,ft=Pw[i]
    parts={'rope':shrink(t,ROPEK),'mark':shrink(mk,ROPEK*1.15),'sweat':shrink(sw,5.2),'power':shrink(pw,PWK),'foot':shrink(ft,FTK)}
    big=shrink(mk,2.6,40);pal([big],28);big=outline(big);big[big[...,3]==0]=0;Image.fromarray(big).save(os.path.join(OUT,f'm_{g}.webp'),lossless=True)   # 勝利の画面の、大きい目印
    pal([parts['rope'],parts['mark']],24);pal([parts['sweat'],parts['power'],parts['foot']],16)
    parts={k:outline(v,k=='rope') if k!='power' else v for k,v in parts.items()}
    W=max(v.shape[1] for v in parts.values());H=sum(v.shape[0]+1 for v in parts.values());s=np.zeros((H,W,4),np.uint8);y=0;e={}
    for k,v in parts.items():s[y:y+v.shape[0],:v.shape[1]]=v;e[k]=[0,y,v.shape[1],v.shape[0]];y+=v.shape[0]+1
    s[s[...,3]==0]=0;Image.fromarray(s).save(os.path.join(OUT,f'p_{g}.webp'),lossless=True);e['m']=[big.shape[1],big.shape[0]];e['w'],e['h'],e['cy']=W,H,round(cy+1,2)
    f,k,b=G[i];f,k=shrink(f,2,30,1.05),shrink(k,2,30,1.05);pal([f,k],40);w=max(f.shape[1],k.shape[1]);s=np.zeros((f.shape[0]+1+k.shape[0],w,4),np.uint8);s[:f.shape[0],:f.shape[1]]=f;s[f.shape[0]+1:,:k.shape[1]]=k
    s[s[...,3]==0]=0;Image.fromarray(s).save(os.path.join(OUT,f'g_{g}.webp'),lossless=True)
    o_h=round(b[3]/2)-round(b[1]/2)+2;q=HUE[int(g)];dk=np.array([[int(c*255) for c in colorsys.hsv_to_rgb(q,s_,v_)] for s_,v_ in ((.6,.05),(.62,.09),(.62,.14),(.6,.20),(.55,.27),(.5,.34))])
    Image.fromarray(np.vstack([fill(GOLD,o_h),fill(dk,o_h,way=-1,amp=.6)])).save(os.path.join(OUT,f'f_{g}.webp'),lossless=True)
    e['gauge']={'fh':o_h,'w':w,'h':s.shape[0],'f':[f.shape[1],f.shape[0]],'k':[k.shape[1],k.shape[0]],'in':[round(v/2,1) for v in b]};meta['g'][str(int(g))]=e
  jp=os.path.join(OUT,'tug.json');j=json.load(open(jp));j['parts']=meta;json.dump(j,open(jp,'w'),ensure_ascii=False,indent=1)
if __name__=='__main__':main()
