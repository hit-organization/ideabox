# 匿名の守り：紙・部室・キャラ・票に「だれの物か」が残らないこと、自分の物は今まで通り扱えること、うつしかえ、前のルールでも動くこと
import asyncio,json
from ibtest import *
from playwright.async_api import async_playwright
T=1798100000000
def ij(i,t): return json.dumps({'id':i,'genre':'ideal','mode':'text','text':t,'date':'x'})
def D(*u): return [[f'members/{x}',{'t':1}] for x in u]
OLD=[['ideas/i1',{'ij':ij('i1','前の紙'),'genre':'ideal','by':'memberone','t':T}],['ideas/i2',{'ij':ij('i2','人の紙'),'genre':'ideal','by':'membertwo','t':T-1}],
 ['board/b1',{'key':'i1','ij':ij('i1','前の紙'),'by':'u:memberone','t':T,'rx':{'like':2},'aiSeen':{},'reps':[{'by':'u:membertwo','text':'返信1','t':T+1},{'by':'c:g','text':'AI','t':T+2},{'by':'u:membertwo','text':'返信2','t':T+3},{'by':'u:memberone','text':'試した','t':T+4,'k':'g1'}]}],
 ['board/b2',{'key':'i2','ij':ij('i2','人の紙'),'by':'u:membertwo','t':T-1,'rx':{},'aiSeen':{},'reps':[]}],
 ['chars/c1',{'id':'c1','name':'キャラ','by':'memberone','t':1,'likes':['ideal'],'p':'x','st':'x','freq':0,'tone':'hot'}],
 ['votes/2026-1_memberone',{'m':'2026-1','pid':'b1','by':'memberone','t':5}],['votes/2026-1_membertwo',{'m':'2026-1','pid':'b1','by':'membertwo','t':5}],
 ['elec/yaru_2026-1_memberone',{'m':'2026-1','by':'memberone','t':5}],['aifuse/f',{'by':'memberone','ideas':[],'pitch':'x','t':1}]]
OPEN="JSON.stringify([...__MOCK.docs].filter(([k])=>/^(ideas|board|chars|votes|elec|aifuse|wd)\\//.test(k)))"
GET="k=>__MOCK.docs.get(k)"
async def ready(pg): await enter(pg);await pg.wait_for_function("window.IBS&&IBS.on&&IBS.pool");await pg.wait_for_timeout(400)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    # 新しい形で書く
    c,pg,er=await mk(b,'memberone',D('memberone')+[['ideas/x9',{'ij':ij('x9','人の紙'),'genre':'ideal','t':T}],['board/z1',{'key':'x9','ij':ij('x9','人の紙'),'by':'n:zzzzzzzzzzzz','t':T,'rx':{},'reps':[],'aiSeen':{}}],['board/z2',{'key':'x8','ij':ij('x8','別の紙'),'by':'n:yyyyyyyyyyyy','t':T,'rx':{},'reps':[],'aiSeen':{}}]])
    await ready(pg);assert await pg.evaluate("IBS.anonOK()")
    await pg.evaluate("""async()=>{await IBS.postIdea({id:'n1',genre:'ideal',mode:'text',text:'新しい紙'});await IBS.say('x9','いいね');
      const B=JSON.parse(localStorage['ideabox.board']);for(const i of ['z1','z2']){const q=B.find(x=>x.id===i);q.reps.push({by:'me',text:'へんじ',t:1});q.reps.push({by:'me',text:'へんじ2',t:2})}
      B.unshift({id:'n1',key:'n1',idea:{id:'n1',genre:'ideal',mode:'text',text:'新しい紙'},by:'me',t:Date.now(),rx:{},reps:[],aiSeen:{},mine:{}});IBS.boardSaved(B);
      IBS.charsSaved([{id:'k1',name:'子',by:'memberone',likes:['ideal'],freq:0,tone:'hot'}]);await IBS.vote('2027-1','n1');await IBS.vote('2027-1','z1');await IBS.yaru('2026-11')}""")
    await pg.wait_for_timeout(900);o=await pg.evaluate(OPEN);assert 'memberone' not in o,o
    z=await pg.evaluate("['z1','z2'].map(k=>__MOCK.docs.get('board/'+k).reps.map(r=>r.by).filter(x=>!x.startsWith('c:')))")
    assert len(z[0])==2 and z[0][0]==z[0][1] and z[1][0]==z[1][1] and z[0][0]!=z[1][0],z   # 紙の中では同じ、別の紙では別
    v=await pg.evaluate("[...__MOCK.docs].filter(([k])=>k.startsWith('votes/')).map(x=>x[1])");assert v==[{'m':'2027-1','pid':'z1'}],v
    assert await pg.evaluate("IBS.isShared('n1')&&!IBS.isShared('x9')&&IBS.pool().length===1&&IBS.yaruMe('2026-11')&&IBS.yaruN('2026-11')===1&&IBS.canSay('x9')&&!IBS.canSay('n1')")
    L=await pg.evaluate("JSON.parse(localStorage['ideabox.board']).find(x=>x.id==='n1').by");assert L=='u:memberone',L   # 自分の画面では自分の紙
    await pg.evaluate("async()=>{await IBS.unpostIdea('n1');await IBS.unpostBoard('n1');IBS.charsSaved([])}");await pg.wait_for_timeout(300)
    assert await pg.evaluate("!['ideas/n1','board/n1','chars/k1','own/i_n1','own/c_k1'].some(k=>__MOCK.docs.has(k))&&![...__MOCK.docs.keys()].some(k=>k.startsWith('own/b_n1'))")
    assert not er,er;await c.close()
    # 届いた一言は、書いた人だけが開ける場所から読む
    c,pg,er=await mk(b,'memberone',D('memberone')+[['ideas/i1',{'ij':ij('i1','紙'),'genre':'ideal','t':T}],['own/i_i1',{'p':'memberone','c':'i','k':'i1'}],['wd/i1/w/r1',{'x':'すてき','t':3}]]);await ready(pg)
    w=await pg.evaluate("IBS.words()");assert len(w)==1 and w[0]['x']=='すてき' and w[0]['k']=='i1',w
    await pg.evaluate("IBS.wordDone(IBS.words()[0])");await pg.wait_for_timeout(200);assert not await pg.evaluate("__MOCK.docs.has('wd/i1/w/r1')");assert not er,er;await c.close()
    # うつしかえ：中身・返信・反応・票の数はそのまま、印だけ外れる
    c,pg,er=await mk(b,'memberone',D('memberone')+[['admins/memberone',{'t':1}]]+OLD);await ready(pg)
    nm=await pg.evaluate("JSON.parse(localStorage['ideabox.board']).map(p=>p.id+p.by+p.reps.map(r=>r.by))");assert 'membertwo' not in str(nm),nm
    await pg.evaluate("location.hash='#kanri'");await pg.wait_for_selector('#axAN');await pg.click('#axAN');await pg.wait_for_function("/件をうつす/.test(document.querySelector('#axAN').textContent)")
    n=await pg.inner_text('#axAN');assert n.startswith('9件'),n
    await pg.evaluate("document.querySelector('#axAN').scrollIntoView({block:'center'})");await pg.screenshot(path=OUT+'/anon_admin.png')
    await pg.click('#axAN');await pg.get_by_role('button',name='うつす',exact=True).click();await pg.wait_for_function("/うつし終わって/.test(document.querySelector('#admw').textContent)")
    o=await pg.evaluate(OPEN);assert 'memberone' not in o and 'membertwo' not in o,o
    B=await pg.evaluate(GET,'board/b1');R=B['reps'];assert [r['text'] for r in R]==['返信1','AI','返信2','試した'] and R[0]['by']==R[2]['by']!=R[3]['by']==B['by'] and R[1]['by']=='c:g' and R[3]['k']=='g1' and B['rx']=={'like':2},B
    await pg.evaluate("IBS.yaruMe('2026-1')");await pg.wait_for_timeout(200)
    assert await pg.evaluate("IBS.isShared('i1')&&!IBS.isShared('i2')&&IBS.yaruMe('2026-1')&&IBS.yaruN('2026-1')===1&&[...__MOCK.docs.keys()].filter(k=>k.startsWith('votes/')).length===2&&(IBS.elecC('2026-1'),true)");await pg.wait_for_timeout(400)
    await pg.wait_for_function("IBS.voteCount('2026-1','b1')===2&&IBS.myVote('2026-1')==='b1'&&(await_=>JSON.parse(localStorage['ideabox.board']).find(x=>x.id==='b1').by==='u:memberone')()")
    assert await pg.evaluate("async()=>(await IBS.anonLeft()).length")==0;assert not er,er;await c.close()
    # コンソールのルールが前のままでも、前の形で動く
    c,pg,er=await mk(b,'memberone',D('memberone')+OLD);await c.add_init_script("window.__OLDRULES=1");await ready(pg);assert not await pg.evaluate("IBS.anonOK()")
    await pg.evaluate("async()=>{await IBS.postIdea({id:'n1',genre:'ideal',mode:'text',text:'紙'});await IBS.vote('2027-1','b1')}");await pg.wait_for_timeout(200)
    assert (await pg.evaluate(GET,'ideas/n1'))['by']=='memberone' and (await pg.evaluate(GET,'votes/2027-1_memberone'))['by']=='memberone'
    await pg.evaluate("()=>{const B=JSON.parse(localStorage['ideabox.board']);B.find(x=>x.id==='b2').reps.push({by:'me',text:'前',t:9});IBS.boardSaved(B)}");await pg.wait_for_timeout(300)
    assert any(r['text']=='前' for r in (await pg.evaluate(GET,'board/b2'))['reps']),'前のルールで返信が消えた'
    await c.close()
    # つながる前に管理画面を開いても、つながったら切り替わる
    c,pg,er=await mk(b,'memberone',D('memberone')+[['admins/memberone',{'t':1}]])
    async def slow(r): await asyncio.sleep(3);await r.fallback()
    await c.route('**/firebase-firestore.js',slow);await pg.goto(U+'#kanri',wait_until='commit');await pg.wait_for_function("/つないでいます/.test(document.querySelector('#admw')?.textContent)");await pg.wait_for_selector('#axAN',timeout=15000)
    print('errors',er);await b.close()
asyncio.run(main())
