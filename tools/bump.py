import re,time
p='/home/claude/repo/index.html';s=open(p,encoding='utf-8').read()
s=re.sub(r'name="ib-build" content="\d+"','name="ib-build" content="%s"'%time.strftime('%Y%m%d%H%M%S'),s);open(p,'w',encoding='utf-8').write(s)
