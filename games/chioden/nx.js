/* 知王伝 新モード「神々の試練」
   本体（index.html）の上にかぶせる層。ホーム・対戦・結果の3画面をこのファイルで描く。
   ・はじめの画面は「挑む」1つ。12柱を順に倒していく勝ち抜き。
   ・答える前に「自信（小・中・大）」を選ぶ。当てれば神に、外せば自分にダメージ。
   ・神ごとに妨害（MOVの技名）がある。
   ・勝つと神から「お題」。IDEA BOXの中で遊んでいれば、そのまま投稿画面へ。
   保存：進み具合は chiouden.nx.v1。勝ち負けと解いた問題は本体の records / history にも書く
   （博物館・称号・IDEA BOXのメダル（chioPay）がそのまま動くように）。 */
(()=>{
/* 公開スイッチ：false の間は、試し用アドレス（?nx=1）を一度開いた端末だけ新モードになる。?nx=0 で元に戻す。
   部員全員に公開するときは true にする。 */
const NX_PUBLIC=false;
try{if(/[?&]nx=1/.test(location.search))localStorage.setItem('chiouden.nx.on','1');if(/[?&]nx=0/.test(location.search))localStorage.removeItem('chiouden.nx.on')}catch(e){}
if(!NX_PUBLIC&&(()=>{try{return localStorage.getItem('chiouden.nx.on')!=='1'}catch(e){return true}})())return;
const NX_KEY='chiouden.nx.v1';
const ORDER=[1,8,5,11,3,7,10,9,6,2,4,0];
const TURNS=8,TIME=15,BET={s:10,m:20,l:35},BETN={s:'小',m:'中',l:'大'};
const NXP=(()=>{try{return parent!==window&&parent.IB?parent:null}catch(e){return null}})();
const load=()=>{try{const o=JSON.parse(localStorage.getItem(NX_KEY)||'{}');return {stage:o.stage|0,loop:o.loop|0,beaten:Array.isArray(o.beaten)?o.beaten:[],help:!!o.help,best:o.best|0}}catch(e){return {stage:0,loop:0,beaten:[],help:false,best:0}}};
let nx=load();const save=()=>{try{localStorage.setItem(NX_KEY,JSON.stringify(nx))}catch(e){}};

/* 神ごとの妨害。名前は各神の技名から */
const CURSE=[
 {k:'bolt',d:'雷が落ちて、選択肢の1つが4秒間見えなくなる'},
 {k:'wave',d:'4秒たつと、波で選択肢の並びが入れ替わる'},
 {k:'hell',d:'外したときのダメージが1.5倍になる'},
 {k:'seal',d:'自信「大」が封じられる'},
 {k:'haste',d:'制限時間が半分（7秒）になる'},
 {k:'quake',d:'選択肢がずっと揺れている'},
 {k:'mirror',d:'選択肢の文字が左右反転する'},
 {k:'dark',d:'問題文が闇に隠れ、答えるときに少しずつ見えてくる'},
 {k:'rage',d:'自信は「大」しか選べない'},
 {k:'moon',d:'月明かりで、選択肢が1つずつしか見えない'},
 {k:'scale',d:'自信を天秤が勝手に決める（答えたあとに分かる）'},
 {k:'sun',d:'まぶしい光で、2つの選択肢がしばらく読みにくい'}];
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
const clearT=()=>{timers.forEach(clearTimeout);timers=[];if(m&&m.raf)cancelAnimationFrame(m.raf)};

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
const bar=(v,max,c)=>`<div class="nx-hp ${c}"><i style="width:${Math.max(0,v/max*100)}%"></i><b>${Math.max(0,Math.round(v))}</b></div>`;
function ladder(){return `<ol class="nx-ladder" aria-label="12柱の進み具合">${ORDER.map((g,s)=>{const done=nx.loop>0||s<nx.stage,cur=s===nx.stage;return `<li class="${done?'done':''}${cur?' cur':''}" title="${GN[g]}"><img src="${GOD.portraits[g]}" alt="">${done?'<span>✓</span>':''}</li>`}).join('')}</ol>`}
function home(){
 const g=godAt(nx.stage),c=CURSE[g];
 return `<section class="nx nx-home" style="--gc:${GCOL[g]}">
 <div class="nx-stagebg" style="background-image:url('${GOD.stages[g]}')"></div>
 <header class="nx-top"><img class="nx-logo" src="${GOD.logo}" alt="知王伝"><div class="nx-top-r">${btn(state.sound?'音 ON':'音 OFF','nxSound()','nx-chip')}</div></header>
 <div class="nx-hero">
  <div class="nx-hero-txt">
   <p class="nx-kicker">${nx.loop?`${nx.loop+1}周目 ・ `:''}第${nx.stage+1}の試練 <small>/ 12</small></p>
   <h1>${GN[g]}</h1>
   <p class="nx-myth">${MYTH[g]} ・ ${DOMAIN[g]}</p>
   <div class="nx-curse"><b>妨害「${cName(g)}」</b><span>${c.d}</span></div>
   ${btn('挑む','nxStart()','nx-go')}
   <p class="nx-rule">8問以内に、神の体力 ${hpMax(nx.stage,nx.loop)} を削りきれ</p>
  </div>
  <img class="nx-body" src="${GOD.bodies[g]}" alt="">
 </div>
 ${ladder()}
 <nav class="nx-links">${btn('遊び方','nxHelp()')}${btn('博物館・図鑑',"go('museum')")}${btn('自由対戦',"go('mode')")}${btn('設定',"go('settings')")}</nav>
</section>${nxHelpHTML()}`}

function nxHelpHTML(){return `<div class="nx-help" ${state.nxHelp?'':'hidden'} role="dialog" aria-label="遊び方"><div class="nx-help-in">
 <h2>遊び方</h2>
 <ol><li><b>問題を読んで、自信を選ぶ</b><span>小 10 ／ 中 20 ／ 大 35</span></li>
 <li><b>4つから答えを選ぶ</b><span>制限時間は15秒</span></li>
 <li><b>当てれば神に、外せば自分にダメージ</b><span>連続で当てるとダメージが増える</span></li></ol>
 <p>8問のうちに神の体力を0にすれば勝ち。偶数番目の問題では、神が<b>妨害</b>してくる。</p>
 ${btn(state.nxHelpThen?'分かった、挑む':'閉じる','nxHelpClose()','nx-go small')}</div></div>`}

function battle(){
 const g=m.god;
 return `<section class="nx nx-battle" style="--gc:${GCOL[g]}">
 <div class="nx-stagebg" style="background-image:url('${GOD.stages[g]}')"></div>
 <header class="nx-bhead">
  <div class="nx-gname"><img src="${GOD.portraits[g]}" alt=""><div><small>第${m.stage+1}の試練</small><b>${GN[g]}</b></div></div>
  <div class="nx-gbar">${bar(m.hpG,m.hpGMax,'god')}</div>
  ${btn('中断','nxQuit()','nx-chip')}
 </header>
 <div class="nx-arena"><img class="nx-body" id="nxBody" src="${GOD.bodies[g]}" alt=""><div class="nx-pop" id="nxPop"></div><div class="nx-banner" id="nxBanner" hidden></div></div>
 <div class="nx-card" id="nxCard"></div>
 <footer class="nx-me">
  <div class="nx-turns" id="nxTurns"></div>
  <div class="nx-mebar"><small>あなた</small>${bar(m.hpP,100,'me')}</div>
  <div class="nx-combo" id="nxCombo"></div>
 </footer>
</section>`}

function result(){
 const r=m.res,g=m.god,win=r.win,ok=m.log.filter(x=>x.correct).length;
 const miss=m.log.filter(x=>!x.correct).slice(0,3);
 const or=ORACLE[g][r.oracle];
 return `<section class="nx nx-result ${win?'win':'lose'}" style="--gc:${GCOL[g]}">
 <div class="nx-stagebg" style="background-image:url('${GOD.stages[g]}')"></div>
 <div class="nx-res-in">
  <div class="nx-res-head"><img class="nx-body" src="${GOD.bodies[g]}" alt=""><div>
   <p class="nx-kicker">第${m.stage+1}の試練 ・ ${GN[g]}</p>
   <h1>${win?'勝利':'敗北'}</h1>
   <p class="nx-res-why">${win?(m.cleared?'12柱すべてを倒した。あなたこそ知王だ。':`${GN[g]}を打ち倒した！`):r.why}</p>
   <p class="nx-stats">正解 ${ok} / ${m.log.length} ・ 最大連続 ${m.bestCombo}</p>
   ${win&&NXP?`<p class="nx-medal">IDEA BOXのメダル +5${r.first?' ＋はじめて倒した神のボーナス +15':''}<small>（勝利のメダルは1日4回まで）</small></p>`:''}
  </div></div>
  ${win?`<div class="nx-oracle"><small>${GN[g]}の神託</small><p>「${E(or)}」</p>
   ${NXP?btn('このお題でアイデアを書く<small>投稿でメダル+10</small>','nxOracle()','nx-go'):'<span class="nx-note">IDEA BOXのゲーム広場から遊ぶと、このお題でそのまま投稿できます。</span>'}</div>`:''}
  ${!win&&miss.length?`<div class="nx-review"><small>まちがえた問題</small>${miss.map(x=>`<p><span>${E(x.text)}</span><b>答え：${E(x.options[x.a])}</b></p>`).join('')}</div>`:''}
  <nav class="nx-res-btns">${win?btn(m.cleared?'2周目へ':'次の神へ ▶','nxStart()','nx-go'):btn('もう一度挑む','nxStart()','nx-go')}${btn('ホームへ',"nxHome()",'nx-sub')}</nav>
 </div></section>`}

const VIEWS={nxHome:home,nxBattle:battle,nxResult:result};

/* ---------- 対戦 ---------- */
window.nxStart=()=>{
 if(!nx.help){state.nxHelp=true;state.nxHelpThen=true;nx.help=true;save();render();return}
 const stage=nx.stage,loop=nx.loop,g=godAt(stage);
 m={id:'nx'+Date.now(),stage,loop,god:g,hpGMax:hpMax(stage,loop),hpG:hpMax(stage,loop),hpP:100,turn:0,combo:0,bestCombo:0,qs:pickQs(stage,loop),log:[],phase:'bet'};
 m.hpG=m.hpGMax;sfx('ui_ready',.7);go('nxBattle');
};
const cursed=()=>m.loop>0?m.turn>=1:m.turn%2===1;
function paintTop(){
 const s=document.querySelector('.nx-battle');if(!s)return;
 s.querySelector('.nx-gbar').innerHTML=bar(m.hpG,m.hpGMax,'god');
 s.querySelector('.nx-mebar .nx-hp')?.remove();s.querySelector('.nx-mebar').insertAdjacentHTML('beforeend',bar(m.hpP,100,'me'));
 document.getElementById('nxTurns').innerHTML=`<small>残り</small><b>${TURNS-m.turn}</b><small>問</small>`;
 document.getElementById('nxCombo').innerHTML=m.combo>=1?`<b>${m.combo}</b><small>連続正解</small><em>次の正解 +${Math.min(m.combo,3)*5}</em>`:'';
}
function turnStart(){
 clearT();if(state.screen!=='nxBattle')return;
 const q=m.qs[m.turn];if(!q){end();return}
 m.phase='bet';m.q=q;m.curse=cursed()?CURSE[m.god].k:null;m.bet=null;m.pick=null;
 paintTop();
 const card=document.getElementById('nxCard'),k=m.curse;
 const dark=k==='dark';
 const bets=['s','m','l'].map((b,i)=>{const off=(k==='seal'&&b==='l')||(k==='rage'&&b!=='l');const dmg=BET[b]+Math.min(m.combo,3)*5,loss=Math.round(BET[b]*(k==='hell'?1.5:1));
  return `<button class="nx-bet b-${b}" ${off?'disabled':''} onclick="nxBet('${b}')"><kbd>${i+1}</kbd><b>${BETN[b]}</b><span>当てる <em>${dmg}</em></span><span>外す <em class="bad">${loss}</em></span></button>`}).join('');
 card.innerHTML=`<div class="nx-qhead"><span class="nx-genre">${E(G[q.g])}</span><span class="nx-qno">第${m.turn+1}問</span>${'★'.repeat(q.d)}</div>
 <p class="nx-q${dark?' nx-darkq':''}">${dark?'――― 問題は岩戸の闇に隠れている ―――':E(q.text)}</p>
 ${k==='scale'?`<div class="nx-bets one"><button class="nx-bet b-x" onclick="nxBet('?')"><b>天秤に委ねる</b><span>小・中・大のどれかになる</span></button></div>`
 :`<p class="nx-ask">自信は？</p><div class="nx-bets">${bets}</div>`}`;
 if(k){announce();}
}
function announce(){
 const b=document.getElementById('nxBanner');if(!b)return;
 b.innerHTML=`<small>${GN[m.god]}の妨害</small><b>${cName(m.god)}</b><span>${CURSE[m.god].d}</span>`;b.hidden=false;b.classList.remove('in');void b.offsetWidth;b.classList.add('in');
 document.getElementById('nxBody')?.classList.add('cast');
 sfx('move_'+R06PAD(m.god)+'_1',.55);
 later(()=>{b.hidden=true;document.getElementById('nxBody')?.classList.remove('cast')},2600);
}
window.nxBet=b=>{
 if(!m||m.phase!=='bet')return;
 if(b==='?'){b=['s','m','l'][Math.floor(Math.random()*3)];m.hidden=true}else m.hidden=false;
 m.bet=b;m.phase='answer';sfx('ui_confirm',.5);
 const q=m.q,k=m.curse,card=document.getElementById('nxCard');
 const t=k==='haste'?7:TIME;m.limit=t;
 card.innerHTML=`<div class="nx-qhead"><span class="nx-genre">${E(G[q.g])}</span><span class="nx-qno">第${m.turn+1}問</span><span class="nx-mybet">${m.hidden?'自信：天秤しだい':'自信：'+BETN[b]}</span></div>
 <p class="nx-q${k==='dark'?' nx-reveal':''}">${E(q.text)}</p>
 <div class="nx-timer"><i style="animation-duration:${t}s"></i></div>
 <div class="nx-opts${k==='quake'?' quake':''}${k==='mirror'?' mirror':''}${k==='moon'?' moon':''}" id="nxOpts">${q.options.map((o,i)=>`<button class="nx-opt" data-i="${i}" onclick="nxAns(${i})"><kbd>${i+1}</kbd><span>${E(o)}</span></button>`).join('')}</div>`;
 m.t0=performance.now();
 const opts=[...document.querySelectorAll('.nx-opt')];
 if(k==='bolt'){const v=opts[Math.floor(Math.random()*4)];v.classList.add('bolted');document.querySelector('.nx-battle').classList.add('flash');later(()=>{v.classList.remove('bolted');document.querySelector('.nx-battle')?.classList.remove('flash')},4000)}
 if(k==='wave'){later(()=>{const box=document.getElementById('nxOpts');if(!box||m.phase!=='answer')return;box.classList.add('waving');const ord=shuffle([0,1,2,3]);opts.forEach((o,i)=>{o.style.order=ord[i];o.querySelector('kbd').textContent=ord[i]+1});m.map=ord;sfx('ui_wheel',.4)},4000)}
 if(k==='moon'){let n=0;const tick=()=>{if(m.phase!=='answer')return;opts.forEach((o,i)=>o.classList.toggle('lit',i===n%4));n++;later(tick,1100)};tick()}
 if(k==='sun'){shuffle([0,1,2,3]).slice(0,2).forEach(i=>opts[i].classList.add('glare'))}
 m.map=[0,1,2,3];
 later(()=>nxAns(-1),t*1000);
 later(()=>{if(m.phase==='answer')sfx('ui_countdown',.45)},(t-3)*1000);
};
window.nxAns=i=>{
 if(!m||m.phase!=='answer')return;clearT();m.phase='reveal';
 const q=m.q,ok=i===q.a,el=(performance.now()-m.t0)/1000,b=m.bet;
 let dmg=0,loss=0;
 if(ok){dmg=BET[b]+Math.min(m.combo,3)*5;m.combo++;m.bestCombo=Math.max(m.bestCombo,m.combo);m.hpG=Math.max(0,m.hpG-dmg)}
 else{loss=Math.round(BET[b]*(m.curse==='hell'?1.5:1));m.combo=0;m.hpP=Math.max(0,m.hpP-loss)}
 const rec={...q,pick:i<0?null:i,correct:ok,winner:ok?'player':'cpu',elapsed:i<0?null:el,at:Date.now(),matchId:m.id,mode:'cpu',bet:b};
 m.log.push(rec);try{state.history.unshift(rec)}catch(e){}
 document.querySelectorAll('.nx-opt').forEach(o=>{const j=+o.dataset.i;o.disabled=true;o.classList.remove('bolted','glare','lit');if(j===q.a)o.classList.add('right');else if(j===i)o.classList.add('wrong')});
 document.getElementById('nxOpts')?.classList.remove('quake','mirror','moon');
 const pop=document.getElementById('nxPop'),body=document.getElementById('nxBody');
 pop.className='nx-pop '+(ok?'hit':'hurt');pop.innerHTML=ok?`<b>-${dmg}</b><span>${m.hidden?`天秤：${BETN[b]}`:dmg>=40?'会心の一撃！':'命中'}</span>`:`<b>-${loss}</b><span>${i<0?'時間切れ':m.hidden?`天秤：${BETN[b]}`:'はずれ'}</span>`;
 void pop.offsetWidth;pop.classList.add('show');
 if(ok){body?.classList.add('hit');document.querySelector('.nx-battle').classList.add('strike')}else document.querySelector('.nx-battle').classList.add('hurt');
 sfx(ok?(m.hpG<=0?'ui_ko':'ui_correct'):i<0?'ui_timeout':'ui_wrong',.6);
 if(ok&&dmg>=35)sfx('move_'+R06PAD(m.god)+'_0',.35);
 paintTop();
 const card=document.getElementById('nxCard');
 card.insertAdjacentHTML('beforeend',`<div class="nx-after"><p class="nx-exp">${ok?'':`<b>答え：${E(q.options[q.a])}</b>`}${E(q.explanation||'')}</p>${btn(m.hpG<=0||m.hpP<=0||m.turn+1>=TURNS?'結果へ ▶':'次の問題 ▶','nxNext()','nx-go small')}</div>`);
 later(()=>{body?.classList.remove('hit');document.querySelector('.nx-battle')?.classList.remove('strike','hurt')},700);
 card.querySelector('.nx-after button')?.focus({preventScroll:true});
};
window.nxNext=()=>{if(!m||m.phase!=='reveal')return;m.turn++;if(m.hpG<=0||m.hpP<=0||m.turn>=TURNS){end();return}sfx('ui_click',.4);turnStart()};
function end(){
 clearT();const win=m.hpG<=0;
 const why=m.hpP<=0?'あなたの体力が尽きた。自信の選び方を見直そう。':`${GN[m.god]}は倒れなかった（残り体力 ${m.hpG}）。もっと強気に賭けよう。`;
 const first=win&&(()=>{try{return !(NXP.IB.medal.get().chioBeat||[]).includes(m.god)}catch(e){return false}})();
 m.res={win,why,first,oracle:Math.floor(Math.random()*3)};
 try{state.records.unshift({id:m.id,at:Date.now(),mode:'cpu',p:win?1:0,c:win?0:1,goal:1,total:m.log.length,best:m.bestCombo,player:state.p??0,opponent:m.god,cpu:Math.min(4,Math.floor(m.stage/3)+m.loop),time:TIME,style:'nx',log:m.log.slice()});}catch(e){}
 try{checkAwards()}catch(e){}
 try{saveTrial()}catch(e){}
 if(win){if(!nx.beaten.includes(m.god))nx.beaten.push(m.god);nx.stage++;if(nx.stage>=12){nx.stage=0;nx.loop++;m.cleared=true}nx.best=Math.max(nx.best,nx.loop*12+nx.stage)}
 save();
 m.phase='done';go('nxResult');
}
window.nxQuit=()=>{if(!m)return;if(m.phase!=='done'&&!confirm('対戦をやめますか？（負けにはなりません）'))return;clearT();m=null;go('nxHome')};
window.nxHome=()=>{clearT();go('nxHome')};
window.nxHelp=()=>{state.nxHelp=true;state.nxHelpThen=false;render()};
window.nxHelpClose=()=>{state.nxHelp=false;const then=state.nxHelpThen;state.nxHelpThen=false;if(then)nxStart();else render()};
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
  if(m.phase==='bet'&&/^[1-3]$/.test(e.key)){const b=document.querySelectorAll('.nx-bet')[+e.key-1];if(b&&!b.disabled){e.preventDefault();b.click()}}
  else if(m.phase==='bet'&&m.curse==='scale'&&e.key==='Enter'){e.preventDefault();nxBet('?')}
  else if(m.phase==='answer'&&/^[1-4]$/.test(e.key)){e.preventDefault();const want=+e.key-1;const o=[...document.querySelectorAll('.nx-opt')].find(o=>(o.style.order===''?+o.dataset.i:+o.style.order)===want);if(o)o.click()}
  else if(m.phase==='reveal'&&(e.key==='Enter'||e.key===' ')){e.preventDefault();nxNext()}
  e.stopImmediatePropagation();
 }
},true);
window.nxState=()=>({m,nx});/* テスト用（中身を見るだけ） */
state.screen='nxHome';render();
})();
