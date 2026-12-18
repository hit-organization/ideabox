import re,time
import os;p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'index.html');s=open(p,encoding='utf-8').read()
s=re.sub(r'name="ib-build" content="\d+"','name="ib-build" content="%s"'%time.strftime('%Y%m%d%H%M%S'),s);open(p,'w',encoding='utf-8').write(s)
