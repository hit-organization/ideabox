"""綱引きのドット絵の色を決める：人の目の感じ方（Lab）で近い色どうしをまとめる。
少ないけれど目立つ色（稲妻の紫・金の飾りなど）が消えにくいように、色ごとの数の差を弱めて数える"""
import numpy as np
M=np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]])/np.array([[.9505],[1.],[1.089]])
def lab(rgb):
  c=np.asarray(rgb,float)/255;c=np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92);t=c@M.T
  f=np.where(t>.008856,np.cbrt(t),7.787*t+16/116);return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def near(L,C):
  return np.concatenate([((p[:,None]-C[None])**2).sum(-1).argmin(1) for p in np.array_split(L,max(1,len(L)//20000))])
def palette(px,n,power=.6,it=30):
  """px：N×3 の色 → n色（RGB）"""
  q,inv,cnt=np.unique(px//6,axis=0,return_inverse=True,return_counts=True);inv=inv.ravel()
  mean=np.stack([np.bincount(inv,px[:,i]) for i in range(3)],-1)/cnt[:,None];L=lab(mean);w=cnt**power
  C=[L[np.argmax(w)]];d=((L-C[0])**2).sum(1)
  for _ in range(n-1):C.append(L[np.argmax(d*w)]);d=np.minimum(d,((L-C[-1])**2).sum(1))
  C=np.array(C)
  for _ in range(it):
    k=near(L,C)
    for i in range(n):
      if (k==i).any():C[i]=np.average(L[k==i],axis=0,weights=w[k==i])
  k=near(L,C);return np.array([np.average(mean[k==i],axis=0,weights=w[k==i]) for i in range(n) if (k==i).any()]).round().astype(np.uint8)
def paint(rgb,P):
  s=rgb.shape;return P[near(lab(rgb.reshape(-1,3)),lab(P))].reshape(s)
