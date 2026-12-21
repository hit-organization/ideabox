/* 知王伝 新モード「神々の試練」
   本体（index.html）の上にかぶせる層。ホーム・対戦・結果の3画面をこのファイルで描く。
   ・はじめの画面は「挑む」1つ。12柱を順に倒していく勝ち抜き。
   ・問題が出たら4つから選ぶだけ。当てれば神に（速いほど大きく）、外せば自分にダメージ。答えたら自動で次へ。
   ・神ごとに妨害（MOVの技名）がある。
   ・勝つと神から「お題」。IDEA BOXの中で遊んでいれば、そのまま投稿画面へ。
   保存：進み具合は chiouden.nx.v1。勝ち負けと解いた問題は本体の records / history にも書く
   （博物館・称号・IDEA BOXのメダル（chioPay）がそのまま動くように）。 */
(()=>{
/* 公開スイッチ：false の間は、試し用アドレス（?nx=1）を一度開いた端末だけ新モードになる。?nx=0 で元に戻す。
   部員全員に公開するときは true にする。 */
const NX_PUBLIC=true;
try{if(/[?&]nx=1/.test(location.search))localStorage.setItem('chiouden.nx.on','1');if(/[?&]nx=0/.test(location.search))localStorage.removeItem('chiouden.nx.on')}catch(e){}
if(!NX_PUBLIC&&(()=>{try{return localStorage.getItem('chiouden.nx.on')!=='1'}catch(e){return true}})())return;
const NX_KEY='chiouden.nx.v1';
const ORDER=[1,8,5,11,3,7,10,9,6,2,4,0];
const TURNS=8,TIME=12,HIT=20,SPEED=15,HURT=25;
const NXP=(()=>{try{return parent!==window&&parent.IB?parent:null}catch(e){return null}})();
const load=()=>{try{const o=JSON.parse(localStorage.getItem(NX_KEY)||'{}');return {stage:o.stage|0,loop:o.loop|0,beaten:Array.isArray(o.beaten)?o.beaten:[],best:o.best|0}}catch(e){return {stage:0,loop:0,beaten:[],best:0}}};
let nx=load();const save=()=>{try{localStorage.setItem(NX_KEY,JSON.stringify(nx))}catch(e){}};

/* 神ごとの妨害（偶数番目の問題）。名前は各神の技名から */
const CURSE=[
 {k:'bolt',d:'選択肢の1つが雷で隠れる'},
 {k:'wave',d:'途中で選択肢の並びが入れ替わる'},
 {k:'hell',d:'外したときのダメージが大きい'},
 {k:'stagger',d:'選択肢が1つずつ遅れて現れる'},
 {k:'haste',d:'制限時間が半分になる'},
 {k:'quake',d:'選択肢が揺れ続ける'},
 {k:'mirror',d:'選択肢の文字が左右反転する'},
 {k:'dark',d:'問題文が闇から少しずつ現れる'},
 {k:'storm',d:'選択肢が嵐で傾き、散らばる'},
 {k:'moon',d:'選択肢が1つずつしか照らされない'},
 {k:'scale',d:'当てても外しても、ダメージが2倍'},
 {k:'sun',d:'まぶしい光で、2つの選択肢が読みにくい'}];
const cName=i=>MOV[i][1];

/* 勝つともらえるお題（神の領分 × 大学生活） */
const ORACLE=[
 ['部やサークルの「決めごと」が一瞬で決まる仕組みを考えよ','雷のように一瞬で人を集める方法は？','キャンパスで「王様」気分になれる特権を1つ作るなら？'],
 ['水・雨・海をつかって、大学の困りごとを1つ解決せよ','地震や災害のとき、学生が本当に困ることを解決せよ','人やモノの「流れ」をよくするアイデアを出せ'],
 ['捨てられていく物（落とし物・廃棄）に第二の人生を与えよ','夜おそくまで残る学生のためのサービスを考えよ','「終わったもの」（卒業・引退）を価値に変える方法は？'],
 ['勉強のやる気が自然に続く仕組みを考えよ','テスト前の「作戦会議」を助ける道具を作れ','チームで作業するときのモヤモヤを減らす工夫は？'],
 ['知りたいことに5秒でたどり着ける仕組みを考えよ','先輩の知恵を後輩に残すアイデアを出せ','どうしても身につけたいスキルを、最短で手に入れる方法は？'],
 ['体力を使う作業を楽にする道具を考えよ','だれかを「守る」サービスを1つ作れ','重い荷物（教科書・機材）の問題を解決せよ'],
 ['いつもの常識を1つ逆さまにした商売を考えよ','いたずら心で人を笑顔にするアイデアを出せ','「変身」できるもの（服・部屋・道具）を考えよ'],
 ['家にこもりがちな人が外に出たくなる仕掛けを作れ','光や明かりを使ったアイデアを出せ','朝が苦手な学生を救え'],
 ['荒れた天気の日を、むしろ楽しくするアイデアは？','やっかいごと（雑用・苦手な付き合い）を退治する方法を考えよ','イライラを力に変えるサービスを作れ'],
 ['夜の大学・夜の街の過ごし方を変えよ','眠りや休みをよくするアイデアを出せ','静かな人が活躍できる場を作れ'],
 ['迷っている新入生を導く仕組みを考えよ','がんばりが公平に認められる仕組みを作れ','選ぶのに迷う時間（ランチ・授業選び）を減らせ'],
 ['ゼロから何かを「つくる」人を応援するサービスを考えよ','毎日のくり返しを楽しくする仕掛けを作れ','エネルギー（電気・体力）を節約するアイデアを出せ']];

const sfx=(id,v=.6)=>{try{if(state.sound&&state.seOn!==false)sound6.fx(id,v)}catch(e){}};
const godAt=s=>ORDER[s%12];
const hpMax=(stage,loop)=>100+stage*8+loop*40;
let m=null,timers=[];
const later=(f,t)=>{const id=setTimeout(f,t);timers.push(id);return id};
const clearT=()=>{timers.forEach(clearTimeout);timers=[]};

/* ---------- 問題えらび ---------- */
function pickQs(stage,loop){
 const want=loop>0?[2,3]:stage<3?[1]:stage<9?[1,2]:[2,3];
 const pool=DATA.questions.filter(q=>want.includes(q.d)&&!q.media&&!q.visual);
 const seen=new Set(state.history.map(h=>h.id));
 const a=shuffle(pool.filter(q=>!seen.has(q.id))),b=shuffle(pool.filter(q=>seen.has(q.id)));
 const src=a.length>=TURNS*2?a:a.concat(b),out=[];let last=-1;
 while(out.length<TURNS&&src.length){let j=src.findIndex(q=>q.g!==last);const q=src.splice(j<0?0:j,1)[0];out.push(q);last=q.g}
 return out.map(q=>{const o=shuffle(q.options);return {...q,options:o,a:o.indexOf(q.options[0])}});
}

/* ---------- 画面 ---------- */
const btn=(t,a,c='')=>`<button class="${c}" onclick="${a}">${t}</button>`;
const bar=(v,max,c)=>`<div class="nx-hp ${c}"><i style="width:${Math.max(0,v/max*100)}%"></i></div>`;
function ladder(){return `<ol class="nx-ladder" aria-label="12柱の進み具合">${ORDER.map((g,s)=>{const done=nx.loop>0||s<nx.stage,cur=s===nx.stage;return `<li class="${done?'done':''}${cur?' cur':''}" title="${GN[g]}"><img src="${GOD.portraits[g]}" alt=""></li>`}).join('')}</ol>`}
function home(){
 const g=godAt(nx.stage);
 return `<section class="nx nx-home" style="--gc:${GCOL[g]}">
 <div class="nx-stagebg" style="background-image:url('${GOD.stages[g]}')"></div>
 <header class="nx-top"><img class="nx-logo" src="${GOD.logo}" alt="知王伝">${btn(state.sound?'音あり':'音なし','nxSound()','nx-chip')}</header>
 <div class="nx-hero">
  <img class="nx-body" src="${GOD.bodies[g]}" alt="">
  <div class="nx-hero-txt">
   <p class="nx-kicker">${nx.loop?`${nx.loop+1}周目　`:''}第${nx.stage+1}の試練</p>
   <h1>${GN[g]}</h1>
   <p class="nx-curse">${cName(g)}<span>${CURSE[g].d}</span></p>
   ${btn('挑む','nxStart()','nx-go')}
  </div>
 </div>
 ${ladder()}
 <nav class="nx-links">${btn('博物館・図鑑',"go('museum')")}${btn('自由対戦',"go('mode')")}${btn('設定',"go('settings')")}</nav>
</section>`}

function battle(){
 const g=m.god;
 return `<section class="nx nx-battle" style="--gc:${GCOL[g]}">
 <div class="nx-stagebg" style="background-image:url('${GOD.stages[g]}')"></div>
 <header class="nx-bhead">
  <div class="nx-side god"><span>${GN[g]}</span>${bar(m.hpG,m.hpGMax,'god')}</div>
  ${btn('やめる','nxQuit()','nx-chip')}
 </header>
 <div class="nx-arena"><img class="nx-body" id="nxBody" src="${GOD.bodies[g]}" alt=""><div class="nx-pop" id="nxPop"></div><div class="nx-banner" id="nxBanner" hidden></div></div>
 <div class="nx-card" id="nxCard" onclick="nxSkip(event)"></div>
 <footer class="nx-me"><div class="nx-side me"><span>あなた</span>${bar(m.hpP,100,'me')}</div><ol class="nx-pips" id="nxPips"></ol></footer>
</section>`}

function result(){
 const r=m.res,g=m.god,win=r.win;
 const or=ORACLE[g][r.oracle];
 return `<section class="nx nx-result ${win?'win':'lose'}" style="--gc:${GCOL[g]}">
 <div class="nx-stagebg" style="background-image:url('${GOD.stages[g]}')"></div>
 <div class="nx-res-in">
  <img class="nx-body" src="${GOD.bodies[g]}" alt="">
  <h1>${win?'勝利':'敗北'}</h1>
  <p class="nx-res-why">${win?(m.cleared?'12柱すべてを倒した。あなたこそ知王。':`${GN[g]}を打ち倒した`):r.why}</p>
  ${win&&NXP?`<p class="nx-medal">メダル +5${r.first?'　初めて倒した神 +15':''}</p>`:''}
  ${win?`<div class="nx-oracle"><small>${GN[g]}の神託</small><p>${E(or)}</p>
   ${NXP?btn('このお題で投稿する<small>メダル +10</small>','nxOracle()','nx-go blue'):''}</div>`:''}
  <nav class="nx-res-btns">${win?btn(m.cleared?'2周目へ':'次の神へ','nxStart()',NXP?'nx-sub':'nx-go'):btn('もう一度','nxStart()','nx-go')}${btn('もどる',"nxHome()",'nx-text')}</nav>
 </div></section>`}

const VIEWS={nxHome:home,nxBattle:battle,nxResult:result};

/* ---------- 対戦 ---------- */
window.nxStart=()=>{
 const stage=nx.stage,loop=nx.loop,g=godAt(stage);
 m={id:'nx'+Date.now(),stage,loop,god:g,hpGMax:hpMax(stage,loop),hpG:hpMax(stage,loop),hpP:100,turn:0,qs:pickQs(stage,loop),log:[],phase:'answer'};
 sfx('ui_ready',.7);go('nxBattle');
};
const cursed=()=>m.loop>0?m.turn>=1:m.turn%2===1;
function paintTop(){
 const s=document.querySelector('.nx-battle');if(!s)return;
 s.querySelector('.nx-side.god .nx-hp i').style.width=Math.max(0,m.hpG/m.hpGMax*100)+'%';
 s.querySelector('.nx-side.me .nx-hp i').style.width=Math.max(0,m.hpP)+'%';
 document.getElementById('nxPips').innerHTML=Array.from({length:TURNS},(_,i)=>{const r=m.log[i];return `<li class="${r?(r.correct?'ok':'ng'):i===m.turn?'now':''}"></li>`}).join('');
}
function turnStart(){
 clearT();if(state.screen!=='nxBattle')return;
 const q=m.qs[m.turn];if(!q){end();return}
 m.phase='answer';m.q=q;m.curse=cursed()?CURSE[m.god].k:null;
 paintTop();
 const k=m.curse,t=k==='haste'?6:TIME,card=document.getElementById('nxCard');m.limit=t;
 const cls=['quake','mirror','moon','storm','stagger'].filter(x=>x===k).join(' ');
 card.innerHTML=`<p class="nx-genre">${E(G[q.g])}</p>
 <p class="nx-q${k==='dark'?' nx-reveal':''}">${E(q.text)}</p>
 <div class="nx-timer"><i style="animation-duration:${t}s"></i></div>
 <div class="nx-opts ${cls}" id="nxOpts">${q.options.map((o,i)=>`<button class="nx-opt" data-i="${i}" onclick="nxAns(${i})"><span>${E(o)}</span></button>`).join('')}</div>
 <p class="nx-exp" id="nxExp"></p>`;
 m.t0=performance.now();
 const opts=[...document.querySelectorAll('.nx-opt')];
 if(k)announce();
 if(k==='bolt'){const v=opts[Math.floor(Math.random()*4)];v.classList.add('bolted');document.querySelector('.nx-battle').classList.add('flash');later(()=>v.classList.remove('bolted'),4000)}
 if(k==='wave'){later(()=>{const box=document.getElementById('nxOpts');if(!box||m.phase!=='answer')return;box.classList.add('waving');const ord=shuffle([0,1,2,3]);opts.forEach((o,i)=>o.style.order=ord[i]);sfx('ui_wheel',.4)},3500)}
 if(k==='moon'){let n=0;const tick=()=>{if(m.phase!=='answer')return;opts.forEach((o,i)=>o.classList.toggle('lit',i===n%4));n++;later(tick,1000)};tick()}
 if(k==='sun'){shuffle([0,1,2,3]).slice(0,2).forEach(i=>opts[i].classList.add('glare'))}
 if(k==='storm'){opts.forEach(o=>{o.style.setProperty('--r',(Math.random()*10-5).toFixed(1)+'deg');o.style.setProperty('--x',(Math.random()*24-12).toFixed(0)+'px')})}
 if(k==='stagger'){opts.forEach((o,i)=>o.style.animationDelay=(i*1.1)+'s')}
 later(()=>nxAns(-1),t*1000);
 later(()=>{if(m.phase==='answer')sfx('ui_countdown',.45)},(t-3)*1000);
}
function announce(){
 const b=document.getElementById('nxBanner');if(!b)return;
 b.innerHTML=`<b>${cName(m.god)}</b>`;b.hidden=false;b.classList.remove('in');void b.offsetWidth;b.classList.add('in');
 document.getElementById('nxBody')?.classList.add('cast');
 sfx('move_'+R06PAD(m.god)+'_1',.55);
 later(()=>{b.hidden=true;document.getElementById('nxBody')?.classList.remove('cast')},1500);
}
window.nxAns=i=>{
 if(!m||m.phase!=='answer')return;clearT();m.phase='reveal';
 const q=m.q,ok=i===q.a,el=(performance.now()-m.t0)/1000,mul=m.curse==='scale'?2:1;
 let dmg=0,loss=0,fast=false;
 if(ok){const left=Math.max(0,1-el/m.limit);fast=left>.6;dmg=Math.round((HIT+SPEED*left)*mul);m.hpG=Math.max(0,m.hpG-dmg)}
 else{loss=Math.round(HURT*(m.curse==='hell'?1.4:1)*mul);m.hpP=Math.max(0,m.hpP-loss)}
 const rec={...q,pick:i<0?null:i,correct:ok,winner:ok?'player':'cpu',elapsed:i<0?null:el,at:Date.now(),matchId:m.id,mode:'cpu'};
 m.log.push(rec);try{state.history.unshift(rec)}catch(e){}
 document.querySelectorAll('.nx-opt').forEach(o=>{const j=+o.dataset.i;o.disabled=true;o.classList.remove('bolted','glare','lit');if(j===q.a)o.classList.add('right');else if(j===i)o.classList.add('wrong')});
 document.getElementById('nxOpts')?.classList.remove('quake','mirror','moon','storm','stagger');
 const pop=document.getElementById('nxPop'),body=document.getElementById('nxBody'),sec=document.querySelector('.nx-battle');
 pop.className='nx-pop '+(ok?'hit':'hurt');pop.innerHTML=ok?`<b>${dmg}</b>${fast?'<span>速攻</span>':''}`:`<b>${loss}</b><span>${i<0?'時間切れ':''}</span>`;
 void pop.offsetWidth;pop.classList.add('show');
 if(ok)body?.classList.add('hit');else sec.classList.add('hurt');
 sfx(ok?(m.hpG<=0?'ui_ko':'ui_correct'):i<0?'ui_timeout':'ui_wrong',.6);
 if(ok&&fast)sfx('move_'+R06PAD(m.god)+'_0',.35);
 paintTop();
 if(!ok){const x=document.getElementById('nxExp');x.textContent=q.explanation||'';x.classList.add('on')}
 later(()=>{body?.classList.remove('hit');sec?.classList.remove('hurt')},700);
 later(nxNext,ok?1500:3200);
};
window.nxSkip=e=>{if(m&&m.phase==='reveal'&&!e.target.closest('.nx-chip'))nxNext()};
window.nxNext=()=>{if(!m||m.phase!=='reveal')return;clearT();m.turn++;if(m.hpG<=0||m.hpP<=0||m.turn>=TURNS){end();return}turnStart()};
function end(){
 clearT();const win=m.hpG<=0;
 const why=m.hpP<=0?'体力が尽きた':`${GN[m.god]}は倒れなかった`;
 const first=win&&(()=>{try{return !(NXP.IB.medal.get().chioBeat||[]).includes(m.god)}catch(e){return false}})();
 m.res={win,why,first,oracle:Math.floor(Math.random()*3)};
 const best=m.log.reduce((a,x)=>{a.c=x.correct?a.c+1:0;a.b=Math.max(a.b,a.c);return a},{c:0,b:0}).b;
 try{state.records.unshift({id:m.id,at:Date.now(),mode:'cpu',p:win?1:0,c:win?0:1,goal:1,total:m.log.length,best,player:state.p??0,opponent:m.god,cpu:Math.min(4,Math.floor(m.stage/3)+m.loop),time:TIME,style:'nx',log:m.log.slice()});}catch(e){}
 try{checkAwards()}catch(e){}
 try{saveTrial()}catch(e){}
 if(win){if(!nx.beaten.includes(m.god))nx.beaten.push(m.god);nx.stage++;if(nx.stage>=12){nx.stage=0;nx.loop++;m.cleared=true}nx.best=Math.max(nx.best,nx.loop*12+nx.stage)}
 save();
 m.phase='done';go('nxResult');
}
window.nxQuit=()=>{if(!m)return;if(m.phase!=='done'&&!confirm('対戦をやめますか？（負けにはなりません）'))return;clearT();m=null;go('nxHome')};
window.nxHome=()=>{clearT();go('nxHome')};
window.nxSound=()=>{state.sound=!state.sound;try{saveTrial()}catch(e){}render()};
window.nxOracle=()=>{
 if(!m||!m.res)return;const t=ORACLE[m.god][m.res.oracle];
 try{NXP.IB.chioOracle?NXP.IB.chioOracle(`${GN[m.god]}の神託「${t}」`):NXP.IB.openPost(t)}catch(e){}
};

/* ---------- 本体の描画にわりこむ ---------- */
const oldRender=render;
render=function(){
 const game=document.getElementById('game');
 if(state.screen==='title')state.screen='nxHome';
 const v=VIEWS[state.screen];
 if(!v){game.classList.remove('nx-on');document.body.classList.remove('nx-mode');return oldRender()}
 if(state.screen!=='nxBattle')clearT();
 game.classList.add('nx-on');document.body.classList.add('nx-mode');
 game.innerHTML=v();game.dataset.screen=state.screen;
 if(state.screen==='nxBattle')turnStart();
 try{syncMusic()}catch(e){}
};
const oldPlan=audio6Plan;
audio6Plan=function(){
 const s=state.screen;if(!VIEWS[s])return oldPlan();
 if(!state.sound||state.bgmOn===false)return null;
 const c=(id,tag)=>({id,key:id+':'+tag,rate:1,duck:1});
 if(s==='nxBattle'&&m)return c('g'+R06PAD(m.god),'nx:'+m.id);
 if(s==='nxResult'&&m&&m.res)return c(m.res.win?'win':'lose','nx:'+m.id);
 return c('title','menu');
};
document.addEventListener('keydown',e=>{
 if(!VIEWS[state.screen]||e.target.matches('input,textarea'))return;
 if(state.screen==='nxBattle'&&m){
  if(m.phase==='answer'&&/^[1-4]$/.test(e.key)){e.preventDefault();const want=+e.key-1;const o=[...document.querySelectorAll('.nx-opt')].sort((a,b)=>{const k=o=>o.style.order!==''?+o.style.order:+o.dataset.i;return k(a)-k(b)})[want];if(o)o.click()}
  else if(m.phase==='reveal'&&(e.key==='Enter'||e.key===' ')){e.preventDefault();nxNext()}
  e.stopImmediatePropagation();
 }
},true);
window.nxState=()=>({m,nx});/* テスト用（中身を見るだけ） */
state.screen='nxHome';render();
})();
