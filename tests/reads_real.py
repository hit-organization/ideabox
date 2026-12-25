# ふだんのテストには入れない（準備は net_real.py と同じ。IB_FB_DIR は CDN と同じ版 firebase@10.12.2）
# 本物のfirebase＋エミュレータで、開くたびに何件読むかを数え、消した・変わった・増えた紙が正しく出るかを見る
import asyncio,json,sys,os,time,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import net_real as N;from net_real import rest,ibtest,async_playwright
NI,NB,NC=int(os.environ.get('NI',320)),160,60
now=int(time.time()*1000)
def F(o):
  def v(x):
    if isinstance(x,bool):return{'booleanValue':x}
    if isinstance(x,int):return{'integerValue':str(x)}
    if isinstance(x,str):return{'stringValue':x}
    if isinstance(x,list):return{'arrayValue':{'values':[v(y) for y in x]}}
    return{'mapValue':{'fields':{k:v(y) for k,y in x.items()}}}
  return{'fields':{k:v(y) for k,y in o.items()}}
def put(p,o):rest(p,F(o),'PATCH')
def idea(i,t=None):return{'ij':json.dumps({'id':f'i{i}','text':f'紙{i}','genre':'trouble','mode':'text'},ensure_ascii=False),'genre':'trouble','t':t or now-864e5.__int__()*2-i*60000}
def post(i,reps=[]):return{'key':f'i{i}','ij':idea(i)['ij'],'by':'n:'+'a'*16,'t':now-172800000-i*60000,'rx':{},'reps':reps,'aiSeen':{}}
def seed():
  from concurrent.futures import ThreadPoolExecutor as T
  J=[(f'ideas/i{i}',idea(i)) for i in range(NI)]+[(f'board/p{i}',post(i,[{'by':'n:'+'a'*16,'text':'できた','t':now,'k':'g3'}] if i==155 else [])) for i in range(NB)]+[(f'chars/c{i}',{'name':f'部員{i}','t':now-172800000-i*1000}) for i in range(NC)]+[(f'elec/odai_2026-{i}',{'w':f'2026-{i}','id':'','t':now-172800000}) for i in range(1,40)]+[(f'own/i_i{i}',{'p':'u1','c':'i','k':f'i{i}'}) for i in range(12)]
  with T(8) as e:list(e.map(lambda a:put(*a),J))
  put('members/u1',{'t':1})
# サーバーから届いた紙（監視）と、1回ずつの読みこみ・枚数の問い合わせを、通信の中身から数える
CNT="""(()=>{window.__R={doc:0,cnt:0,q:0,col:{}};let buf='';const eat=t=>{buf+=t;let e=0;for(const m of buf.matchAll(/"documentChange":\\s*{\\s*"document":\\s*{\\s*"name":\\s*"[^"]*documents\\/([a-z]+)/g)){__R.doc++;__R.col[m[1]]=(__R.col[m[1]]||0)+1;e=m.index+m[0].length}buf=buf.slice(Math.max(e,buf.length-400))};
const W=window.fetch;window.fetch=async function(u,o){const U=String(u&&u.url||u);if(/runAggregationQuery/i.test(U))__R.cnt++;const b=o&&o.body;if(b&&/Listen/.test(U)){try{__R.q+=(decodeURIComponent(String(b)).match(/"addTarget"/g)||[]).length}catch(e){}}
const r=await W.apply(this,arguments);if(!/Listen/.test(U)||!r.body)return r;const[a,c]=r.body.tee();(async()=>{const d=new TextDecoder(),R=c.getReader();for(;;){const{done,value}=await R.read();if(done)break;eat(d.decode(value,{stream:true}))}})().catch(()=>{});return new Response(a,{status:r.status,statusText:r.statusText,headers:r.headers})};
const O=XMLHttpRequest.prototype.open,D=XMLHttpRequest.prototype.send;XMLHttpRequest.prototype.open=function(m,u){this.__u=String(u);return O.apply(this,arguments)};XMLHttpRequest.prototype.send=function(b){if(/Listen/.test(this.__u)){try{__R.q+=(decodeURIComponent(String(b||'')).match(/"addTarget"/g)||[]).length}catch(e){}let n=0;const f=()=>{const t=this.responseText;eat(t.slice(n));n=t.length};this.addEventListener('progress',f);this.addEventListener('loadend',f)}return D.apply(this,arguments)}})()"""
async def state(pg):return await pg.evaluate("({r:__R,s:IBS.reads||{full:[],plain:[]},n:IBS.admIdeas().length,b:JSON.parse(localStorage['ideabox.board']||'[]').length,c:IBS.admChars().length,mine:IBS.admIdeas().filter(x=>x.me).length,v2:IBS.anonOK()})")
async def openp(pg,w=6000):
  await pg.goto(ibtest.U);await pg.wait_for_function('window.IBS&&IBS.on',timeout=25000);await pg.wait_for_timeout(w);return await state(pg)
has="(k=>IBS.admIdeas().some(x=>x.id===k))"
async def old():
  seed()
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-proxy-server']);c,pg,e,st=await N.ctx(b,'u1');await c.add_init_script(CNT)
    for i in(1,2):print('前の版',i,await openp(pg,7000))
    p2=await c.new_page()
    try:await openp(p2,3000);print('2つ目のタブ 開けた')
    except Exception as x:print('2つ目のタブ 開けない',str(x)[:80])
    await b.close()
async def main():
  if os.environ.get('OLD'):return await old()
  t=time.time();seed();print('用意',round(time.time()-t,1))
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-proxy-server']);c,pg,e,st=await N.ctx(b,'u1');await c.add_init_script(CNT);await c.route('**/sky.js*',lambda r:r.fulfill(body='',content_type='text/javascript')) # 空の絵はここでは重いだけ
    a=await openp(pg,8000);print('1回目',a);assert a['n']==min(300,NI) and a['b']>=150 and a['mine']==12 and not a['s']['plain'],a
    a=await openp(pg);print('2回目',a);assert a['n']==min(300,NI) and a['mine']==12 and not a['s']['full'] and not a['s']['plain'],a
    # 閉じているあいだに：1枚消える・1枚書き直される・1枚増える・部室に返信
    rest('ideas/i50',None,'DELETE');x=idea(60);x['ij']=x['ij'].replace('紙60','直した紙60');x['u']=int(time.time()*1000);put('ideas/i60',x);put('ideas/new1',{**idea(900),'t':int(time.time()*1000)})
    q=post(70,[{'by':'n:'+'b'*16,'text':'返信だよ','t':now}]);q['aiSeen']={'u':int(time.time()*1000)//600000*600000};put('board/p70',q)
    await pg.goto('about:blank');a=await openp(pg,9000);print('3回目',a)
    r=await pg.evaluate("["+has+"('i50'),IBS.admIdeas().find(x=>x.id==='i60').idea.text,"+has+"('new1'),JSON.parse(localStorage['ideabox.board']).find(x=>x.id==='p70').reps.length]");print('  消えた・直した・増えた・返信',r);assert r==[False,'直した紙60',True,1],r;assert a['s']['part']==['ideas'] and not a['s']['full'],a
    # 150枚より前の「できた」の紙：残る → 別の人が返信したら届く → 消したら消える
    fin="(JSON.parse(localStorage['ideabox.board']).find(x=>x.id==='p155')||{reps:[]}).reps.length";r=[await pg.evaluate(fin)]
    z=post(155,[{'by':'n:'+'a'*16,'text':'できた','t':now,'k':'g3'},{'by':'n:'+'b'*16,'text':'すごい','t':now+5}]);z['aiSeen']={'u':int(time.time()*1000)//600000*600000};put('board/p155',z);await pg.wait_for_timeout(2000);r.append(await pg.evaluate(fin))
    await pg.evaluate("(async()=>{const F=await import('https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore.js');F.deleteDoc(F.doc(__DB,'board','p155')).catch(()=>{})})()");rest('board/p155',None,'DELETE');await pg.wait_for_timeout(2500);r.append(await pg.evaluate(fin));print('  できたの紙',r);assert r==[1,2,0],r
    # 開いているあいだに：増える・返信・消える（消えたのは枚数の確かめで気づく）
    put('ideas/new2',{**idea(901),'t':int(time.time()*1000)});q['reps'].append({'by':'n:'+'b'*16,'text':'2つ目','t':now+1});put('board/p70',q);await pg.wait_for_timeout(2500)
    r=await pg.evaluate("["+has+"('new2'),JSON.parse(localStorage['ideabox.board']).find(x=>x.id==='p70').reps.length]");print('  開いたまま',r);assert r==[True,2],r
    rest('ideas/new1',None,'DELETE');rest('board/p5',None,'DELETE');await pg.wait_for_timeout(1000);await pg.evaluate("IBS.recheck()");await pg.wait_for_timeout(5000)
    r=await pg.evaluate("["+has+"('new1'),JSON.parse(localStorage['ideabox.board']).some(x=>x.id==='p5')]");print('  消えた（枚数で気づく）',r);assert r==[False,False],r
    # 部員の書き直し・反応・返信が、ルールに通って、時刻も付く
    await pg.evaluate("(async()=>{await IBS.repost({id:'i3',genre:'trouble',mode:'text',text:'書き直した'});const B=IB.club.board(),p=B.find(x=>x.id==='p20');p.rx.like=1;p.reps.push({by:'me',text:'いいね',t:Date.now()});IB.club.save(B)})()");await pg.wait_for_timeout(2500)
    x=rest('ideas/i3')['fields'];y=rest('board/p20')['fields'];ok=['書き直した' in x['ij']['stringValue'],'u' in x,y['rx']['mapValue']['fields']['like'],len(y['reps']['arrayValue']['values']),y['aiSeen']['mapValue']['fields']];print('  書き直し・反応・返信',ok);assert ok[0] and ok[1] and ok[3]==1 and 'u' in ok[4]
    # 2つ目のタブ・自分の投稿
    p2=await c.new_page();t=time.time() # 1つ目が見張っている「無い物」を読んでも、待ちすぎないか
    await openp(p2,0);w=time.time()-t;print('2つ目のタブが開くまで',round(w,1));assert w<20;await p2.wait_for_timeout(9000);await p2.evaluate("document.querySelectorAll('.stc.on').forEach(e=>e.classList.remove('on'));IBS.postIdea({id:'mine9',genre:'trouble',mode:'text',text:'自分の紙'})");await p2.wait_for_timeout(2500)
    r=[await x.evaluate("IBS.admIdeas().filter(x=>x.id==='mine9').map(x=>x.me)[0]") for x in(p2,pg)];print('  2つのタブ（自分の紙）',r);assert r==[True,True],r;await p2.close()
    a=await openp(pg);print('4回目',a);assert not a['s']['full'],a
    # 端末の記録が消えた（ブラウザが片づけた）とき
    await pg.goto(ibtest.U.replace('index.html','credits.html'));await pg.evaluate("indexedDB.databases().then(L=>Promise.all(L.filter(d=>/firestore/.test(d.name)).map(d=>new Promise(r=>{const q=indexedDB.deleteDatabase(d.name);q.onsuccess=q.onerror=q.onblocked=r}))))")
    a=await openp(pg,9000);print('記録が消えた後',a);assert a['n']==min(300,NI) and a['mine']==13,a
    print('errors',[x for x in e if 'ERR_' not in x][:3]);await b.close()
if __name__=='__main__':asyncio.run(main())
