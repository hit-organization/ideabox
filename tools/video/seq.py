import os as _os
W=_os.environ.get('IB_VIDWORK',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'work'))+'/'
_os.makedirs(W,exist_ok=True)
HERE=_os.path.dirname(_os.path.abspath(__file__))+'/'
# 撮ったコマを、30fpsの連番（幅540）にする。区間ごとに速さを変えられる
import json,os,shutil,bisect
from PIL import Image
R=W+'rec/';O=W+'seq/'
CUT={'draw':[(0.5,1.2,1),(1.2,6.0,2.2),(6.0,9.3,1)],
 'post':[(0.3,4.7,1.1)],
 'club':[(0.4,4.5,1)],
 'lab':[(0.3,7.9,1.25)],
 'mem':[(0.2,5.1,1)],
 'arc':[(0.3,2.8,1),(4.4,7.4,1)],
 'link':[(0.3,4.3,1)]}
out={}
for k,rs in CUT.items():
  ts=json.load(open(R+k+'/ts.json'));od=O+k;shutil.rmtree(od,ignore_errors=True);os.makedirs(od)
  src=[]
  for a,b,sp in rs:
    t=a
    while t<b-1e-6: src.append(t);t+=sp/30
  cache={}
  for n,t in enumerate(src):
    i=max(0,bisect.bisect_right(ts,t)-1)
    if i not in cache:
      cache={i:Image.open(f'{R}{k}/{i:05d}.jpg').convert('RGB').resize((540,1169),Image.LANCZOS)}
    cache[i].save(f'{od}/{n+1:04d}.jpg',quality=88)
  out[k]=len(src);print(k,len(src),round(len(src)/30,2))
json.dump(out,open(O+'n.json','w'))
