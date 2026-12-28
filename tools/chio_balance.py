"""知王伝の難しさの計算。games/chioden/nx.js の数字（PULL など）を読んで、正答率・答える速さごとの勝率を出す
  使い方：python3 tools/chio_balance.py   （数字を変えたら必ず回す。ふつうの人は1問に約5秒：問題と選択肢で約47文字）
  試し：python3 tools/chio_balance.py D0=.012 D1=.001 S1=.07 のように書くと、その数字で計算する"""
import os,random,re,sys
from multiprocessing import Pool
J=open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'games','chioden','nx.js')).read()
def num(n):
  m=re.search(r'\b%s=([.\d]+)'%n,J);return float(m.group(1)) if m else 0
C={k:num(k) for k in 'PULL SPEEDP HASTYP D0 D1 D2 S1 QTIME HASTET'.split()}
C.update({k:float(v) for k,v in (a.split('=') for a in sys.argv[1:])})
SLIP=[.09,.15,.22];ORDER=[1,8,5,11,3,7,10,9,6,2,4,0]
SLOW={3:1.2,7:.8,9:1,6:1,1:.6,0:.6,11:.4}      # 妨害で読むのが遅れる秒数（見つもり）
def play(st,acc,rt,loop=0,rnd=random):
  p=miss=t=0;g=ORDER[st]
  for turn in range(150):
    cur=turn%2==1 if loop else turn%4==3;d=(C['D0']+C['D1']*st+C['D2']*loop)*(1.6 if cur else 1)
    lim=C['HASTET'] if cur and g==4 else C['QTIME'];r=max(.35,rnd.gauss(rt,rt*.25))+(SLOW.get(g,0) if cur and rt>1.5 else 0)
    late=r>lim;r=min(r,lim);mul=2 if cur and g==10 else 1;p+=d*r;t+=r
    if p>=1:return 0,t,turn+1
    if not late and rnd.random()<acc:p-=(C['HASTYP'] if r<1 else C['PULL']+C['SPEEDP']*(1-r/lim))*mul;miss=0;t+=.65
    else:p+=SLIP[min(miss,2)]*(1+C['S1']*st)*(2 if r<1 else 1)*(1.6 if cur and g==2 else 1)*mul;miss+=1;t+=1.6
    if p<=-1:return 1,t,turn+1
    if p>=1:return 0,t,turn+1
  return 0,t,150
def job(a):
  st,acc,rt,loop,n=a;r=random.Random(str(a));R=[play(st,acc,rt,loop,r) for _ in range(n)];return sum(x[0] for x in R)/n*100,sum(x[1] for x in R)/n
if __name__=='__main__':
  print(C);S=range(12)
  L=[(rt,a,l) for l in (0,1) for rt in (3,5,7) for a in (.6,.7,.8,.9) if l==0 or rt==5]+[(.4,.25,0),(1.2,.25,0),(5,.25,0),(5,.4,0)]
  with Pool(4) as P:R=P.map(job,[(s,a,rt,l,1000) for rt,a,l in L for s in S])
  for i,(rt,a,l) in enumerate(L):q=R[i*12:i*12+12];print(f'{l+1}周目 {rt}秒 正解{a*100:.0f}%：'+' '.join(f'{x[0]:3.0f}' for x in q),f'｜1戦 {q[0][1]:.0f}〜{max(x[1] for x in q):.0f}秒｜12柱まで {sum(100/max(.1,x[0]) for x in q):.0f}戦')
