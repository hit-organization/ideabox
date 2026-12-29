/* 知王伝 新モード「神々の試練」
   本体（index.html）の上にかぶせる層。ホーム・対戦・結果の3画面をこのファイルで描く。
   ・はじめの画面は「挑む」1つ。12柱を順に倒していく勝ち抜き。
   ・神との綱引き。神は休まず綱を引き続け、クイズに正解するほど（速いほど強く）引き戻せる。外すとずるっと持っていかれる。
   ・神ごとに妨害（MOVの技名）がある。
   ・勝つと神から「お題」。IDEA BOXの中で遊んでいれば、そのまま投稿画面へ。
   保存：進み具合は chiouden.nx.v1。勝ち負けと解いた問題は本体の records / history にも書く
   （博物館・称号・IDEA BOXのメダル（chioPay）がそのまま動くように）。 */
(()=>{
/* ---------- 記録を小さく保存する（2026-12-28） ----------
   前は1問ごとに問題文を丸ごと2回（history と records の log）書いていて、約380戦で端末の保存がいっぱいになった。
   保存するときだけ、問題の中身を「番号と、選択肢の並び」に置き換え、history にある対戦の log は数（hl）だけにする。
   開くときに元の形に戻すので、博物館・称号・履歴は今までどおり。元に戻せない記録（今は無い問題など）は、丸ごと残す。 */
{
 const Q=new Map(DATA.questions.map(q=>[q.id,q])),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),memo=new WeakMap();
 const same=(a,b)=>{const k=Object.keys(a);return k.length===Object.keys(b).length&&k.every(x=>eq(a[x],b[x]))};
 const open1=x=>{if(!x||!x.z)return x;const q=Q.get(x.id);if(!q)return {...x,text:'（今は無い問題）',options:['—','—','—','—'],a:0,explanation:''};
  const {z,o,...y}=x,v={...q,...y};if(o)v.options=[...o].map(i=>q.options[i]);return v};
 const pack1=r=>{if(!r||typeof r!=='object'||r.z)return r;if(memo.has(r))return memo.get(r);let v=r;const q=Q.get(r.id);
  if(q&&Array.isArray(r.options)&&Array.isArray(q.options)){const y={z:1,id:r.id,g:r.g};for(const k in r)if(k!=='options'&&r[k]!==undefined&&!(k in q&&eq(r[k],q[k])))y[k]=r[k];
   const o=r.options.map(t=>q.options.indexOf(t));if(!eq(r.options,q.options))y.o=o.join('');
   const c=JSON.parse(JSON.stringify(r));if(same(open1(JSON.parse(JSON.stringify(y))),c))v=y}
  memo.set(r,v);return v};
 const logOf=(h,n)=>h&&h.length===n?h.slice().reverse():null,group=h=>{const M=new Map();h.forEach(x=>{if(x&&x.matchId){if(!M.has(x.matchId))M.set(x.matchId,[]);M.get(x.matchId).push(x)}});return M};
 window.nxPack=(k,v)=>{
  if(!Array.isArray(v))return v;if(k==='history')return v.map(pack1);if(k!=='records')return v;
  const M=group(state.history);
  return v.map(z=>{if(!z||!Array.isArray(z.log)||!z.log.length)return z;const h=logOf(M.get(z.id),z.log.length);
   return h&&h.every((x,i)=>x===z.log[i]||eq(pack1(x),pack1(z.log[i])))?{...z,log:[],hl:z.log.length}:{...z,log:z.log.map(pack1)}})};
 state.history=(state.history||[]).map(open1);
 {const M=group(state.history);state.records=(state.records||[]).map(z=>{if(!z)return z;if(z.hl){const {hl,...y}=z;y.log=logOf(M.get(z.id),hl)||[];return y}return Array.isArray(z.log)?{...z,log:z.log.map(open1)}:z})}
}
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
 {k:'haste',d:'制限時間が短くなる'},
 {k:'quake',d:'選択肢が揺れ続ける'},
 {k:'mirror',d:'選択肢の文字が左右反転する'},
 {k:'dark',d:'問題文が闇から少しずつ現れる'},
 {k:'storm',d:'選択肢が嵐で傾き、散らばる'},
 {k:'moon',d:'選択肢が1つずつしか照らされない'},
 {k:'scale',d:'当てても外しても、ダメージが2倍'},
 {k:'sun',d:'まぶしい光で、2つの選択肢が読みにくい'}];
const cName=i=>MOV[i][1];
/* 綱引きの連番アニメ（チャッピーに描いてもらい、tools/tug_slice.py で切り分けたもの）。
   tug/tug.json に、届いた神と状態だけが入る。無い神は立ち絵をゆらして代用。
   状態：pull ふつうに引く / push 神が押している / strain 神が押されて必死 / yanked 正解でぐいっと引かれた /
         heave 不正解で神が大きく引いた / special 妨害の技 / down 負けて倒れる / gloat 勝ち誇る */
let TUG={};const PIMG={},P2=g=>String(g).padStart(2,'0');
document.head.insertAdjacentHTML('beforeend','<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@600;700;800&display=swap">');
const TUGIMG=[];   /* 読みこんだ絵を持っておく（手放すと、読み直しで遅れることがある） */
try{fetch('tug/tug.json',{cache:'no-cache'}).then(r=>r.ok?r.json():{}).then(j=>{TUG=j||{};if(state.screen==='nxHome')render();Object.values(TUG).forEach(t=>Object.keys(t.s||{}).forEach(k=>{const i=new Image();TUGIMG.push(i);i.src=`tug/${t.id}_${k}.webp?v=${t.v||0}`}));if(TUG.parts)Object.keys(TUG.parts.g).forEach(g=>{const n=P2(g),v=TUG.parts.v;['p','g','f','m'].forEach(k=>{const i=new Image();TUGIMG.push(i);i.src=`tug/${k}_${n}.webp?v=${v}`;if(k==='p')PIMG[g]=i})})}).catch(()=>{})}catch(e){}
const TUGS={pull:{fps:7,loop:1},push:{fps:8,loop:1},strain:{fps:11,loop:1},yanked:{fps:12},heave:{fps:11},special:{fps:9},down:{fps:8},gloat:{fps:6,loop:1}};
const TUGALT={push:['pull'],strain:['pull'],yanked:['strain','pull'],heave:['push','pull'],special:['heave','push','pull'],down:['yanked','strain','pull'],gloat:['push','pull']};
/* 神ごとのクセ：引く速さ（テンポ）。キャラの性格はチャッピーへの頼み方（docs/tug_prompts.md）で絵に入れる */
const KUSE={0:1,1:.9,2:.75,3:1,4:.85,5:.8,6:1.3,7:.95,8:1.25,9:.7,10:.8,11:.9};
/* 神ごとの綱・目印・汗・力・足もと（tug/p_番号.webp）と、上のゲージ（tug/g_番号.webp）。切り分けは tools/tug_parts.py */
const PT=g=>TUG.parts&&TUG.parts.g[g];
/* 1枚に並んだ絵から、名前の部品だけを出す。z：1ドットの大きさ */
const partCss=(g,k,z)=>{const P=PT(g),r=P[k];return `width:${r[2]*z}px;height:${r[3]*z}px;background-image:url('tug/p_${P2(g)}.webp?v=${TUG.parts.v}');background-size:${P.w*z}px ${P.h*z}px;background-position:${-r[0]*z}px ${-r[1]*z}px`};
/* u：つまみの位置を決めて描く（0=神の勝ち側の反対、つまり左はし〜1=右はし）。無ければ、毎フレーム動かす */
function gauge(g,u){
 const P=PT(g);if(!P)return `<div class="nx-gauge"><i class="nx-gb"></i><i class="nx-gr"></i><i class="nx-gd" ${u==null?'id="nxGauge"':`style="left:${u*100}%"`}></i></div>`;
 const G=P.gauge,[fw,fh]=G.f,[kw,kh]=G.k,I=G.in,bg=`background-image:url('tug/g_${P2(g)}.webp?v=${TUG.parts.v}')`,pc=v=>(v*100).toFixed(2)+'%';
 return `<div class="nx-gbar"><div class="nx-gwrap" style="aspect-ratio:${fw}/${fh}">
 <div class="nx-groove" style="--f:url('tug/f_${P2(g)}.webp?v=${TUG.parts.v}');--tw:calc(100cqh*48/${G.fh});left:${pc((I[0]-3)/fw)};right:${pc(1-(I[2]+3)/fw)};top:${pc((I[1]-1)/fh)};bottom:${pc(1-(I[3]+1)/fh)}"><i class="nx-gb"${u==null?'':` style="right:${pc(1-u)}"`}></i><i class="nx-gr"${u==null?'':` style="left:${pc(u)}"`}></i><i class="nx-gmid"></i></div>
 <i class="nx-gframe" style="${bg};background-size:${pc(G.w/fw)} ${pc(G.h/fh)}"></i>
 <i class="nx-gknob" ${u==null?'id="nxGauge"':''} data-a="${(I[0]+8)/fw}" data-b="${(I[2]-8)/fw}" style="${u==null?'':`left:${pc((I[0]+8+(I[2]-I[0]-16)*u)/fw)};`}top:${pc((I[1]+I[3])/2/fh)};width:${pc(kw/fw)};aspect-ratio:${kw}/${kh};${bg};background-size:${pc(G.w/kw)} ${pc(G.h/kh)};background-position:0 100%"></i></div></div>`}
const tugHas=(g,k)=>{const t=TUG[g];if(!t||!t.s)return '';if(t.s[k])return k;for(const a of TUGALT[k]||[])if(t.s[a])return a;return ''};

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
const stopLoop=()=>{if(m&&m.raf)cancelAnimationFrame(m.raf)};

/* ---------- 問題えらび ---------- */
/* 12秒の引き合いに合う問題だけ出す（2026-12-29。前は約1700問から何でも出て、長い・授業っぽい・答えが見え見えの問題がまざっていた）。
   外した問題も消してはいない（自由対戦・図鑑では今までどおり） */
/* 試練に出る問題は全部1問ずつ読んで、外す物を決めた（2026-12-29。はじめの3柱の分と、4柱目からの869問）。
   外したのは：問題文に答えが書いてある・まちがいの選択肢がふざけている・専門の用語あて・答えが2つある・事実とずれる・同じ問題が2つ */
const NXNG=new Set('CH-01-0016 CH-01-0074 CH-01-0077 CH-01-0108 CH-01-0114 CH-01-0127 CH-01-0130 CH-01-0151 CH-01-0184 CH-01-0190 CH-01-0205 CH-01-0206 CH-01-0207 CH-01-0210 CH-01-0230 CH-01-0233 CH-01-0234 CH-01-0254 CH-01-0273 CH-01-0299 CH-01-0335 CH-01-0341 CH-01-0395 CH-01-0396 CH-02-0033 CH-02-0106 CH-02-0109 CH-02-0130 CH-02-0298 CH-02-0376 CH-02-0377 CH-03-0051 CH-03-0052 CH-03-0161 CH-03-0188 CH-03-0189 CH-03-0233 CH-03-0286 CH-03-0288 CH-03-0409 CH-04-0058 CH-04-0069 CH-04-0136 CH-04-0182 CH-04-0233 CH-04-0329 CH-04-0348 CH-04-0356 CH-04-0362 CH-04-0369 CH-05-0011 CH-05-0090 CH-05-0106 CH-05-0158 CH-05-0159 CH-05-0209 CH-05-0218 CH-05-0219 CH-05-0221 CH-05-0262 CH-05-0366 CH-05-0387 CH-05-0395 CH-07-0040 CH-07-0072 CH-07-0075 CH-07-0086 CH-07-0089 CH-07-0095 CH-07-0132 CH-07-0141 CH-07-0161 CH-07-0177 CH-07-0178 CH-07-0179 CH-07-0185 CH-07-0189 CH-07-0223 CH-07-0225 CH-07-0252 CH-07-0269 CH-07-0297 CH-07-0308 CH-07-0316 CH-07-0347 CH-07-0348 CH-07-0364 CH-08-0105 CH-08-0329 CH-09-0018 CH-09-0039 CH-09-0108 CH-09-0116 CH-09-0117 CH-09-0119 CH-09-0142 CH-09-0174 CH-09-0182 CH-09-0215 CH-09-0217 CH-09-0223 CH-09-0234 CH-09-0276 CH-09-0361 CH-10-0052 CH-10-0053 CH-10-0055 CH-10-0080 CH-10-0270 CH-11-0017 CH-11-0018 CH-11-0035 CH-11-0040 CH-11-0078 CH-11-0094 CH-11-0141 CH-11-0144 CH-11-0147 CH-11-0192 CH-11-0193 CH-11-0289 CH-11-0291 CH-11-0299 CH-11-0308 CH-11-0329 CH-11-0354 CH-12-0001 CH-12-0041 CH-12-0051 CH-12-0131 CH-12-0139 CH-12-0143 CH-12-0144 CH-12-0153 CH-12-0155 CH-12-0157 CH-12-0181 CH-12-0182 CH-12-0187 CH-12-0206 CH-12-0297 CH-12-0317 CH-12-0361 CH-12-0375 CH-13-0023 CH-13-0032 CH-13-0049 CH-13-0076 CH-13-0123 CH-13-0133 CH-13-0155 CH-13-0245 CH-13-0347 CH-13-0395 CH-14-0101 CH-14-0192 CH-14-0194 CH-14-0197 CH-14-0227 CH-14-0285 CH-14-0286 CH-14-0291 CH-14-0348 CH-14-0349 CH-14-0350 CH-15-0162 CH-15-0206 CH-15-0287 CH-15-0295 GF-Q018 GR08-Q004 GR08-Q040 GR08-Q082 R09-SAMPLE-003 R09-SAMPLE-016 R09-SAMPLE-032 R09-SAMPLE-037 R09-SAMPLE-043 R09-SAMPLE-100 R13-SAMPLE-007'.split(' '));
const nxGood=q=>{if(NXNG.has(q.id))return false;const o=q.options.map(String),t=q.text,L=o.map(x=>x.length);
 return t.length<=38&&Math.max(...L)<=14
 &&!o.some(x=>/必ず|だけ|のみ|全て|すべて|自動|完全に|常に|確定|決して|絶対|変わらない|無関係/.test(x))   /* 言い切りの選択肢＝まちがいだと分かる */
 &&!(L[0]>=7&&L[0]>1.6*Math.max(...L.slice(1)))   /* 正解だけ長い */
 &&!((q.g===4||q.g===7||q.g===11)&&/\d.*\d|\d+ *(%|％|cm|m|円|回|人|個|枚)|半径|面積|何円/.test(t))   /* 計算 */
 &&!(q.g===7&&/(こと|もの|額|工程|制度|状態|活動|方法|役割|行為|存在)(は|を何という|を何と呼ぶ)？$/.test(t))   /* 経済の用語あて */
 &&!/ファイル|データ|プログラ|処理|手法|サーバ|SQL|関数|変数|URL|プロトコル|会計|仕訳|貸借|需要|供給|統計|指標|契約|債券|株|財務|収支|組織|規格|部品|装置|代表的形式|一般に|利率|金利|物価|税引|費用|確率|期待回数|平均|単価|仕組みは|考え方は/.test(t)};
function pickQs(stage,loop,n=TURNS){
 const want=loop>0?[2,3]:stage<3?[1]:stage<9?[1,2]:[2,3];
 const all=DATA.questions.filter(q=>want.includes(q.d)&&!q.media&&!q.visual),good=all.filter(nxGood),pool=good.length>=n*3?good:all;
 const seen=new Set(state.history.map(h=>h.id));
 const a=shuffle(pool.filter(q=>!seen.has(q.id))),b=shuffle(pool.filter(q=>seen.has(q.id)));
 const src=a.length>=n*2?a:a.concat(b),out=[];let last=-1;
 while(out.length<n&&src.length){let j=src.findIndex(q=>q.g!==last);const q=src.splice(j<0?0:j,1)[0];out.push(q);last=q.g}
 return out.map(q=>{const o=shuffle(q.options);return {...q,options:o,a:o.indexOf(q.options[0])}});
}

/* ---------- 画面 ---------- */
const btn=(t,a,c='')=>`<button class="${c}" onclick="${a}">${t}</button>`;
const bar=(v,max,c)=>`<div class="nx-hp ${c}"><i style="width:${Math.max(0,v/max*100)}%"></i></div>`;
function ladder(){return `<ol class="nx-ladder" aria-label="12柱の進み具合">${ORDER.map((g,s)=>{const done=nx.loop>0||s<nx.stage,cur=s===nx.stage;return `<li class="${done?'done':''}${cur?' cur':''}" title="${GN[g]}"><img src="tug/h_${P2(g)}.webp" alt=""></li>`}).join('')}</ol>`}
/* はじめの画面と結果：戦いの絵がある神は、同じドット絵と舞台で出す（2026-12-27） */
const backOf=g=>TUG[g]&&TUG[g].stage?`<div class="nx-stagebg px" style="background-image:url('tug/stage_${TUG[g].id}_n.webp?v=${TUG[g].stage.v}')"></div>`:`<div class="nx-stagebg" style="background-image:url('${GOD.stages[g]}')"></div>`;
const bodyOf=g=>{const t=TUG[g];return tugHas(g,'pull')?`<div class="nx-body nx-px" style="aspect-ratio:${t.w}/${t.h};background-image:url('tug/${t.id}_pull.webp?v=${t.v||0}')"></div>`:`<img class="nx-body" src="${GOD.bodies[g]}" alt="">`};
function home(){
 const g=godAt(nx.stage);
 return `<section class="nx nx-home" style="--gc:${GCOL[g]}">
 ${backOf(g)}
 <header class="nx-top"><img class="nx-logo" src="logo.webp" alt="知王伝">${btn(state.sound?'音あり':'音なし','nxSound()','nx-chip')}</header>
 <div class="nx-hero">
  ${bodyOf(g)}
  <div class="nx-hero-txt">
   <p class="nx-kicker">${nx.loop?`${nx.loop+1}周目　`:''}第${nx.stage+1}の試練</p>
   <h1>${GN[g]}</h1>
   <p class="nx-curse">${HIKID[g]}<span>${CURSE[g].d}</span></p>
   ${btn('挑む','nxStart()','nx-go')}
  </div>
 </div>
 ${ladder()}
 <nav class="nx-links">${btn('博物館・図鑑',"go('museum')")}${btn('自由対戦',"go('mode')")}${btn('設定',"go('settings')")}</nav>
</section>`}

function battle(){
 const g=m.god;
 return `<section class="nx nx-battle nx-tug" style="--gc:${GCOL[g]}">
 <header class="nx-hero2">
  <!-- 左上の顔のアップは、依頼者の希望でなくした（2026-12-23） -->
  <div class="nx-title2"><small>${E(String(DOMAIN[g]||'').split('・')[0])}の神</small><b>${GN[g]}</b><i class="nx-rule"></i></div>
  ${btn('やめる','nxQuit()','nx-chip nx-quit')}
 </header>
 ${gauge(g)}
 <div class="nx-field" id="nxField">
  ${TUG[g]&&TUG[g].stage?`<div class="nx-stage" id="nxStage" style="background-image:url('tug/stage_${TUG[g].id}.webp?v=${TUG[g].stage.v}')"></div>`:`<div class="nx-sky" style="background-image:url('${GOD.stages[g]}')"></div>
  <div class="nx-floor"><i class="nx-floorline"></i></div>`}
  ${PT(g)?`<div class="nx-god" id="nxGodB"><i class="nx-pt nx-power" id="nxPower"></i></div><canvas class="nx-rope" id="nxRopeC"></canvas><i class="nx-flag nx-pt" id="nxFlag"></i>`:`<svg class="nx-rope" id="nxRope" preserveAspectRatio="none"><path id="nxRopeP"/><path id="nxRopeH"/></svg>
  <i class="nx-flag" id="nxFlag"><svg viewBox="0 0 24 34"><path d="M12 6 L3 2 L4 11 Z M12 6 L21 2 L20 11 Z" fill="#c9241c"/><path d="M11 6 L6 32 L9 29 L12 33 L12 7 Z M13 6 L18 32 L15 29 L12 33 L12 7 Z" fill="#e0352a"/><circle cx="12" cy="6.5" r="3" fill="#a8160f"/></svg></i>`}
  ${['gear','memo','radio'].some(c=>TUG[c])?`<div class="nx-crew" id="nxCrew">${['gear','memo','radio'].filter(c=>TUG[c]).map(c=>`<div class="nx-mate"><div class="nx-spr" data-c="${c}"></div></div>`).join('')}</div>`:''}
  <div class="nx-god" id="nxGod">${tugHas(g,'pull')?`<div id="nxBody" class="nx-spr"></div>`:`<img id="nxBody" class="nx-body" src="${GOD.bodies[g]}" alt="">`}${PT(g)?'<i class="nx-pt nx-foot" id="nxDust"></i>'+'<i class="nx-pt nx-sweat"></i>'.repeat(3):'<i class="nx-dust" id="nxDust"></i>'}<i class="nx-manpu" id="nxManpu"></i></div>
  <div class="nx-pop" id="nxPop"></div><div class="nx-banner" id="nxBanner" hidden></div>
 </div>
 <div class="nx-card" id="nxCard" onclick="nxSkip(event)"></div>
</section>`}

/* 勝ったとき：倒した神の綱の目印を、光の中に大きく1つ。下で部員が跳ねて喜ぶ */
function victory(g){
 const cs=['radio','memo','gear'].filter(c=>TUG[c]&&TUG[c].s.win);if(!PT(g))return bodyOf(g);const z=innerHeight<620?2:3;
 return `<div class="nx-vic"><i class="nx-pt nx-vmark" style="width:${PT(g).m[0]*z}px;height:${PT(g).m[1]*z}px;background-size:100% 100%;background-image:url('tug/m_${P2(g)}.webp?v=${TUG.parts.v}')"></i>
  <div class="nx-vcrew">${cs.map((c,i)=>`<i style="aspect-ratio:${TUG[c].w}/${TUG[c].h};background-image:url('tug/${TUG[c].id}_win.webp?v=${TUG[c].v||0}')"></i>`).join('')}</div></div>`}
function result(){
 const r=m.res,g=m.god,win=r.win;
 const or=ORACLE[g][r.oracle];
 return `<section class="nx nx-result ${win?'win':'lose'}" style="--gc:${GCOL[g]}">
 ${backOf(g)}
 <div class="nx-res-in">
  ${win?victory(g):bodyOf(g)}
  <h1>${win?'勝利':'敗北'}</h1>
  <p class="nx-res-why">${win?(m.cleared?'12柱すべてを倒した。あなたこそ知王。':`${GN[g]}を打ち倒した`):r.why}</p>
  ${win?'':`<div class="nx-reach">${gauge(g,(1+Math.max(-1,r.top))/2)}<small>いちばん押したところ</small></div>`}
  ${!win&&r.wrong?`<div class="nx-learn"><p>${E(r.wrong.text)}</p><b>${E(r.wrong.options[r.wrong.a])}</b><p class="nx-learn-e">${E(r.wrong.explanation||'')}</p></div>`:''}
  ${win&&NXP?`<p class="nx-medal">${[r.pay?`メダル +${r.pay}`:'',r.first?'初めて倒した神 +15':''].filter(Boolean).join('　')||'今日のメダルは上限です'}</p>`:''}
  ${win?`<div class="nx-oracle"><small>${GN[g]}の神託</small><p>${E(or)}</p>
   ${NXP?btn('このお題で投稿する<small>メダル +10</small>','nxOracle()','nx-go blue'):''}</div>`:''}
  <nav class="nx-res-btns">${win?btn(m.cleared?'2周目へ':'次の神へ','nxStart()',NXP?'nx-sub':'nx-go'):btn('もう一度','nxStart()','nx-go')}${btn('もどる',"nxHome()",'nx-text')}</nav>
 </div></section>`}

/* 自由対戦の入口（2026-12-28・奥の画面を本編にそろえる試作）：舞台の帯を3つ、神を1柱ずつ。枠やボタンの飾りは無し */
function modes(){
 const L=[['CPU対戦','好きな神と一対一',0,"start('cpu')"],['一人プレイ','ひとりで問題を解く',3,"start('solo')"],['知王への道','12戦を勝ち抜く',5,'startRoad()']];
 return `<section class="nx nx-modes">
 <header class="nx-mtop">${btn('もどる',"go('nxHome')",'nx-back')}<h1>自由対戦</h1></header>
 <div class="nx-bands">${L.map(([n,d,g,act])=>`<button class="nx-band" style="--gc:${GCOL[g]}" onclick="${act}">${backOf(g)}${bodyOf(g)}<span class="nx-bt"><b>${n}</b><small>${d}</small></span></button>`).join('')}</div>
</section>`}
/* ---------- 奥の画面（2026-12-28）：神の絵を綱引きのドット絵にそろえる ---------- */
const BUST=i=>`tug/h_${P2(i)}.webp`,BODY=i=>`tug/b_${P2(i)}.webp`,STG=i=>`tug/stage_${P2(i)}_n.webp`;
const ARTMAP={};GN.forEach((_,i)=>{ARTMAP[GOD.portraits[i]]=BUST(i);ARTMAP[GOD.bodies[i]]=BODY(i);ARTMAP[GOD.stages[i]]=STG(i);(GOD.faces[i]||[]).forEach(u=>ARTMAP[u]=BUST(i));ARTMAP[R7Badges['T0'+P2(i+1)]]=`tug/t_${P2(i)}.webp`;if(DATA.portraits[i])ARTMAP[DATA.portraits[i]]=BUST(i);if(DATA.stages[i])ARTMAP[DATA.stages[i]]=STG(i)});
const CINE=['dialogue','intrusion','ending','moveReplay','godEventPreview','stagePreview','kingRoom'];   /* 物語や技の場面は、作りが別なのでさわらない */
const swapArt=h=>h.replace(/a\/[0-9a-f]{12}\.webp/g,u=>ARTMAP[u]||u);
/* 技の演出（canvas）も同じ絵で描く */
if(typeof gArtImage==='function'){const o=gArtImage;gArtImage=u=>o(ARTMAP[u]||u)}
const top2=(t,back='back()')=>`<header class="nx-mtop">${btn('もどる',back,'nx-back')}<h1>${t}</h1></header>`;
const seg=(name,key,items)=>`<section class="nx-seg"><h2>${name}</h2><div>${items.map(([v,n])=>`<button class="${state[key]===v?'on':''}" aria-pressed="${state[key]===v}" onclick="set('${key}',${typeof v==='number'?v:`'${v}'`})">${n}</button>`).join('')}</div></section>`;
const LV=['弱い','ふつう','強い','とても強い','最強'];
/* 神を選ぶ：1柱だけ大きく。まだ選べない神は、押したときだけ条件を出す */
function pick(){
 const cpu=state.screen==='opponent',key=cpu?'c':'p';if(!isUnlocked(state[key]))state[key]=0;
 const i=state[key],k=state.nxLock,lock=k!=null&&!isUnlocked(k),g=lock?k:i;
 return `<section class="nx nx-pick" style="--gc:${GCOL[g]}">${backOf(g)}
 ${top2(cpu?'相手の神を選ぶ':'自分の神を選ぶ')}
 <div class="nx-phero ${lock?'lock':''}">${bodyOf(g)}<div class="nx-pname"><h2>${lock?'？？？':GN[i]}</h2><p>${lock?`${E(GL[k])}<br>そのあと、乱入してくる神に勝つ`:`得意：${E(strengths[i])}`}</p></div></div>
 <div class="nx-tiles">${GN.map((n,j)=>{const ok=isUnlocked(j);return `<button class="${ok?'':'lock'}${j===g?' on':''}" aria-label="${ok?n:'まだ選べない神'}" aria-pressed="${j===g}" onclick="nxPick('${key}',${j})"><img src="${BUST(j)}" alt=""></button>`}).join('')}</div>
 <footer class="nx-act">${`<button class="nx-go" ${lock?'disabled':''} onclick="confirmPick()">決定</button>`}</footer>
</section>`}
window.nxPick=(key,j)=>{if(isUnlocked(j)){state[key]=j;state.nxLock=null}else state.nxLock=j;beep();render()};
/* 条件：よく変えるものだけ見せて、残りは「くわしく」にしまう */
function rules2(){
 const cpu=state.mode==='cpu',n=available().length,need=cpu?state.goal:state.count==='endless'?0:state.count,g=cpu?state.c:state.p;
 return `<section class="nx nx-rules" style="--gc:${GCOL[g]}">${backOf(g)}
 ${top2(cpu?'試合の決まり':'問題の決まり')}
 <div class="nx-rbody">
  ${cpu?seg('相手の強さ','cpu',LV.map((v,i)=>[i,v]))+seg('勝ち','goal',[[5,'5点先取'],[10,'10点先取']])+seg('考える時間','time',[10,20,30,45,60].map(t=>[t,t+'秒'])):seg('問題の数','count',[[5,'5問'],[10,'10問'],[15,'15問'],['endless','無制限']])}
  <button class="nx-more" aria-expanded="${!!state.nxMore}" onclick="state.nxMore=!state.nxMore;render()">${state.nxMore?'とじる':'問題をくわしく選ぶ'}</button>
  ${state.nxMore?seg('問題のむずかしさ','qdiff',[['all','ぜんぶ'],[1,'★'],[2,'★★'],[3,'★★★']])+seg('問題の形','r13QuestionForm',[['mix','いろいろ'],['all','でたらめ順'],['media','絵や音つき'],['text','文章だけ'],['myth','神話だけ']])+seg('分野','style',[['all','ぜんぶ'],['pick','自分で選ぶ'],['roulette','ルーレット']]).replace(/set\('style',('\w+')\)/g,'selectStyle($1)')+(state.style==='pick'?`<section class="nx-seg cats"><div>${G.map((x,i)=>`<button class="${state.cats.has(i)?'on':''}" aria-pressed="${state.cats.has(i)}" onclick="toggleCat(${i})">${E(x)}</button>`).join('')}</div></section>`:''):''}
 </div>
 <footer class="nx-act">${!n?`<p>${state.style==='pick'&&!state.cats.size?'分野を1つ以上選んでください':'出せる問題がありません。条件を変えてください'}</p>`:n<need?'<p>問題が足りないので、とちゅうで終わります</p>':''}<button class="nx-go" ${n?'':'disabled'} onclick="go(state.style==='roulette'?'wheel':'vs')">次へ</button></footer>
</section>`}
/* 対戦の前：2柱が向かいあうだけ */
function versus(){
 const cpu=state.mode==='cpu',n=available().length,g=cpu?state.c:state.p,road=state.routeSetup||state.run&&!state.run.done;
 const line=[cpu?state.goal+'点先取':state.count==='endless'?'問題は無制限':state.count+'問',cpu?LV[state.cpu]:'',cpu?state.time+'秒':'時間は無制限',state.style==='all'?'':styleText()].filter(Boolean).join('　');
 return `<section class="nx nx-vs ${cpu?'':'solo'}" style="--gc:${GCOL[g]}">${backOf(g)}
 ${top2(road?`知王への道　${(state.run?.index||0)+1}戦目`:cpu?'対戦':'一人プレイ')}
 <div class="nx-vsb"><div class="me"><img src="${BODY(state.p)}" alt=""><b>${GN[state.p]}</b></div>${cpu?`<i>対</i><div><img src="${BODY(state.c)}" alt=""><b>${GN[state.c]}</b></div>`:''}</div>
 <p class="nx-vsl">${E(line)}</p>
 <footer class="nx-act"><button class="nx-go" ${n?'':'disabled'} onclick="startDuel()">はじめる</button></footer>
</section>`}
/* 残りの画面：中身はそのまま、上の帯と「もどる」だけ本編と同じ形に組みかえる（見た目は nx.css の .nx-old） */
function words(game){
 const W={EASY:'弱い',NORMAL:'ふつう',HARD:'強い',EXPERT:'とても強い',MASTER:'最強',WIN:'勝ち',LOSE:'負け',LOCK:'―',ON:'あり',OFF:'なし'},T={'プロフィール':'自分','称号図鑑':'称号','キャラ図鑑':'神'},w=document.createTreeWalker(game,4);let n;
 while(n=w.nextNode()){if(n.parentElement.closest('.question,.answer,.r8-answer-plate,.r08-cinema,.r08-normal'))continue;const v=n.data.replace(/\b(EASY|NORMAL|HARD|EXPERT|MASTER|WIN|LOSE|LOCK|ON|OFF)\b/g,x=>W[x]),k=v.trim(),z=/^SPIN/.test(k)?'回す':k==='CHANCE'?'運命':T[k]&&n.parentElement.closest('.arch-tabs')?T[k]:v;if(z!==n.data)n.data=z}
}
/* 小さい窓（称号の説明・新しい称号）はあとから足されるので、そこでも言葉をそろえる */
if(typeof dialog==='function'){const o=dialog;dialog=function(){const r=o.apply(this,arguments);words(document.getElementById('game'));return r}}
function dress(game){
 const s=state.screen;if(CINE.includes(s)){game.classList.remove('nx-old');return}
 game.classList.add('nx-old');
 game.querySelectorAll('img').forEach(i=>{const u=i.getAttribute('src'),v=ARTMAP[u];if(v){i.setAttribute('src',v);i.classList.add(v.includes('/b_')?'nx-ib':'nx-ih')}});
 game.querySelectorAll('[style*="a/"]').forEach(e=>{const o=e.getAttribute('style'),v=swapArt(o);if(v!==o)e.setAttribute('style',v)});
 /* ことばもそろえる：英語の強さや ON/OFF を日本語に（保存や計算には関係しない、表示だけ） */
 words(game);
 if(s==='battle'){game.querySelector('.top')?.remove();return}
 const top=game.querySelector('.top'),h=game.querySelector('.head h1'),foot=game.querySelector('.foot');if(!top)return;
 const bk=foot&&[...foot.querySelectorAll('button')].find(b=>/戻る/.test(b.textContent)),t=document.createElement('template');
 t.innerHTML=top2(h?h.textContent:'',bk?bk.getAttribute('onclick'):'back()');top.replaceWith(t.content);
 game.querySelector('.head')?.remove();bk?.remove();
 if(foot&&!foot.querySelector('button,.notice-save'))foot.remove();
}
const VIEWS={nxHome:home,nxBattle:battle,nxResult:result,mode:modes,player:pick,opponent:pick,rules:rules2,vs:versus};

/* ---------- 対戦（神との綱引き） ----------
   p：綱の目印の位置。-1 であなたの勝ち、+1 で神の勝ち。神は休まず引き続け、正解するとぐいっと引き戻す。 */
/* 難しさの数字（2026-12-28。変えたら tools/chio_balance.mjs で勝率を出し直す。ふつうの人は1問に約5秒かかる）
   ・綱を引かれるのは考えている間だけ。答えを見ている間は止まる  ・後の神ほど、引く力（D1）と外したときのすべり（S1）が大きい
   ・長い問題は、時間をのばし、そのぶん神の引く力を弱くする（paceOf）
   連打で勝てないための決まり
   ・読む前（1秒より前）に押すと、当たっても力が入らず（HASTYP）、外すと2倍すべる  ・続けて外すほど大きくすべる  ・問題が出てすぐ（0.3秒）の押しは、前の問題の押しすぎとみて数えない */
/*HIKI-BEGIN ここから END までは tools/chio_balance.mjs がそのまま読んで勝率を計算する。
   神ごとの引き方のクセ（2026-12-28）。返すのは、ふだんの引く力の何倍か。5秒で答える人には、どの神もだいたい同じ量になるようにしてある。
   s.t=問題が出てからの秒（長い問題はゆっくり進む） s.p=綱の位置（−1で勝ち） s.turn=何問目 s.all=考えた時間の合計 s.r=問題ごとの乱数 */
const HIKI={
 1:s=>1-.9*Math.cos(s.t*Math.PI*2/3.2),                                  /* ポセイドン：波のように、強く弱く */
 8:s=>{const a=.8+2*s.r;return s.t>a&&(s.t-a)%2.8<.7?3.2:.35},            /* スサノオ：突風。いつ来るか分からない */
 5:s=>s.t%4.5>4.1?11:.12,                                                /* トール：ためて、一気に。ためが終わる前に答えれば引かれない */
 11:s=>Math.min(1.7,.3+.28*s.t),                                         /* ラー：日が昇るように、だんだん強く */
 3:s=>s.t>.6&&(s.t-.6)%1.6<.5?2.7:.25,                                   /* アテナ：一歩ずつ、確実に */
 7:s=>Math.max(.35,2.1-.42*s.t),                                         /* アマテラス：はじめにまぶしく強く、あとは静か */
 10:s=>Math.max(.2,Math.min(2.3,1-1.3*s.p)),                             /* アヌビス：天秤。負けているほど強く引き返す */
 9:s=>[.3,.9,1.9,1][s.turn%4],                                           /* ツクヨミ：新月から満月へ。問題ごとに満ち欠け */
 6:s=>{const a=1.8+3*s.r;return s.t<a?-.35:s.t<a+.45?9:1},                /* ロキ：ゆるめて油断させて、だまし打ち */
 2:s=>Math.max(.3,Math.min(2.3,1+1.2*s.p)),                              /* ハデス：冥界に近づくほど、重くなる */
 4:s=>Math.min(1.7,.4+s.all/95),                                           /* オーディン：長引くほど強く */
 0:s=>HIKI[[1,5,11,8,6][s.turn%5]](s)};                                  /* ゼウス：すべての引き方を使う */
/* ためている度合い（0〜1）。体の動きに使う */
const TAME={5:s=>s.t%4.5>4.1?0:(s.t%4.5)/4.1,0:s=>s.turn%5===1?TAME[5](s):0};
/*HIKI-END*/
const HIKID={1:'波のように、強く弱く引く',8:'突風のように、急に引く',5:'力をためて、一気に引く',11:'だんだん強く引く',3:'一歩ずつ、確実に引く',7:'はじめに、強く引く',10:'追いつめるほど、強く引き返す',9:'月が満ちるほど、強く引く',6:'ゆるめて、だまし打ち',2:'引きこまれるほど、重くなる',4:'長引くほど、強く引く',0:'すべての引き方を使う'};
const PULL=.20,SPEEDP=.12,HASTYP=.10,SLIP=[.09,.15,.22],HASTY=1,QTIME=10,HASTET=8;
const D0=.012,D1=.0006,D2=.003,S1=.10;
const paceOf=q=>Math.max(1,Math.min(1.5,(q.text.length+q.options.join('').length)/50));
const drift=()=>(D0+D1*m.stage+D2*m.loop)*(m.curse?1.6:1)/(m.pace||1);
window.nxStart=()=>{
 const stage=nx.stage,loop=nx.loop,g=godAt(stage);
 m={id:'nx'+Date.now(),stage,loop,god:g,p:0,show:0,vel:0,turn:0,miss:0,qs:pickQs(stage,loop,40),log:[],phase:'answer',kick:0,t:0};
 go('nxBattle');sfx('ui_ready',.7);
};
const cursed=()=>m.loop>0?m.turn%2===1:m.turn%4===3;
function turnStart(){
 clearT();if(state.screen!=='nxBattle'||!m||m.phase==='done')return;
 const q=m.qs[m.turn%m.qs.length];
 m.phase='answer';m.q=q;m.r=Math.random();m.curse=cursed()?CURSE[m.god].k:null;
 const k=m.curse,t=(k==='haste'?HASTET:QTIME)*(m.pace=paceOf(q)),card=document.getElementById('nxCard');m.limit=t;
 const cls=['quake','mirror','moon','storm','stagger'].filter(x=>x===k).join(' ');
 card.innerHTML=`<p class="nx-genre">${E(G[q.g])}</p>
 <p class="nx-q${k==='dark'?' nx-reveal':''}">${E(q.text)}</p>
 <div class="nx-timer"><i style="animation-duration:${t}s"></i></div>
 <div class="nx-opts ${cls}" id="nxOpts">${q.options.map((o,i)=>`<button class="nx-opt" data-i="${i}" onclick="nxAns(${i})"><em>${'ABCD'[i]}</em><span>${E(o)}</span></button>`).join('')}</div>
 <p class="nx-exp" id="nxExp"></p>`;
 m.t0=performance.now();
 /* 問題の場所の高さは決めてあり、上の絵は動かない。入りきらない長い問題だけ、字を少し小さくする */
 {const h=card.querySelector('.nx-q');let z=parseFloat(getComputedStyle(h).fontSize);while(h.scrollHeight>h.clientHeight+1&&z>13){z-=.5;h.style.fontSize=z+'px'}}
 const opts=[...document.querySelectorAll('.nx-opt')];
 // 答えが途中で切れて2行になるときは、1行に入るまで字を少し小さくする（13pxまで。それでも入らない長い答えは2行のまま、元の大きさ）
 opts.forEach(o=>{const s=o.querySelector('span'),f=parseFloat(getComputedStyle(s).fontSize),one=()=>{const r=document.createRange();r.selectNodeContents(s);return new Set([...r.getClientRects()].map(b=>Math.round(b.top))).size<2};let z=f;while(!one()&&z>13){z-=.5;s.style.fontSize=z+'px'}if(!one())s.style.fontSize=''});
 if(k)announce();
 if(k==='bolt'){const v=opts[Math.floor(Math.random()*4)];v.classList.add('bolted');document.querySelector('.nx-battle').classList.add('flash');later(()=>{v.classList.remove('bolted');document.querySelector('.nx-battle')?.classList.remove('flash')},3500)}
 if(k==='wave'){later(()=>{const box=document.getElementById('nxOpts');if(!box||m.phase!=='answer')return;box.classList.add('waving');const ord=shuffle([0,1,2,3]);opts.forEach((o,i)=>{o.style.order=ord[i];const em=o.querySelector('em');if(em)em.textContent='ABCD'[ord[i]]});sfx('ui_wheel',.4)},3000)}
 if(k==='moon'){let n=0;const tick=()=>{if(m.phase!=='answer')return;opts.forEach((o,i)=>o.classList.toggle('lit',i===n%4));n++;later(tick,900)};tick()}
 if(k==='sun'){shuffle([0,1,2,3]).slice(0,2).forEach(i=>opts[i].classList.add('glare'))}
 if(k==='storm'){opts.forEach(o=>{o.style.setProperty('--r',(Math.random()*10-5).toFixed(1)+'deg');o.style.setProperty('--x',(Math.random()*24-12).toFixed(0)+'px')})}
 if(k==='stagger'){opts.forEach((o,i)=>o.style.animationDelay=(i*.9)+'s')}
 later(()=>nxAns(-1),t*1000);
 later(()=>{if(m.phase==='answer')sfx('ui_countdown',.4)},(t-3)*1000);
}
function announce(){
 const b=document.getElementById('nxBanner');if(!b)return;
 b.innerHTML=`<b>${cName(m.god)}</b>`;b.hidden=false;b.classList.remove('in');void b.offsetWidth;b.classList.add('in');
 m.kick=Math.max(m.kick,1);act('special');sfx('move_'+R06PAD(m.god)+'_1',.55);
 later(()=>{b.hidden=true},1500);
}
window.nxAns=i=>{
 if(!m||m.phase!=='answer'||(i>=0&&performance.now()-m.t0<300))return;clearT();m.phase='reveal';
 const q=m.q,ok=i===q.a,el=Math.round(performance.now()-m.t0)/1000,mul=m.curse==='scale'?2:1,hasty=i>=0&&el<HASTY;
 let tug=0;
 if(ok){const left=Math.max(0,1-el/m.limit);tug=(hasty?HASTYP:PULL+SPEEDP*left)*mul;m.miss=0;m.p-=tug;m.vel-=tug*5;m.yank=hasty?.5:1;m.fast=!hasty&&left>.6;act('yanked')}
 else{tug=SLIP[Math.min(m.miss++,SLIP.length-1)]*(1+S1*m.stage)*(hasty?2:1)*(m.curse==='hell'?1.6:1)*mul;m.p+=tug;m.vel+=tug*4;m.kick=1;act('heave')}
 const rec={...q,pick:i<0?null:i,correct:ok,winner:ok?'player':'cpu',elapsed:i<0?null:el,at:Date.now(),matchId:m.id,mode:'cpu'};
 m.log.push(rec);try{state.history.unshift(rec)}catch(e){}
 document.querySelectorAll('.nx-opt').forEach(o=>{const j=+o.dataset.i;o.disabled=true;o.classList.remove('bolted','glare','lit');if(j===q.a)o.classList.add('right');else if(j===i)o.classList.add('wrong')});
 document.getElementById('nxOpts')?.classList.remove('quake','mirror','moon','storm','stagger');
 const pop=document.getElementById('nxPop');
 pop.className='nx-pop '+(ok?'hit':'hurt');pop.innerHTML=ok?`<b>${m.fast?'ぐいっ！':'ぐっ'}</b>`:`<b>${i<0?'時間切れ':'ずるっ'}</b>`;
 void pop.offsetWidth;pop.classList.add('show');
 sfx(ok?'ui_correct':i<0?'ui_timeout':'ui_wrong',.55);
 if(ok&&m.fast)sfx('move_'+R06PAD(m.god)+'_0',.3);
 if(!ok){document.querySelector('.nx-battle')?.classList.add('hurt');const x=document.getElementById('nxExp');x.textContent='答え：'+q.options[q.a];x.classList.add('on')}
 later(()=>document.querySelector('.nx-battle')?.classList.remove('hurt'),600);
 later(nxNext,ok?650:2000);
};
window.nxSkip=e=>{if(m&&m.phase==='reveal'&&!e.target.closest('.nx-chip'))nxNext()};
window.nxNext=()=>{if(!m||m.phase!=='reveal')return;clearT();m.turn++;turnStart()};

/* 神ごとのクセで綱を引く。引く強さ（m.k）と、ため（m.tame）は体の動きにも使う */
function hiki(dt){
 let k=0,c=0;
 if(m.phase==='answer'){const s={t:(performance.now()-m.t0)/1000/(m.pace||1),p:m.p,turn:m.turn,all:m.all||0,r:m.r||0};
  k=HIKI[m.god](s);c=TAME[m.god]?TAME[m.god](s):0;m.all=s.all+dt;m.p+=drift()*k*dt;
  if(k>5&&!(m.k0>5)){m.kick=1;m.vel+=.7;act('heave');sfx('move_'+R06PAD(m.god)+'_0',.28)}}
 m.k0=k;const e=Math.min(3,k);m.k=(m.k??1)+(e-(m.k??1))*Math.min(1,dt*9);m.tame=(m.tame||0)+(c-(m.tame||0))*Math.min(1,dt*(c?12:20));
}
/* 毎フレーム：神が引く → 綱・目印・神の体を連動して動かす */
function loop(now){
 if(!m||state.screen!=='nxBattle'||m.phase==='done')return;
 const dt=Math.min(.05,(now-(m.last||now))/1000);m.last=now;
 if(!document.hidden&&!m.over){hiki(dt);m.t+=dt;m.top=Math.min(m.top||0,m.p)}   /* top：いちばん押したところ */
 /* 表示用の位置はばねで追いかける（ぐいっと引くと、ゆれて止まる） */
 const f=(m.p-m.show)*60-m.vel*9;m.vel+=f*dt;m.show+=m.vel*dt;
 m.kick=Math.max(0,m.kick-dt*1.6);m.yank=Math.max(0,(m.yank||0)-dt*2.2);
 paintTug(now);
 if(!m.over&&(m.p<=-1||m.p>=1)){m.over=true;m.win=m.p<=-1;finish();return}
 m.raf=requestAnimationFrame(loop);
}
/* 細い画面：綱がまん中のとき、左はしの部員の体まで入る神の高さ（部員と神はドットの大きさが同じ） */
const crewCap=(T,W)=>{const C=TUG.radio;return C&&C.rows&&T.rows?W*.55/((ropeMid(C)-.17+.86)*C.w/C.h*C.rows)*T.rows:1e4};
function paintTug(now){
 const F=document.getElementById('nxField');if(!F)return;
 const W=F.clientWidth,H=F.clientHeight,narrow=W<700,c=W*(narrow?.575:.46),span=W*(narrow?.21:.28),x=c+Math.max(-1.08,Math.min(1.08,m.show))*span;
 const god=document.getElementById('nxGod'),body=document.getElementById('nxBody');
 /* 手描きのドット絵の神は、ドット1つの大きさを画面に合わせて決める（部員・舞台も同じ大きさ） */
 {const T0=TUG[m.god];if(T0&&T0.hand&&T0.rows&&body.classList.contains('nx-spr')){const dot=Math.max(2,Math.min(W/130,H/80));god.style.height=(dot*T0.rows)+'px'}}
 /* 細い画面では、神の顔と体が画面の右に切れない大きさにする */
 {const T1=TUG[m.god];if(narrow&&T1&&body.classList.contains('nx-spr')){const r1=T1.w/T1.h,rm=ropeMid(T1);god.style.height=Math.min(H*.64,330,W*.39/((1-rm)*r1),T1.head?W*.39/((T1.head[0]-rm)*r1*.96+.27):1e4,crewCap(T1,W))+'px'}}   /* 最後の項：体を後ろへ反らしたとき（約17度）も、頭が画面に入る高さ */
 const gh=god.clientHeight,gap=W*(narrow?.05:.04),hand=H*.52;
 const K=m.k??1,tame=m.phase==='over'?0:m.tame||0,effort=.4+drift()*8+Math.max(0,K)*.38+m.kick*1.2;            /* 神のふんばり具合 */
 const shake=Math.sin(now/38)*1.6*effort;
 const real=body.classList.contains('nx-spr');
 /* 連番の絵がある神は、綱の端が旗の少し右に来るように立たせる。無い神は今までどおり */
 const T=TUG[m.god];let gx=x+(narrow?W*.06:W*.07);
 if(real){const w=gh*T.w/T.h;gx=x+gap-(ropeMid(T)-T.ax)*w}
 god.style.transform=`translate(${gx+(real?shake*.4:shake)}px,0)`;
 /* 連番の絵がある神はコマを送る（体の動きは絵がやる）。立ち絵しかない神は、踏ん張り（上下のゆれ）と前後の動きで見せる */
 let rope=null;
 /* がんばり（strain）と余裕（relax）：0〜1。負けそう・強く引いているほどがんばり、押しているほど余裕 */
 const strain=Math.max(0,Math.min(1,Math.max(0,-m.show)*1.4+Math.max(0,effort-1)*.9+(m.yank||0)*.5));
 const relax=Math.max(0,Math.min(1,m.show*1.6))*(1-strain);
 if(real)rope=sprite(body,T,godState(now),now,effort,(KUSE[m.god]||1)*(.55+strain*1.3+(1-relax)*.2));
 /* 正解で引いた瞬間・外して引かれた瞬間は、画面ごと揺れる */
 {const q=Math.max(m.yank||0,m.kick>.5?(m.kick-.5)*2:0);F.style.transform=q>.05?`translate(${((Math.random()-.5)*14*q).toFixed(1)}px,${((Math.random()-.5)*10*q).toFixed(1)}px) scale(1.03)`:''}
 /* 体の傾き：引っぱられて負けそうなほど前（綱の方）へつんのめり、押しているときは後ろへ反る。負けたら前へ倒れる */
 let godRot=0,godDy=0;
 if(real&&TUG[m.god]){const TT=TUG[m.god];
  /* がんばり：後ろへ深く反り、しゃがんで、ぶるぶる震える。余裕：まっすぐ立って、ゆったり揺れる。正解で引かれた瞬間は前へぐらっ */
  /* 大げさに（依頼者の希望）：がんばり＝最大22度反る・大きくしゃがむ・激しく震える。余裕＝ふんぞり返ってゆさゆさ揺れる。引かれた瞬間＝前へ28度つんのめる */
  const sway=Math.sin(now/520);
  let rot=strain*22-relax*5+sway*5*relax-(m.yank||0)*28,dy=strain*gh*.035-relax*Math.abs(sway)*gh*.025,tx=strain>.1?Math.sin(now/21)*5.5*strain:0,sx=1+strain*.09+relax*.02*Math.abs(sway),sy=1-strain*.12+relax*.03*Math.abs(sway);
  /* クセ：強く引く間は後ろへぐっと倒れ、ゆるめる間は体を起こす。ためる間は綱の方へ沈みこんで、だんだん震える */
  rot+=Math.max(-1.2,Math.min(2,K-1))*8*(1-(m.yank||0))-tame*20;dy+=tame*gh*.07;tx+=tame>.35?Math.sin(now/19)*5*tame:0;sy-=tame*.11;sx+=tame*.08;
  if(m.phase==='over'){const k=Math.min(1,(now-(m.overT||now))/650);rot=m.win?-82*k*k:6+Math.sin(now/110)*4;dy=m.win?k*k*gh*.04:-Math.abs(Math.sin(now/160))*gh*.03;tx=0;sx=sy=1}
  /* 細い画面では、頭が画面の右から出ない角度までにする（少なくとも7度は反る） */
  if(narrow&&TT.head&&m.phase!=='over'){const wd=gh*TT.w/TT.h,room=W-4-gx-(TT.head[0]-TT.ax)*wd;rot=Math.min(rot,Math.max(7,Math.asin(Math.max(0,Math.min(1,room/(gh*.92))))*180/Math.PI))}
  godRot=rot;godDy=dy;body.style.transformOrigin=`${TT.ax*100}% 100%`;body.style.transform=`translate(${tx.toFixed(1)}px,${dy.toFixed(1)}px) rotate(${rot.toFixed(2)}deg) scale(${sx.toFixed(3)},${sy.toFixed(3)})`;
  if(rope){const a=rot*Math.PI/180,x0=rope[0],y0=rope[1]-gh;rope=[x0*Math.cos(a)-y0*Math.sin(a)+tx,x0*Math.sin(a)+y0*Math.cos(a)+gh+dy]}}   /* 綱の端も一緒に回す */
 else body.style.transform=`translate(${(-m.yank*26).toFixed(1)}px,${(Math.abs(Math.sin(now/110))*3*effort).toFixed(1)}px) scale(${(1+m.yank*.04).toFixed(3)},${(1-Math.abs(Math.sin(now/110))*.015*effort).toFixed(3)})`;
 const dust=document.getElementById('nxDust'),PP=PT(m.god),pdot=gh/(TUG[m.god]&&TUG[m.god].rows||72);
 if(PP)effects(now,PP,pdot,strain,effort,godDy);else dust.style.opacity=Math.min(1,Math.max(m.kick,Math.abs(m.vel)*.8,.15+drift()*6));
 /* プレイヤー側：AI部員がいっしょに引く（絵が届いた部員だけ）。綱の端が旗の少し左に来るように立たせる */
 let sx=0,sy=hand+8,tail=null;
 const crew=document.getElementById('nxCrew');
 if(crew){const fr=F.getBoundingClientRect();let lead=null;
  crew.querySelectorAll('.nx-spr').forEach((el,n)=>{const C=TUG[el.dataset.c],ch=real&&T.rows&&C.rows?gh*C.rows/T.rows:gh*(narrow?.5:.6),cw=ch*C.w/C.h;   /* 神と同じドットの大きさにそろえる */
   el.parentElement.style.height=ch+'px';
   const cx=x-(narrow?W*.012:gap)-(ropeMid(C)-C.ax)*cw-n*cw*(narrow?.43:.55)   /* 細い画面では少し詰めて、3人とも入れる */;
   el.parentElement.style.transform=`translate(${cx}px,0)`;
   const r=sprite(el,C,crewState(now),now+n*170,1,1);
   if(n===0)lead=[cx+r[0],el.parentElement.getBoundingClientRect().top-fr.top+r[1]]});
  if(lead){sx=lead[0];sy=lead[1];const q=[...crew.children].pop();if(q)tail=q.getBoundingClientRect().left-fr.left}}
 /* 綱：部員（いなければ左はし）から神の手まで。張っているほどまっすぐ、ゆるむとたわむ */
 const tense=Math.min(1,.55+effort*.25+m.yank*.4),sag=(1-tense)*28+Math.sin(now/90)*1.2*effort;
 let hx=gx-6,hy=hand+Math.sin(now/38)*1.2;
 if(rope){const gr=god.getBoundingClientRect(),fr=F.getBoundingClientRect();hx=gr.left-fr.left+rope[0];hy=gr.top-fr.top+rope[1]}
 const mx=(sx+hx)/2,my=(sy+hy)/2+sag;                     /* 手から手へまっすぐ。ゆるむと少したわむ */
 const c1y=sy+(my-sy)*2/3,c2y=hy+(my-hy)*2/3;
 const d=`M${sx} ${sy} Q ${mx} ${my} ${hx} ${hy}`;
 if(!PP){document.getElementById('nxRopeP').setAttribute('d',d);document.getElementById('nxRopeH').setAttribute('d',d);document.getElementById('nxRope').setAttribute('viewBox',`0 0 ${W} ${H}`)}
 else drawRope(W,H,PP,pdot/2,[sx,sy,mx,my,hx,hy],x,tail);
 /* 旗：綱の上の、今の位置 */
 const u=Math.max(0,Math.min(1,(x-sx)/((hx-sx)||1))),v=1-u,fy=v*v*v*sy+3*v*v*u*c1y+3*v*u*u*c2y+u*u*u*hy;
 const gd=document.getElementById('nxGauge');
 if(gd){const u=(1+Math.max(-1,Math.min(1,m.show)))/2;if(!PP)gd.style.left=u*100+'%';
  else{gd.style.left=(+gd.dataset.a+(gd.dataset.b-gd.dataset.a)*u)*100+'%';gd.style.transform=`translate(-50%,-50%) rotate(${(-m.vel*10).toFixed(1)}deg) scale(${(1+Math.max(m.yank||0,m.kick)*.18).toFixed(2)})`;const gb=gd.parentElement;gb.querySelector('.nx-gb').style.right=(1-u)*100+'%';gb.querySelector('.nx-gr').style.left=u*100+'%'}}
 const fl=document.getElementById('nxFlag');if(PP&&fl.dataset.z!=pdot){fl.dataset.z=pdot;fl.style.cssText=partCss(m.god,'mark',pdot*.75)+`;margin-left:${-PP.mark[2]*pdot*.375}px`}
 fl.style.transform=`translate(${x}px,${fy+(PP?pdot*.8:-2)}px) rotate(${Math.sin(now/120)*6-m.vel*8}deg)`;
 const fln=document.querySelector('.nx-floorline');if(fln)fln.style.left=c+'px';
 /* ドット絵の舞台：絵のまん中の金の線を中央線に、絵の床（stage.floor）を足もとに合わせる */
 const stg=document.getElementById('nxStage');
 const SG=TUG[m.god]&&TUG[m.god].stage;
 if(stg&&SG.rows){const T2=TUG[m.god],dot=T2.rows?gh/T2.rows:gh/54,DW=SG.cols*dot,D=SG.rows*dot,feet=H*.87;
  const L=Math.min(0,Math.max(W-DW,c-DW*(SG.mid||.5))),Tp=feet-SG.feet*D,k=`${DW|0} ${D|0} ${L|0} ${Tp|0}`;
  if(stg.dataset.k!==k){stg.dataset.k=k;stg.style.backgroundSize=`${DW}px ${D}px`;stg.style.backgroundPosition=`${L}px ${Tp}px`;stg.style.backgroundColor=SG.floor;stg.style.boxShadow=`inset 0 ${Math.max(0,Tp)}px 0 ${SG.sky}`}}
 else if(stg){const fl=TUG[m.god].stage.floor||.8,feet=H*.87,D=Math.max(H*1.02/fl*.92,W/1.5,(H-feet)/(1-fl)+2),DW=D*1.5;
  const L=Math.min(0,Math.max(W-DW,c-DW/2)),T=Math.min(0,feet-fl*D),k=`${DW|0} ${D|0} ${L|0} ${T|0}`;
  if(stg.dataset.k!==k){stg.dataset.k=k;stg.style.backgroundSize=`${DW}px ${D}px`;stg.style.backgroundPosition=`${L}px ${T}px`}}
 /* 顔：ふつう → 必死 → 勝ち誇る／苦しい */
 const face=document.getElementById('nxFace'),fi=m.yank>.3||m.show<-.6?3:m.show>.55||m.kick>.5?2:effort>1?1:0;
 if(face&&face.dataset.i!=fi){face.dataset.i=fi;face.src=GOD.faces[m.god][fi]}
 /* 神の気持ち：頭の上のマンガの記号（0汗 1怒り 2びっくり 3キラッ 4目まわり 5湯気）と、押しているときの青い気 */
 const mp=document.getElementById('nxManpu'),TH=TUG[m.god];
 if(mp&&TH&&TH.head&&real){const dot=gh/(TH.rows||72),w=gh*TH.w/TH.h;
  const ic=m.phase==='over'?(m.win?4:3):m.yank>.3?2:strain>.6?(PP?-1:[0,1,5][Math.floor(now/1100)%3]):strain>.3?(PP?-1:5):m.kick>.5?3:relax>.4&&now%2600<800?3:-1;
  if(PP)sweat(now,PP,dot,hxpOf(TH,w,gh,godRot,godDy),m.phase!=='over'&&(strain>.3||m.yank>.2),W-gx);
  if(ic<0)mp.style.opacity=0;else{const fr=Math.floor(now/(ic===4?220:320))%2,sz=16*dot;   /* 記号のドットは、神のドットと同じ大きさ */
   mp.style.opacity=1;mp.style.width=mp.style.height=sz+'px';mp.style.backgroundSize=`${12*sz}px ${sz}px`;mp.style.backgroundPosition=`${-(ic*2+fr)*sz}px 0`;
   const ra=godRot*Math.PI/180,X0=-TH.ax*w+TH.head[0]*w,Y0=TH.head[1]*gh-gh,hxp=X0*Math.cos(ra)-Y0*Math.sin(ra),hyp=X0*Math.sin(ra)+Y0*Math.cos(ra)+gh+godDy;   /* 頭の位置も体と一緒に回す */
   mp.style.left=Math.min(hxp-sz*.5,W-gx-sz-4)+'px';mp.style.top=(hyp-sz*.9)+'px'}
  const aura=Math.max(0,Math.min(1,m.show*1.4+(m.kick>.5?.4:0)));
  body.style.filter=aura>.05?`drop-shadow(0 0 ${(4+aura*10).toFixed(1)}px rgba(90,180,255,${(aura*.85).toFixed(2)})) drop-shadow(0 3px 2px #0009)`:''}
 /* ドット絵の顔のアップ（6表情：0余裕 1必死 2焦り 3驚き 4悔しい 5勝ち誇る） */
 const pf=document.getElementById('nxPFace');
 if(pf){const pi=m.phase==='over'?(m.win?4:5):m.yank>.3?3:m.show<-.55?2:m.kick>.5?5:effort>1.1?1:0;
  if(pf.dataset.i!=pi){pf.dataset.i=pi;pf.style.backgroundPosition=`${pi*20}% 0`}}
}
/* 綱：神ごとの絵を、手から手までの曲線にそって、細い短冊に切ってつなげる。模様は目印の所を基準にする（引かれると、模様ごと動く） */
function drawRope(W,H,P,z,[x0,y0,mx,my,x1,y1],fx,tail){
 const c=document.getElementById('nxRopeC'),im=PIMG[m.god];if(!c||!im||!im.complete||!im.naturalWidth)return;
 const k=Math.min(2,window.devicePixelRatio||1),cw=Math.round(W*k),ch=Math.round(H*k);if(c.width!==cw||c.height!==ch){c.width=cw;c.height=ch}
 const g=c.getContext('2d'),r=P.rope,at=t=>{const v=1-t;return [v*v*x0+2*v*t*mx+t*t*x1,v*v*y0+2*v*t*my+t*t*y1]};
 g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,cw,ch);g.imageSmoothingEnabled=false;
 const L=Math.hypot(x1-x0,y1-y0),n=Math.max(1,Math.ceil(L/z)),f=(fx-x0)/((x1-x0)||1)*L/z;
 /* 部員の後ろにも、同じ綱を通す（いちばん後ろの部員の、少し後ろまで） */
 if(tail!==null){const e=Math.max(-z*4,tail-z*26);g.setTransform(k,0,0,k,0,0);for(let j=1,X=x0-z;X>e;j++,X-=z)g.drawImage(im,r[0]+((Math.floor(-j-f)%r[2])+r[2])%r[2],r[1],1,r[3],X,y0-P.cy*z,z+.6,r[3]*z)}
 for(let i=0;i<n;i++){const a=at(i/n),b=at((i+1)/n),q=Math.atan2(b[1]-a[1],b[0]-a[0]),co=Math.cos(q)*k,si=Math.sin(q)*k,col=((Math.floor(i-f)%r[2])+r[2])%r[2];
  g.setTransform(co,si,-si,co,a[0]*k,a[1]*k);g.drawImage(im,r[0]+col,r[1],1,r[3],0,-P.cy*z,z+.8,r[3]*z)}
}
/* 力（体の後ろ）と足もと。神が強く引いたとき・負けそうで踏ん張るときに出る。2コマの動きは、大きさをかくかくと変えて作る */
function effects(now,P,z,strain,effort,dy){
 const pw=document.getElementById('nxPower'),ft=document.getElementById('nxDust'),T=TUG[m.god],over=m.phase==='over',w=gwOf(T,z);
 if(pw.dataset.z!=z){pw.dataset.z=z;pw.style.cssText=partCss(m.god,'power',z)+`;left:${(.52-T.ax)*w-P.power[2]*z/2}px;bottom:${z*14}px`;ft.style.cssText=partCss(m.god,'foot',z)+`;left:${-P.foot[2]*z/2}px;bottom:${-z*2}px`}
 if(m.kick>.9&&!over)m.pow=now;                       /* 神がぐっと引いた瞬間 */
 const age=(now-(m.pow||-9e9))/1000,hit=age<1.1&&!over,hold=!over&&strain>.62,f=Math.floor(now/110)%3,g=hit?Math.min(1,.55+age*5):(m.tame||0)>.15&&!over?.45+.65*m.tame:1;
 {const A=document.getElementById('nxGod'),B=pw.parentElement;B.style.height=A.style.height;B.style.transform=A.style.transform}   /* 力の絵は、綱より後ろに置く */
 const tm=over?0:m.tame||0;
 pw.style.opacity=hit?(age>.9?.5:1):hold?[.95,.8,.6][f]:tm>.15?[1,.8,.6][f]*Math.min(1,tm*1.4):0;
 pw.style.transform=`scale(${(g*[1,1.05,.98][f]).toFixed(3)},${(g*[1,1.08,1.02][f]).toFixed(3)})`;
 const go=!over&&(hit||strain>.35||m.yank>.2);
 ft.style.opacity=go?1:0;ft.style.transform=`translateY(${dy.toFixed(1)}px) scale(${[1,1.04,.97][f]},${[1,.8,1.1][f]})`;
}
const gwOf=(T,z)=>(T.rows||72)*z*T.w/T.h;
/* 頭の位置（体と一緒に回したあと） */
const hxpOf=(T,w,h,rot,dy)=>{const a=rot*Math.PI/180,X=(T.head[0]-T.ax)*w,Y=(T.head[1]-1)*h;return [X*Math.cos(a)-Y*Math.sin(a),X*Math.sin(a)+Y*Math.cos(a)+h+dy]};
/* 汗：頭から3つぶが、時間をずらして飛ぶ */
function sweat(now,P,z,[hx,hy],on,room){
 document.querySelectorAll('.nx-sweat').forEach((e,i)=>{
  if(e.dataset.z!=z){e.dataset.z=z;e.style.cssText=partCss(m.god,'sweat',z*.8)+';left:0;top:0'}
  const t=((now/760+i/3)%1),d=[-1,.15,1][i],x=hx-z*8+d*z*(5+13*t),y=hy-z*(1+17*t-13*t*t)+Math.abs(d)*z*2;
  e.style.opacity=on&&t<.88?1:0;e.style.transform=`translate(${Math.min(x,room-P.sweat[2]*z*.8-2).toFixed(1)}px,${y.toFixed(1)}px) rotate(${d*28}deg)`});
}
/* 連番アニメ：今の状況から状態を選び、コマを送る */
function act(k){if(m){m.act=k;m.actT=performance.now()}}
const ropeMid=t=>{const r=t.s.pull.rope;return r.reduce((a,b)=>a+b[0],0)/r.length};
const has=(t,k,alt)=>{if(!t||!t.s)return '';if(t.s[k])return k;for(const a of alt[k]||[])if(t.s[a])return a;return ''};
function godState(now){
 const base=m.show>.45?'push':m.show<-.45?'strain':'pull';
 if(m.over)return {k:m.win?'down':'gloat',t0:m.overT||(m.overT=now)};
 if(m.act){const k={yanked:'yanked',heave:'heave',special:'special'}[m.act];if(k)return {k,t0:m.actT,base}}
 return {k:base};
}
/* AI部員：正解でせーの（yank）、外すとずるずる（slip）、勝ったら跳ねる、負けたら転ぶ */
const CREWS={pull:{fps:6,loop:1},yank:{fps:10},slip:{fps:9},win:{fps:7,loop:1},lose:{fps:8}};
const CREWALT={yank:['pull'],slip:['pull'],win:['pull'],lose:['slip','pull']};
function crewState(now){
 if(m.over)return {k:m.win?'win':'lose',t0:m.overT||(m.overT=now),crew:1};
 if(m.act==='yanked')return {k:'yank',t0:m.actT,crew:1};
 if(m.act==='heave')return {k:'slip',t0:m.actT,crew:1};
 return {k:'pull',crew:1};
}
function sprite(el,t,st,now,effort,tempo){
 const SP=st.crew?CREWS:TUGS,AL=st.crew?CREWALT:TUGALT;
 let k=st.k,a=has(t,k,AL),sp=SP[k]||SP.pull;
 /* 1回きりの動きは、終わったらふだんの引き方に戻る */
 if(!sp.loop&&!m.over){const S=t.s[a];if(now-st.t0>S.n/sp.fps*1000){k=st.base||'pull';a=has(t,k,AL);sp=SP[k]||SP.pull}}
 const S=t.s[a];let i;
 if(sp.loop){const fps=sp.fps*tempo*(k==='pull'?(.8+effort*.25):1);i=Math.floor(now/1000*fps)%S.n}
 else i=Math.max(0,Math.min(S.n-1,Math.floor((now-st.t0)/1000*sp.fps)));   /* 画面の時刻は少し前のことがあり、-1 になると神が一瞬消える */
 const key=a+i,h=el.parentElement.clientHeight,w=h*t.w/t.h;
 if(el.dataset.k!==key){el.dataset.k=key;
  el.style.backgroundImage=`url(tug/${t.id}_${a}.webp?v=${t.v||0})`;
  el.style.backgroundSize=`${S.n*100}% 100%`;el.style.backgroundPosition=`${S.n>1?i/(S.n-1)*100:0}% 0`}
 el.style.width=w+'px';el.style.left=(-t.ax*w)+'px';
 const r=S.rope[i]||S.rope[0];return [-t.ax*w+r[0]*w,h*r[1]];
}
function finish(){
 clearT();m.phase='over';m.overT=performance.now();
 const sec=document.querySelector('.nx-battle');sec?.classList.add(m.win?'won':'lost');
 const pop=document.getElementById('nxPop');pop.className='nx-pop '+(m.win?'hit':'hurt')+' big';pop.innerHTML=`<b>${m.win?'引き倒した！':'引きずりこまれた'}</b>`;void pop.offsetWidth;pop.classList.add('show');
 sfx(m.win?'ui_ko':'ui_wrong',.7);
 document.querySelectorAll('.nx-opt').forEach(o=>o.disabled=true);
 /* 最後の一瞬：勝てば神が前に倒れこみ、負ければ自分が引きずられる */
 const t0=performance.now(),god=document.getElementById('nxGod'),body=document.getElementById('nxBody');
 const step=now=>{const k=Math.min(1,(now-t0)/1100);if(!document.getElementById('nxGod'))return;
  if(body.classList.contains('nx-spr')){if(!m.win)m.show+=.012;paintTug(now)}
  else if(m.win){body.style.transform=`translate(${-60*k}px,${40*k*k}px)`;god.style.opacity=1-k*.6}else{m.show+=.012;paintTug(now)}
  if(k<1)requestAnimationFrame(step);else later(end,500)};
 requestAnimationFrame(step);
}
function end(){
 clearT();const win=!!m.win;
 const top=Math.max(-1,Math.min(0,m.top||0)),why=top<=-.6?'あと少しで勝てた':top<=-.25?'いい勝負だった':'神の力におされた';
 /* 負けたときに見せる1問：最後に選んで外したもの（無ければ、時間切れの問題） */
 const miss=m.log.filter(q=>!q.correct),wrong=miss.filter(q=>q.pick!==null).pop()||miss.pop()||null;
 const first=win&&(()=>{try{return !(NXP.IB.medal.get().chioBeat||[]).includes(m.god)}catch(e){return false}})();
 const pay=(()=>{try{return Math.min(5,NXP.IB.gameLeft())}catch(e){return 5}})();
 m.res={win,why,top,wrong,first,pay,oracle:Math.floor(Math.random()*3)};
 const best=m.log.reduce((a,x)=>{a.c=x.correct?a.c+1:0;a.b=Math.max(a.b,a.c);return a},{c:0,b:0}).b;
 try{state.records.unshift({id:m.id,at:Date.now(),mode:'cpu',p:win?1:0,c:win?0:1,goal:1,total:m.log.length,best,player:state.p??0,opponent:m.god,cpu:Math.min(4,Math.floor(m.stage/3)+m.loop),time:QTIME,style:'nx',log:m.log.slice()});}catch(e){}
 try{checkAwards()}catch(e){}
 try{saveTrial()}catch(e){}
 if(win){if(!nx.beaten.includes(m.god))nx.beaten.push(m.god);nx.stage++;if(nx.stage>=12){nx.stage=0;nx.loop++;m.cleared=true}nx.best=Math.max(nx.best,nx.loop*12+nx.stage)}
 save();
 m.phase='done';go('nxResult');
}
window.nxQuit=()=>{if(!m)return;if(m.phase!=='done'&&!confirm('対戦をやめますか？（負けにはなりません）'))return;clearT();stopLoop();m=null;go('nxHome')};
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
 if(!v){game.classList.remove('nx-on');document.body.classList.remove('nx-mode');const o=oldRender();dress(game);return o}
 game.classList.remove('nx-old');
 if(state.screen!=='nxBattle')clearT();
 game.classList.add('nx-on');document.body.classList.add('nx-mode');
 const y=state.screen==='rules'?game.querySelector('.nx-rbody')?.scrollTop:0;
 game.innerHTML=v();game.dataset.screen=state.screen;if(y)game.querySelector('.nx-rbody').scrollTop=y;
 if(state.screen==='nxBattle'){turnStart();m.last=0;cancelAnimationFrame(m.raf);m.raf=requestAnimationFrame(loop)}
 try{syncMusic()}catch(e){}
};
/* ---------- 音（2026-12-29 に全部入れ替え） ----------
   計算で作った曲と効果音は「不快」と言われてやめた。人が作った曲と、録音された音だけを使う（snd/、credits.html）。
   本体の音の表（AUDIO6）の行き先を差し替えるので、古い画面でも新しい音が鳴る。音を聞いて答える問題の音（R09Media）は問題の中身なので、そのまま */
const SONG={m_menu:['Snow','0zone0ne',136.2576],m_greek:['Ravenbridge Mansion','Krobonil、0zone0ne',73.715],m_norse:['Overworld','0zone0ne',136.258],m_japan:['Demon Hill','0zone0ne',133.6308],m_egypt:['Egypt','0zone0ne',118.1815]};
const LAND=['ギリシャ','北欧','日本','エジプト'],landOf=i=>i<4?1:i<7?2:i<10?3:4; /* 曲は神話の土地ごとに1つ。技の音は神ごと */
const UISE={correct:'yes',wheel_stop:'yes',wrong:'no',timeout:'no',countdown:'tick',wheel:'whoosh',ready:'ready',matchpoint:'ready',ko:'don',award:'up',unlock:'up'};
const EVSE={win:'win',true_ending:'win',absolute:'win',lose:'lose',vs:'ready',intrusion:'iyo',intrusion_boss:'iyo',unlock:'up',award:'up',rank:'up'};
for(const id in AUDIO6){const o=AUDIO6[id],g=o.god,mv=/^move_(\d\d)_(\d)$/.exec(id);
 const f=o.category==='stage'?Object.keys(SONG)[landOf(g)]:o.category==='menu'?'m_menu':o.category==='ending'?'win':mv?'g'+mv[1]+(mv[2]==='0'?'s':''):o.kind==='bgm'?EVSE[id]:UISE[id.slice(3)];
 o.src=f?`snd/${f}.mp3`:'../../snd/press.wav';o.song=SONG[f]?f:'';delete o.path;delete o.bpm}
for(const f in SONG)AUDIO6[f]={title:SONG[f][0],kind:'bgm',category:'room',loop:true,duration:SONG[f][2],god:null,src:`snd/${f}.mp3`,song:f}; /* 音の部屋で聞く用（会っていない神の曲も聞ける） */
FINAL_ASSETS.audio='snd/m_final.mp3';
synthNote=()=>{};r08Noise=()=>{};
/* 曲の mp3 は前後に .5 秒ずつ続きが入っている。真ん中だけを切り出してくり返すと、つなぎ目が切れない。ほどいた曲は大きいので2つまで持つ */
const load6=sound6.load;sound6.load=async function(id){
 const g=AUDIO6[id]?.song;if(!g)return load6.call(this,id);if(!this.init())throw Error('no audio');
 const L=this.songs=this.songs||[];let e=L.find(x=>x.g===g);if(e)L.splice(L.indexOf(e),1);
 else e={g,p:(async()=>{const r=await fetch(AUDIO6[id].src);if(!r.ok)throw Error('missing audio '+id);const b=await this.ctx.decodeAudioData(await r.arrayBuffer()),n=Math.round(SONG[g][2]*b.sampleRate),h=Math.round(b.sampleRate/2),o=this.ctx.createBuffer(b.numberOfChannels,n,b.sampleRate);
  for(let c=0;c<b.numberOfChannels;c++){const s=b.getChannelData(c).subarray(h,h+n),d=o.getChannelData(c);for(let i=0;i<s.length;i++)d[i]=s[i]*1.5}return o})()};
 L.push(e);if(L.length>2)L.shift();
 try{return await e.p}catch(x){const i=L.indexOf(e);if(i>=0)L.splice(i,1);throw x}};
/* 音の部屋：いま流れる5曲だけ。作った人の名前も出す */
audio6SoundView=()=>frame('音の部屋','',`<section class="r06-soundroom"><div class="r06-sound-list">${Object.keys(SONG).map((f,i)=>{const on=state.r06Preview?.id===f;return `<article class="r06-track ${on?'playing':''}"><div class="r06-track-icon">♫</div><div><b>${SONG[f][0]}</b><span>${i?LAND[i-1]+'の神　':'はじめの画面　'}曲：${SONG[f][1]}</span></div><button class="${on?'action':'secondary'}" onclick="audio6Listen('${f}')">${on?'■ 停止':'▶ 試聴'}</button></article>`}).join('')}</div></section>`,foot());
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
