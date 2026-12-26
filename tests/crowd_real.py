# ふだんのテストには入れない（準備は net_real.py と同じ）
# 部員6人が同時に使う：同じ紙に同時に返信・ステッカー、同時に投稿、同時に掲示板へ貼る。1つも消えない・全員の画面で同じになる
import asyncio,json,sys,os,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import net_real as N;from net_real import rest,ibtest,async_playwright
from reads_real import put,post
n=6;R=3
async def main():
  put('board/p0',post(0));[put(f'members/u{i}',{'t':1}) for i in range(n)]
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-proxy-server']);P=[]
    async def op(i):
      c,pg,e,st=await N.ctx(b,f'u{i}');await c.route('**/sky.js*',lambda r:r.fulfill(body='',content_type='text/javascript'));await pg.goto(ibtest.U);await pg.wait_for_function("window.IBS&&IBS.on&&JSON.parse(localStorage['ideabox.board']||'[]').some(x=>x.id==='p0')",timeout=40000);P.append((i,pg,e))
    await asyncio.gather(*map(op,range(n)));print('6人とも開いた')
    act="""async([i,r])=>{const w=new Promise(o=>setTimeout(o,Math.random()*60));await w;IB.club.open('p0');document.querySelector('#rin').value='返信'+i+'-'+r;document.querySelector('#rgo').click();if(r===0)document.querySelector('#stks .stkb').click();
      const x={id:'z'+i+r,genre:'trouble',mode:'text',text:'同時の紙'+i+'-'+r,kind:'mine',t:Date.now()};await IBS.postIdea(x)}"""
    for r in range(R):await asyncio.gather(*[pg.evaluate(act,[i,r]) for i,pg,e in P]);await asyncio.sleep(1.2)
    for k in range(20):
      await asyncio.sleep(1);d=rest('board/p0')['fields'];T=[x['mapValue']['fields']['text']['stringValue'] for x in d['reps']['arrayValue'].get('values',[])];mine=[x for x in T if x.startswith('返信')];rx={k:int(v.get('integerValue',0)) for k,v in d['rx']['mapValue'].get('fields',{}).items()}
      I=sum('同時の紙' in json.dumps(x['fields']['ij']['stringValue'],ensure_ascii=False) for x in rest('ideas?pageSize=200').get('documents',[]))
      if len(mine)==n*R and I==n*R:break
    print('返信',len(mine),'/',n*R,'重なり',len(mine)-len(set(mine)),'ステッカー',rx,'紙',I,'/',n*R);await asyncio.sleep(3)
    S=[await pg.evaluate("(()=>{const p=JSON.parse(localStorage['ideabox.board']).find(x=>x.id==='p0');return [p.reps.filter(r=>/^返信/.test(r.text)).length,p.rx.like||0,IBS.admIdeas().filter(x=>/同時の紙/.test(x.idea.text)).length]})()") for i,pg,e in P];print('みんなの画面',S);E=[e for i,pg,e in P if e];print('errors',E)
    assert len(mine)==len(set(mine))==n*R and I==n*R and sum(rx.values())>=n and all(s==S[0] for s in S) and S[0][0]==n*R,S
    print('OK');await b.close()
if __name__=='__main__':asyncio.run(main())
