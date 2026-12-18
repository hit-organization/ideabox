import os as _os
W=_os.environ.get('IB_VIDWORK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'work'))+'/'
_os.makedirs(W,exist_ok=True)
HERE=_os.path.dirname(_os.path.abspath(__file__))+'/'
# 紹介動画の音（効果音と小さめの音楽）を、すべて手元で合成する
import numpy as np,wave
SR=48000;TOT=42.7
L=np.zeros(int(SR*TOT));Rt=np.zeros_like(L)
rng=np.random.default_rng(3)
def add(sig,t,g=1.0,pan=0.0):
  i=int(t*SR);n=min(len(sig),len(L)-i)
  if n<=0:return
  L[i:i+n]+=sig[:n]*g*np.sqrt((1-pan)/2);Rt[i:i+n]+=sig[:n]*g*np.sqrt((1+pan)/2)
def env(n,a=.005,d=.2):
  t=np.arange(n)/SR;return np.minimum(1,t/a)*np.exp(-t/d)
def lp(x,k):# 簡単な1次ローパス（kは0〜1、小さいほど暗い）
  y=np.empty_like(x);s=0.
  for i in range(len(x)):s+=k*(x[i]-s);y[i]=s
  return y
def noise(sec):return rng.standard_normal(int(SR*sec))
def tone(f,sec,d=.3,h=(1,),a=.004):
  t=np.arange(int(SR*sec))/SR;s=sum(np.sin(2*np.pi*f*(k+1)*t)*w for k,w in enumerate(h));return s*env(len(t),a,d)
def sweep(f0,f1,sec,d=.3):
  t=np.arange(int(SR*sec))/SR;f=np.geomspace(f0,f1,len(t));ph=2*np.pi*np.cumsum(f)/SR;return np.sin(ph)*env(len(t),.003,d)
def whoosh(sec=.35,up=True):
  n=noise(sec);t=np.linspace(0,1,len(n));shape=np.sin(np.pi*t)**2
  k=np.linspace(.02,.35,len(n)) if up else np.linspace(.35,.02,len(n))
  y=np.empty_like(n);s=0.
  for i in range(len(n)):s+=k[i]*(n[i]-s);y[i]=s
  return y*shape*1.4
def thump(g=1.0):
  a=sweep(140,42,.45,.18)*1.1;b=lp(noise(.05),.3)*env(int(SR*.05),.001,.012)*.8;a[:len(b)]+=b;return a*g
def click(): return lp(noise(.02),.6)*env(int(SR*.02),.0005,.004)
def metal():
  s=sum(tone(f,1.2,.35,(1,),.001)*w for f,w in [(523,1),(781,.7),(1187,.5),(1633,.35),(2210,.25)])
  return s*.5+lp(noise(.25),.5)*env(int(SR*.25),.001,.05)*.9+thump(.6)[:int(SR*1.2)] if False else s*.5+np.pad(lp(noise(.25),.5)*env(int(SR*.25),.001,.05)*.9,(0,int(SR*1.2)-int(SR*.25)))
def chime():
  return sum(tone(f,1.6,.7,(1,.3),.002)*w for f,w in [(1318,1),(1976,.6),(2637,.35)])*.45
def pop():
  return sweep(900,300,.09,.04)*.9+click()[:int(SR*.02)].sum()*0
def slap():
  a=sweep(260,120,.12,.05)*.6;b=lp(noise(.08),.45)*env(int(SR*.08),.0008,.02)*1.2;a[:len(b)]+=b;return a
def buzz(sec=.25):
  t=np.arange(int(SR*sec))/SR;return np.sign(np.sin(2*np.pi*100*t))*.15*env(len(t),.005,sec*.6)+lp(noise(sec),.2)*.2*env(len(t),.005,sec*.5)
def roll(sec):
  n=int(SR*sec);y=np.zeros(n);step=int(SR*.045)
  for i in range(0,n-step,step):y[i:i+step]+=lp(noise(.045),.35)*env(step,.001,.02)*(0.4+0.6*i/n)
  return y
def fanfare():
  out=np.zeros(int(SR*1.6))
  for t0,fs in [(0,(523,659,784)),(.16,(587,740,880)),(.34,(659,784,1047))]:
    for f in fs:
      s=tone(f,1.2 if t0>.3 else .2,.5 if t0>.3 else .12,(1,.5,.33,.2),.01)
      i=int(t0*SR);out[i:i+len(s)]+=s[:len(out)-i]*.28
  return out
def bubbles(sec):
  n=int(SR*sec);y=np.zeros(n)
  for k in range(int(sec*9)):
    t0=rng.uniform(0,sec-.1);f=rng.uniform(500,1300);s=sweep(f,f*1.8,.06,.03)*.35;i=int(t0*SR);y[i:i+len(s)]+=s[:n-i]
  return y
def keytap():return lp(noise(.015),.7)*env(int(SR*.015),.0005,.003)*.6


OP=3.6;F=[186, 120, 123, 183, 147, 165, 120];S=[];s=OP
for k in F:S.append(s);s+=k/30
ED=s
hum=lp(noise(3.5),.02)*.25;hum*=np.minimum(1,np.arange(len(hum))/SR/.3)
add(hum,0,.6)
for t in(.25,.32,.42,.5):add(click()*2.4,t);add(buzz(.06)*.6,t)
add(whoosh(1.0,True),1.2,.8);add(thump(1.3),2.2,1.0);add(slap(),2.2,.6)
add(whoosh(.4,True),2.4,.7);add(thump(1.0),2.58,.8);add(chime(),2.6,1.0)
add(whoosh(.4,True),3.22,.9);add(thump(1.2),3.58,1.0)
for i,s0 in enumerate(S):
  if i>0:add(whoosh(.35,False),s0-.3,.6,pan=(-.4 if i%2 else .4))
  add(whoosh(.45,True),s0,.8,pan=(.4 if i%2 else -.4));add(thump(1.0),s0+.45,1.0);add(slap(),s0+.45,.5);add(sweep(500,1800,.35,.25)*.3,s0+.55);add(chime()*.5,s0+.6,.6)
s0=S[0];add(click()*2.2,s0+.2);add(roll(1.9),s0+.7,.9)
for k,t in enumerate((1.9,2.25,2.6)):add(thump(.7),s0+t,.8);add(click()*2,s0+t)
add(whoosh(.35),s0+2.9,.5);add(chime(),s0+3.3,.9)
s0=S[1];add(click()*2,s0+.15)
for k in range(10):add(keytap(),s0+.75+k*.075)
add(click()*2.4,s0+2.0);add(whoosh(.35),s0+2.2,.5);add(thump(.55),s0+2.9,.6);add(tone(1568,.6,.25,(1,.3),.002)*.35,s0+3.0)
s0=S[2]
for k,t in enumerate((.35,.95)):add(slap(),s0+t,1.0,pan=(-.3+.3*k))
s0=S[3];add(click()*2,s0+.35);add(bubbles(2.6),s0+.6,.9);add(buzz(.6)*.6,s0+1.2);add(sweep(400,1600,.5,.3)*.35,s0+3.0);add(thump(1.1),s0+3.5,1.0);add(fanfare(),s0+3.55,.9)
s0=S[4];add(click()*2,s0+1.3);add(pop(),s0+1.45,.8);add(click()*2,s0+2.2);add(pop(),s0+2.6,.7)
s0=S[5];add(click()*2,s0+.6);add(whoosh(.3),s0+.65,.5);add(click()*2.4,s0+2.0);add(thump(1.0),s0+2.5,.9);add(chime(),s0+2.6,.7)
s0=S[6];add(click()*2,s0+.2);add(whoosh(.3),s0+.3,.4);add(click()*2,s0+1.0);add(chime(),s0+1.25,.8)
add(whoosh(.5,False),ED,.7);add(whoosh(.6,True),ED+.3,.6);add(thump(1.4),ED+1.1,1.1);add(slap(),ED+1.1,.6);add(chime(),ED+1.2,1.0)
# ---- 場面の間の音楽（96BPM、小さめ）----
bpm=96;beat=60/bpm;start=OP;end=ED+3.6
prog=[(130.8,(261.6,329.6,392.0)),(110.0,(220.0,261.6,329.6)),(87.3,(174.6,220.0,261.6)),(98.0,(196.0,246.9,293.7))]
t=start;bar=0
while t<end:
  root,ch=prog[bar%4]
  for b in range(4):
    tb=t+b*beat
    if tb>=end:break
    add(sweep(110,45,.3,.12)*.55,tb)                      # キック
    add(lp(noise(.03),.9)*env(int(SR*.03),.001,.01)*.12,tb+beat/2,pan=.3)  # シェイカー
    add(tone(root,beat*.95,.35,(1,.25),.01)*.32,tb)       # ベース
  for f in ch:add(tone(f,beat*4,1.4,(1,.18,.06),.02)*.07,t,pan=-.2)  # 和音
  t+=4*beat;bar+=1
# 音楽はエンディングの最後でフェードアウト
# 最後の静けさ（全体）
L*=1;Rt*=1
mx=max(np.abs(L).max(),np.abs(Rt).max());L=L/mx*.85;Rt=Rt/mx*.85
st=np.stack([L,Rt],1);st=(np.clip(st,-1,1)*32767).astype(np.int16)
w=wave.open(W+'audio.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(st.tobytes());w.close()
print('ok',len(L)/SR,'ED',round(ED,2))
