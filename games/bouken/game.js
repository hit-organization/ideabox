/* 町おこし大冒険：しくみ（動き・カメラ・光・場面の切りかえ）。世界の中身は worlds.js */
(async()=>{
const P=(()=>{try{return parent!==window&&parent.IB?parent:null}catch(e){return null}})();
const $=s=>document.querySelector(s),clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t;
/* ---------- 音（IDEA BOX の中なら、そちらの音量に従う） ---------- */
let AC=null;
const tone=(t,f0,f1,d,v,w=0)=>{try{if(P&&P.IB.tone){w?setTimeout(()=>P.IB.tone(t,f0,f1,d,v),w*1000):P.IB.tone(t,f0,f1,d,v);return}
 AC=AC||new (window.AudioContext||webkitAudioContext)();if(AC.state==='suspended')AC.resume();const o=AC.createOscillator(),g=AC.createGain(),n=AC.currentTime+w;o.type=t;o.frequency.setValueAtTime(f0,n);o.frequency.exponentialRampToValueAtTime(Math.max(20,f1),n+d);g.gain.setValueAtTime(v,n);g.gain.exponentialRampToValueAtTime(.0001,n+d);o.connect(g).connect(AC.destination);o.start(n);o.stop(n+d)}catch(e){}};
/* ---------- 絵 ---------- */
const I={},A=await (await fetch('img/atlas.json')).json();
await Promise.all('sky_n sky_d sky_r far_n far_d mid_n mid_d wire ground bank far_bank rail store door lamp hang vend tray_a tray_b truck wheel bins bush c_gear c_memo c_radio school pillar gate tree kasa dai tobi leaf lib_wall lib_far lib_floor case_a case_b case_c case_long hako kakera pad orb sp_bag sp_kasa sp_taiko sp_seat ita goal book ladder step bigbook desk globe sky_f yama cho_a cho_b yatai0 yatai1 yatai2 torii hashira sky_e car car_f track dote home yane shingo kasen sky_a aq_far aq_waku aq_floor suna sango sakana jinbei kurage suiso enchu isu fuda sp_isu inu chari fusen tutu kamera kouji ie6 hito fune tsuki ki sonchou sky_y sky_s sky_u sky_m sky_p b_yuki b_sakura b_umi b_momiji b_yuen fl_yuki fl_sakura fl_umi fl_momiji fl_yuen dama taru kani kiri saku p_yuki p_fune p_sap p_ita p_cup sp_yuki sp_mochi sp_para sp_ochi sp_ball r_yuki r_sakura r_umi r_momiji r_yuen iruka kuruma biru6 bank_yuki bank_umi bank_momiji bank_yuen far_bank_yuki far_bank_umi far_bank_momiji far_bank_yuen'.split(' ').concat(Object.keys(MONO).filter(k=>!MONO[k].i&&!MONO[k].kin).map(k=>'m_'+k)).concat(Object.keys(A.tate).map(k=>'t_'+k)).map(n=>new Promise(r=>{const i=new Image();i.onload=i.onerror=r;i.src=`img/${n}.webp`;I[n]=i})));
/* 金の物：もとの絵の明るさを、金色の段にぬりかえる */
for(const n of KIN){const i=I['m_'+MONO[n].kin],c=document.createElement('canvas'),x=c.getContext('2d');c.width=i.width;c.height=i.height;x.drawImage(i,0,0);const d=x.getImageData(0,0,c.width,c.height),p=d.data,R=[[58,30,8],[150,86,18],[222,146,34],[255,204,72],[255,234,150],[255,252,226]];for(let j=0;j<p.length;j+=4){const v=Math.min(4.99,Math.pow((p[j]*.3+p[j+1]*.59+p[j+2]*.11)/255,.8)*5.2),a=v|0,u=v-a;for(let k=0;k<3;k++)p[j+k]=R[a][k]+(R[a+1][k]-R[a][k])*u}x.putImageData(d,0,0);I['m_'+n]=c}
/* 動く物：横にならんだコマを切り分ける。I['m_名前']＝1コマ目 */
for(const k in MONO){const q=MONO[k];if(A.mono&&A.mono[k])Object.assign(q,A.mono[k]);if(!(q.f>1))continue;const i=I['m_'+k],w=i.width/q.f;for(let n=0;n<q.f;n++){const c=document.createElement('canvas');c.width=w;c.height=i.height;c.getContext('2d').drawImage(i,-n*w,0);I['m_'+k+(n?'_'+n:'')]=c}}
for(const k in A.tate){const q=A.tate[k];DECO['t_'+k]=[q.h,(L,x,a)=>a(L.stall,x+q.w/2-130,-Math.min(150,q.h/2+110),.75),q.lit,q.w]}DECO.kouji=[34];for(const k in MONO){const q=MONO[k],n=q.i||'m_'+k,i=I[n];if(DECO[n])DECO[n][3]=i.width;else DECO[n]=[i.height,q.lit?(L,x,a)=>a(L.glow,x+i.width/2-75,(q.hi||-i.height/2)-50,.8):0,q.lit,i.width]}
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const WN=mk(256,170);{const x=WN.getContext('2d');x.drawImage(I.wire,0,0);x.globalCompositeOperation='source-in';x.fillStyle='#0b1028';x.fillRect(0,0,256,170)}
const BAY=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5].map(v=>v/16);
/* 光の形。明るさを数段に分け、段のさかいを市松のあみでつなぐ（ドット絵の光） */
function light(w,h,rgb,f,n=5){const c=mk(w,h),x=c.getContext('2d'),d=x.createImageData(w,h);for(let y=0;y<h;y++)for(let i=0;i<w;i++){const v=clamp(f(i+.5,y+.5),0,1)*n,q=Math.min(n,Math.floor(v)+(v%1>BAY[(y%4)*4+i%4]?1:0))/n,k=(y*w+i)*4;d.data[k]=rgb[0]*q;d.data[k+1]=rgb[1]*q;d.data[k+2]=rgb[2]*q;d.data[k+3]=255}x.putImageData(d,0,0);return c}
const cone=(w,h,top,rgb)=>light(w,h,rgb,(x,y)=>{const t=y/h,hw=lerp(top,w/2-3,t),e=Math.abs(x-w/2)/hw;return e>1?0:(1-e*e*.75)*(1-.28*t)});
const orb=(w,h,rgb,p=1)=>light(w,h,rgb,(x,y)=>{const a=(x-w/2)/(w/2),b=(y-h/2)/(h/2),r=Math.sqrt(a*a+b*b);return r>1?0:Math.pow(1-r,p)});
const LT={lamp:cone(112,112,7,[255,206,128]),hang:cone(116,122,8,[255,222,150]),glow:orb(150,100,[190,130,70],.9),globe:orb(140,150,[150,112,72],.9),
 store:light(300,120,[176,150,104],(x,y)=>{const e=Math.max(0,Math.abs(x-150)-96)/54,t=y/120;return e>1?0:(1-e)*(1-e)*(.55+.45*t)}),
 aqua:orb(260,190,[110,176,206],.8),vend:orb(90,84,[130,144,170],.9),head:light(150,120,[255,236,184],(x,y)=>{const t=x/150,hw=6+52*Math.min(1,t*1.5),e=Math.abs(y-60)/hw;return e>1?0:(1-e*e*.7)*(1-Math.pow(t,3))}),
 body:orb(170,130,[176,140,92],.7),you:orb(76,76,[96,92,110],.8),
 stall:orb(260,220,[255,190,110],1),red:orb(70,70,[255,80,50],.9),sky:orb(320,300,[200,140,120],.8),
 shaft:light(130,190,[150,96,48],(x,y)=>{const u=x-26-y*.34,e=Math.abs(u-14)/22;return e>1?0:(1-e*e)*(.9-.35*y/190)})};
/* いちどでも走ったか（null＝はじめて） */
const MK='ideabox.bouken.machi';let done=null;try{if(localStorage.getItem(MK)!==null)done=1}catch(e){}
const J=n=>I[n];
/* 夜の町と、ふえていく星 */
const HK='ideabox.bouken.hoshi';let hoshi=0,hn=0;try{hoshi=hn=Math.max(0,parseInt(localStorage.getItem(HK))||0)}catch(e){}
/* 走りはじめと最後の道は、いまの町の景色（絵は oka.js の obi()） */
const MT=MATI.map((q,i)=>({...NIGHT,mt:q,amb:[[74,82,136],[104,114,168],[236,198,196],[250,248,240],[246,218,194],[92,84,142]][i],day:q.yoru?0:1,deco:[['lamp','tree','bush'],['lamp','m_ki','bush'],['m_sakura','bush','m_sakura'],['m_yashi','bush','m_yashi'],['m_momiji','bush','m_kaki'],['lamp','m_ilumi','lamp']][i],back(E){const[s,a,n]=HM.obi(),y=E.G;for(let x=0;x<E.VW;x+=8)m.drawImage(s,0,0,8,320,x,0,8,y+20);if(q.yoru)E.sora();E.tile(m,a,E.c*.12,y-a.height-28);E.tile(m,n,E.c*.35,y-n.height);
 if(q.furu){m.fillStyle='#ffffff';for(let i=0;i<34;i++){const v=q.furu==='yuki',u=(((i*.618)%1+t*.0022*(1+i%3*.5))%1),X=(((i*.377)%1+Math.sin(t*.01+i)*.03-E.c*.0012*(1+i%2)-u*(v?.05:.25))%1+1)%1*E.VW;if(!v)m.fillStyle=q.furu==='momiji'?i%2?'#ff9a3c':'#d8452c':i%2?'#ffc4d6':'#ff9dbb';m.fillRect(X|0,u*y|0,i%3?1:2,v&&i%3?1:2)}}}}));
const town=()=>MT[TT.m];
/* 自分の町とお金（形は oka.js のはじめを見る）。前の形 {b:建てた順, h, p:{建物:空き地}} の記録は、はじめの町へうつす */
const TK='ideabox.bouken.tate',ALL=Object.keys(TATE),kara=()=>({i:[],s:{},g:0,w:'',x:0,q:0});let TT={h:0,m:0,n:1,z:'',u:{},k:0,f:0,t:MATI.map(kara)};
/* 道に出てくる建物は、ぜんぶの町でいちばん大きくした段。前の町の建物も、ついてくる */
function machi(){const l=MACHI.lv={};MACHI.list=[];for(const a of TT.t)for(const[k,,,v]of a.i)if(TATE[k]){if(!l[k])MACHI.list.push(k);l[k]=Math.max(l[k]||0,v)}const q=TT.t[TT.m].i,B=[],K=[];MACHI.jin=0;for(const[k,,,v]of q){const b=TATE[k];MACHI.jin+=b?v:MONO[k].jin||0;(b||MONO[k].t?B:K).push(b?'t_'+k+v:MONO[k].i||'m_'+k)}MACHI.oki=[];/* 大きい物のあいだに、かざりをはさむ */for(let i=0,r=K.length/Math.max(1,B.length+1);i<=B.length;i++){MACHI.oki.push(...K.slice(Math.round(i*r),Math.round((i+1)*r)));if(B[i])MACHI.oki.push(B[i])}MACHI.bag=l[TT.z]?[TT.z]:[]}
/* 金の物を1つもらう。いまの町の「持っている」に入る */
const morau=()=>{const k=KIN[TT.k%KIN.length],s=TT.t[TT.m].s;TT.k++;s[k]=(s[k]||0)+1;return k};
const saveT=()=>{try{localStorage.setItem(TK,JSON.stringify(TT))}catch(e){}};
try{const v=JSON.parse(localStorage.getItem(TK)||'null'),N=(a,lo,hi)=>clamp(Math.floor(+a||0),lo,hi),mono=k=>typeof k==='string'&&(Object.hasOwn(TATE,k)||Object.hasOwn(MONO,k));if(v&&Array.isArray(v.t)){TT.h=N(v.h,0,1e7);TT.n=N(v.n,1,MATI.length);TT.m=N(v.m,0,TT.n-1);TT.z=mono(v.z)?v.z:'';TT.a=typeof v.a==='string'?v.a.slice(0,10):'';TT.k=N(v.k,0,9999);TT.f=N(v.f,0,KIN_MATSURI-1);if(v.u&&typeof v.u==='object')for(const k in v.u)if(typeof v.u[k]==='number')TT.u[k]=v.u[k];
  v.t.slice(0,MATI.length).forEach((a,n)=>{if(!a||typeof a!=='object')return;const o=TT.t[n],l={};for(const q of Array.isArray(a.i)?a.i.slice(0,99):[])if(Array.isArray(q)&&mono(q[0])&&!(TATE[q[0]]&&l[q[0]])){l[q[0]]=1;o.i.push([q[0],N(q[1],0,3),clamp(+q[2]||0,0,1),TATE[q[0]]?N(q[3],1,3):1])}if(a.s)for(const k in a.s)if(mono(k)&&!TATE[k]&&a.s[k]>0)o.s[k]=N(a.s[k],1,99);o.g=N(a.g,0,999);o.w=mono(a.w)?a.w:'';o.wl=N(a.wl,0,3);o.x=a.x?1:0;o.y=a.y||a.x?1:0;o.q=a.q===undefined&&o.i.length?3:N(a.q,0,3);if(o.x)TT.n=Math.max(TT.n,Math.min(MATI.length,n+2))})}
 else if(v&&Array.isArray(v.b)){TT.h=N(v.h,0,1e7);const l={};for(const k of v.b)if(Object.hasOwn(TATE,k))l[k]=Math.min(3,(l[k]||0)+1);Object.keys(l).forEach((k,n)=>{const q=v.p&&v.p[k]>=0&&v.p[k]<8?v.p[k]:[6,7,4,5,2,3,0,1][n];TT.t[0].i.push([k,q>>1,q%2?.74:.26,l[k]])})}}catch(e){}
machi();
/* ---------- 状態 ---------- */
/* 空中でもう一度押すと出る力。直前にいた世界で変わる */
const POW={'':['もう一度跳ぶ'],conv:['光の道'],rain:['傘で飛ぶ'],lib:['跳ねる本'],fest:['打ち上げ花火'],eki:['始発ダッシュ'],aqua:['三回およぐ'],yuki:['雪の大ジャンプ'],sakura:['花びらに乗る'],umi:['イルカジャンプ'],momiji:['木の葉の術'],yuen:['くるくる回転']};
const EXW='忘れ物 はじめての人 おばあちゃん 片手だけ 百人 五分だけ 音だけ 一人きり 雨やどり 交換 内緒 十年後 逆さま となりの席 予約制 無人 半分こ 朝まで 犬も一緒 声を出さずに 一日だけ 使いかけ 知らない人 押すと光る 持ち運べる 早い者勝ち ありがとう 練習中 二人一組 地図'.split(' ');
const NEED=40; /* 光をこの数集めるごとに、ことばが1つふえる */
let pl,cam=0,cy=0,st='menu',t=0,W=null,wk='town',C=null,ring=-1,rc=[0,0],parts=[],stage=0,opts=[],been=[],pool=[],who='gear',endT=0,wordT=0,pw='',LS=[],lights=0,combo=0,comboT=0,runT=0,shake=0,fw=[],fl=0,held=null,flash=0,vv=0,lt=[],skip='aqua',swum=0,dogs=[];const BLC=['#ea5b5b','#f7b53c','#5ab0e0','#7cc27a'];
const dust=(x,y,n,c='#cbbfa8')=>{for(let i=0;i<n;i++)parts.push({x:x+(Math.random()-.5)*8,y,vx:(Math.random()-.5)*1.6,vy:-Math.random()*1,l:14+Math.random()*10,c,g:.03})};
const spark=(x,y,n,c,v=2)=>{for(let i=0;i<n;i++){const a=i/n*6.283;parts.push({x,y,vx:Math.cos(a)*v*(i%2?1:.6),vy:Math.sin(a)*v*(i%2?1:.6),l:18+Math.random()*12,c,g:.02})}};
const shuf=a=>{for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
/* ---------- 毎日の道：日付から決まる、全員おなじ1本。いちばん速かった今日の自分が、光の姿で走る ----------
   端末の記録 KY＝{d:日付, t:いちばん速いコマ数, w:だれで, g:走りの記録, n:走った日の数}。g は6コマごとに3字（進み・高さ・姿）、世界の変わり目は | */
const KK='ideabox.bouken.kyou';let KY={d:'',t:0,w:'gear',g:'',n:0},day=null,rec='',rp=[0,0],gh=null,wx=[],seg=0,hana1=0,kin1='';
try{const v=JSON.parse(localStorage.getItem(KK)||'null');if(v&&typeof v.d==='string')KY={d:v.d,t:Math.max(0,+v.t||0),w:['gear','memo','radio'].includes(v.w)?v.w:'gear',g:typeof v.g==='string'?v.g.slice(0,9000):'',n:clamp(Math.floor(+v.n||0),0,9999)}}catch(e){}
const seed=(s,n)=>{let h=2166136261^n;for(const c of s)h=Math.imul(h^c.charCodeAt(0),16777619);return()=>{h=h+0x6D2B79F5|0;let x=Math.imul(h^h>>>15,1|h);x=x+Math.imul(x^x>>>7,61|x)^x;return((x^x>>>14)>>>0)/4294967296}};
const mazeru=(a,R)=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(R()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
const kyou=()=>new Date(Date.now()+324e5).toISOString().slice(0,10); /* 日本の日付 */
function michi(d){const n=Math.floor(Date.parse(d)/864e5),q=Math.floor(n/6),T=b=>mazeru(Object.keys(HI),seed('hi',b));let l=T(q);const p=T(q-1);if(l[0]===p[5])l=[...l.slice(1),l[0]];const R=seed(d,1);return{d,k:l[((n%6)+6)%6],o:mazeru(Object.keys(WORLDS),R).slice(0,5),w:mazeru(EXW,R).slice(0,2)}}
const lvOf=k=>day?2:MACHI.lv[k];
/* 記録する・読む */
const mae=()=>day&&gh&&st==='play'?maeno():null;
const kaku=()=>{const X=pl.x-wx[seg],d=clamp(Math.round(X-rp[0]),-12,76);rp[0]+=d;rec+=String.fromCharCode(47+d,40+clamp(Math.round((pl.y+230)/3),0,83),40+koma())};
function yomu(g){return g.split('|').map(s=>{const o=[];let x=0;for(let i=0;i+2<s.length;i+=3){x+=s.charCodeAt(i)-47;o.push([x,(s.charCodeAt(i+1)-40)*3-230,clamp(s.charCodeAt(i+2)-40,0,11)])}return o})}
function maeno(){let n=runT/6;if(!gh)return null;for(let s=0;s<gh.length;s++){const a=gh[s];if(n<a.length||s===gh.length-1){const i=Math.min(a.length-1,Math.floor(n)),p=a[i];if(!p)return null;const q=a[i+1]||p,u=n-Math.floor(n);let x=lerp(p[0],q[0],u);if(s===seg)x+=wx[seg];else if(s===seg+1)x+=C.end;else return null;return[x,lerp(p[1],q[1],u),p[2]]}n-=a.length}return null}
/* 世界の変わり目での、今日の自分との差（秒。プラスなら速い） */
const sa=()=>{let n=0;for(let i=0;i<seg;i++)n+=gh[i]?gh[i].length:0;return(n*6-runT)/60};
/* 開いているステージか：前の町の満足度が半分（y）になったら、その町へ行く前でも開く */
const aita=k=>{const m=WORLDS[k].m;return !m||TT.n>m||!!TT.t[m-1].y};
function gate(){if(day){opts=[day.o[stage]];$('#s0').hidden=!opts[0];$('#s1').hidden=true;if(opts[0])$('#s0').textContent=WORLDS[opts[0]].word;MU.prep(opts.filter(Boolean).map(k=>'bed:'+k));return}
 const r=shuf(Object.keys(WORLDS).filter(k=>!been.includes(k)&&k!==skip&&aita(k)));opts=r.slice(0,2);if(!stage&&TT.z==='aqua'&&!opts.includes('aqua'))opts[Math.random()*2|0]='aqua';/* いまの町のステージは、はじめにかならず選べる */const mt=!stage&&Object.keys(WORLDS).find(k=>WORLDS[k].m===TT.m+(TT.t[TT.m].y?1:0)&&aita(k)&&WORLDS[k].m);if(mt&&!opts.includes(mt))opts[opts[0]==='aqua'&&TT.z==='aqua'?1:0]=mt;[0,1].forEach(i=>{const s=$('#s'+i);s.hidden=!opts[i];s.textContent=opts[i]?WORLDS[opts[i]].word:''});MU.prep(opts.map(k=>'bed:'+k))}
const say=(a,b,ms=100)=>{const w=$('#word');w.innerHTML=`<b>${a}</b>`+(b?`<small>${b}</small>`:'');w.className='';void w.offsetWidth;w.className='on';wordT=ms};
function course(w,k,x){W=w;wk=k;C=build(w,x,stage,k,day?seed(day.d,10+seg):null);wx[seg]=x;held=null;LS=[];fw=[]}
function reset(){pl={f:1,run:0,x:60,y:0,vx:0,vy:0,on:true,coy:0,buf:0,land:0,bst:0,inv:0,flip:0,pu:0,dash:0,ride:null,gr:null,kasa:false,fb:null,tr:[],bike:0,bun:0,hov:0,kar:0,iru:0,mag:0};cam=0;cy=0;ring=-1;parts=[];stage=seg=0;swum=0;rec='';rp=[0,0];wx=[];gh=day&&KY.d===day.d&&KY.g?yomu(KY.g):null;MACHI.day=day&&day.k;been=[];pool=[];pw='';lights=0;combo=0;runT=0;endT=0;shake=0;flash=0;vv=0;fw=[];lt=[];MACHI.bag=MACHI.lv[TT.z]?[TT.z]:[];dogs=[];skip=!MACHI.lv.aqua?'aqua':shuf(Object.keys(WORLDS).filter(k=>k!=='aqua'&&!WORLDS[k].m))[0];$('#word').className='';course(town(),'town',60);gate();lamp()}
const lamp=()=>{$('#lt').textContent=lights};
/* ---------- 入力 ---------- */
const K={l:0,r:0,j:0};let jp=0;
const hold=(id,k)=>{const b=$(id),on=e=>{e.preventDefault();K[k]=1;b.classList.add('on');try{b.setPointerCapture(e.pointerId)}catch(_){}},off=()=>{K[k]=0;b.classList.remove('on')};b.addEventListener('pointerdown',on);['pointerup','pointercancel','lostpointercapture'].forEach(n=>b.addEventListener(n,off))};
hold('#bl','l');hold('#br','r');hold('#bj','j');
const key=v=>e=>{if(e.target.tagName==='TEXTAREA')return;const k=e.key;if(k==='ArrowLeft'||k==='a')K.l=v;else if(k==='ArrowRight'||k==='d')K.r=v;else if((k===' '||k==='ArrowUp'||k==='w'||k==='z')&&st==='play'){K.j=v;e.preventDefault()}};
addEventListener('keydown',key(1));addEventListener('keyup',key(0));addEventListener('blur',()=>{K.l=K.r=K.j=0});
/* ---------- 世界の切りかえ：走ったまま。今の画面を写しておき、輪が広がった所から次の世界を見せる ---------- */
function open(cx,cyy){z.globalCompositeOperation='copy';z.drawImage(cv,0,0);z.globalCompositeOperation='source-over';ring=6;rc=[cx,cyy]}
const kugi=()=>{seg++;rec+='|';rp[0]=0};
function enter(k){for(const q of['#s0','#s1']){const s=$(q);s.style.transition='none';s.style.opacity=0;void s.offsetWidth;s.style.transition=''}/* 古い札は、すぐ消す */open(pl.x-Math.round(cam),G+pl.y-20);const last=been[been.length-1]||'';pw=last;if(k){been.push(k);pool.push(WORLDS[k].word);stage++;kugi();course(WORLDS[k],k,pl.x);MU.play(k,last?[last]:[]);say(WORLDS[k].word,gh?(q=>q>=0?`${q.toFixed(1)}秒 リード`:`${(-q).toFixed(1)}秒 おくれ`)(sa()):`空中でもう一度押す：${POW[pw][0]}`,130);if(stage<5)gate();else $('#s0').hidden=$('#s1').hidden=true}
 else{pw=been[4];kugi();course(town(),'asa',pl.x);MU.play('asa',[]);say('箱まで走れ','',80)}
 pl.bst=Math.max(pl.bst,40);pl.ride=pl.gr=null;flash=6;spark(pl.x,pl.y-20,26,'#fff3d0',3);tone('sine',196,784,.5,.08);[587,740,880,1175].forEach((f,i)=>tone('triangle',f,f,.3,.05,.05+i*.06))}
/* ---------- うごき ---------- */
const lnd=x=>C.land.some(([a,b])=>x>=a-6&&x<=b+6),jumpS=()=>tone('triangle',330,660,.12,.05);
function hurt(o){if(pl.inv||pl.dash)return;pl.inv=55;pl.vx*=.35;pl.vy=-3;pl.on=false;pl.ride=null;pl.bst=0;shake=7;const n=Math.min(5,lights%NEED);lights-=n;for(let i=0;i<n;i++)parts.push({x:pl.x,y:pl.y-20,vx:(Math.random()-.3)*3,vy:-2-Math.random()*2,l:40,c:'#ffc54a',g:.14});lamp();tone('square',160,70,.18,.04)}
function take(o){o.g=1;lights++;if(raf!==1)$('#hud').animate([{transform:'scale(1.16)'},{transform:'none'}],{duration:130});combo=comboT?Math.min(combo+1,14):0;comboT=50;tone('triangle',[523,587,659,784,880,1047,1175,1319][combo%8]*(combo>7?2:1),[523,587,659,784,880,1047,1175,1319][combo%8]*(combo>7?2:1),.12,.035);parts.push({x:o.x,y:o.y,vx:0,vy:-.6,l:12,c:'#fff0b0',g:0});
 if(lights%NEED===0){const r=EXW.filter(w=>!pool.includes(w));const w=r[Math.floor(Math.random()*r.length)];pool.push(w);if(C.end-pl.x>560)say(w,'ことばを見つけた',70);spark(pl.x,pl.y-24,20,'#ffd27a',2.6);[659,880,1109,1319].forEach((f,i)=>tone('triangle',f,f,.25,.05,i*.05))}lamp()}
function burst(){const c=['#ffd27a','#ff8a6a','#9fd8ff','#ffb0d0','#c8f0a0'][Math.floor(Math.random()*5)],sx=VW*(.35+.55*Math.random()),y=G-190-Math.random()*50;for(let i=0;i<46;i++){const a=i/46*6.283,r=i%3===0?.55:1;fw.push({x:sx,y,vx:Math.cos(a)*1.9*r,vy:Math.sin(a)*1.9*r,l:60+Math.random()*24,c:i%3===0?'#fff6df':c})}fl=1;fw.bx=sx;tone('sine',95,45,.5,.07)}
function power(J){ /* 空中でもう一度 */
 if(pl.kasa&&pw==='rain'&&wk!=='rain'&&!J)pl.kasa=false;
 if(!pl.buf||pl.on||pl.coy||pl.pu||pl.gr)return;if(pl.vy>2&&pl.y>-16&&pl.y<=0&&lnd(pl.x+pl.vx*4))return;
 pl.buf=0;pl.pu=1;const y=pl.y;pl.flip=1;
 if(pw==='conv'){pl.vy=0;pl.y=y;LS.push({x:pl.x+58,y:y+1,w:150,on:1,l:95,pw:1});pl.flip=0;[784,988,1175].forEach((f,i)=>tone('triangle',f,f,.18,.045,i*.04))}
 else if(pw==='rain'){pl.vy=-4.6;pl.kasa=true;pl.flip=0;tone('sine',300,560,.2,.05)}
 else if(pw==='lib'){pl.vy=-7.4;spark(pl.x,y,12,'#fff6df',2);LS.push({x:pl.x,y,w:0,l:22,bk:1});tone('triangle',392,880,.22,.055)}
 else if(pw==='fest'){pl.vy=-5.2;pl.vx=pl.f*4;pl.bst=26;['#ffd27a','#ff8a6a','#9fd8ff'].forEach((c,i)=>spark(pl.x,y-10,14,c,1.6+i*.8));tone('sine',130,50,.35,.09);tone('triangle',1200,500,.25,.015,.04)}
 else if(pw==='eki'){pl.dash=24;pl.vy=0;pl.vx=pl.f*5;pl.flip=0;pl.bst=40;tone('sawtooth',220,660,.22,.03)}
 else if(pw==='aqua'){pl.vy=-4.2;pl.pn=(pl.pn||0)+1;pl.pu=pl.pn>2?1:0;pl.flip=0;pl.vx=Math.max(pl.vx,2.6);bub(9);tone('sine',300+pl.pn*70,560+pl.pn*110,.16,.055)}
 else if(pw==='yuki'){pl.vy=-4.6;pl.flip=0;pl.vx=pl.f*5;pl.bst=60;pl.kar=44;spark(pl.x,y,20,'#ffffff',2.4);tone('sine',240,900,.34,.05)}
 else if(pw==='sakura'){pl.vy=-1.4;pl.hov=52;pl.flip=0;pl.bst=52;[659,784,988].forEach((f,i)=>tone('triangle',f,f*1.02,.24,.04,i*.06))}
 else if(pw==='umi'){pl.vy=-8.2;pl.flip=0;pl.vx=pl.f*Math.max(3,Math.abs(pl.vx));pl.iru=36;pl.iy=y;pl.ix=pl.x;spark(pl.x,y,18,'#dffaff',2.6);tone('sine',500,1500,.18,.05);tone('sine',900,1700,.14,.04,.12)}
 else if(pw==='momiji'){spark(pl.x,y-14,18,'#ff9a3c',2.4);pl.x+=pl.f*96;pl.vy=-4;pl.inv=Math.max(pl.inv,14);spark(pl.x,y-14,18,'#d8452c',2.4);tone('triangle',300,1200,.1,.05);tone('triangle',1200,600,.12,.04,.08)}
 else if(pw==='yuen'){pl.vy=-5.6;pl.mag=70;pl.bst=40;tone('sine',300,1300,.4,.05);tone('triangle',600,1500,.3,.03,.08)}
 else{pl.vy=-5;jumpS()}}
const bub=n=>{for(let i=0;i<n;i++)parts.push({x:pl.x-6-Math.random()*8,y:pl.y-10-Math.random()*20,vx:-Math.random()*.6,vy:-.5-Math.random(),l:24+Math.random()*24,c:Math.random()<.5?'#dffaff':'#9fe2f2',g:-.012})};
function step(){t++;if(st==='menu'){HM.step();return}
 parts.forEach(p=>{p.x+=p.vx;p.y+=p.vy;p.vy+=p.g;p.l--});parts=parts.filter(p=>p.l>0);if(wordT&&!--wordT)$('#word').classList.add('off');
 if(ring>=0){ring+=4+ring*.075;if(ring>Math.hypot(VW,VH)+20)ring=-1}
 shake*=.82;if(shake<.3)shake=0;if(flash)flash--;if(comboT)comboT--;LS=LS.filter(p=>--p.l>0);fl*=.95;
 if(wk==='fest'){fw.forEach(p=>{p.x+=p.vx;p.y+=p.vy;p.vx*=.965;p.vy=p.vy*.965+.018;p.l--});const b=fw.bx;fw=fw.filter(p=>p.l>0);fw.bx=b;if(t%95===20)burst()}
 if(st==='card'||st==='goal'){endT++;if(st==='goal'){pl.y+=pl.vy;pl.vy+=GR;pl.vx=0;if(endT===26){pl.gone=1;shake=9;spark(C.goal,-56,40,'#ffd27a',3.4);spark(C.goal,-56,30,'#fff',2);tone('sine',120,50,.3,.1);[523,659,784,1047,1319].forEach((f,i)=>tone('triangle',f,f,.6,.05,i*.07))}lt.push(pl.gone?[C.goal,-34]:[pl.x,pl.y]);if(lt.length>90)lt.shift();if(endT>30&&endT<96&&endT%5===0&&(endT-30)/5<=tail()){const n=(endT-30)/5;tone('triangle',523*Math.pow(2,n/12),523*Math.pow(2,n/12),.14,.04);shake=2;spark(C.goal,-54,6,'#ffe9a8',1.6)}
   if(endT===104){TT.h+=lights+HOBI;stars();saveT();save();st='card';card()}}else{/* 箱を見える所へ寄せて、花火を上げつづける */const w=innerWidth>innerHeight?.74:.5;cam+=(C.goal+4-VW*w-cam)*.07;if(endT%38===0){const x=C.goal+(Math.random()-.5)*Math.min(VW,240)*.9,y=-150-Math.random()*Math.max(20,G-190),c=BLC[endT/38%4|0];spark(x,y,30,c,2.6);spark(x,y,14,'#fff',1.3)}}walk();return}
 if(day&&runT%6===0)kaku();runT++;if(wk==='asa'&&pl.x>C.goal-900&&runT%16===0){const x=pl.x+(Math.random()*.9-.2)*VW,y=-120-Math.random()*Math.max(20,G-190),c=BLC[runT/16%4|0];spark(x,y,26,c,2.6);spark(x,y,10,'#fff',1.3)}if(pl.bun)pl.bun--;if(pl.bike&&!--pl.bike){dust(pl.x,pl.y,10);tone('triangle',500,240,.16,.05)}if(pl.bike&&(pl.swim||held||pl.gr))pl.bike=0;walk();const J=K.j;if(J&&!jp)pl.buf=8;jp=J;
 for(const q of C.springs)if(q.f)q.f=q.f>16?0:q.f+1;for(const p of C.pads)if(p.f)p.f--;for(const p of C.plats)p.b*=.86;
 /* 電車 */
 const T=C.train;if(T){if(T.go){T.v=Math.min(2.7,T.v+.06);if(T.x0+472>=T.b-6)T.v=0;T.x0+=T.v;if(T.v&&t%13===0)tone('sine',120,70,.05,.025)}T.p=T.p||{w:462,y:-44,on:1,tr:1};T.p.x=T.x0+236;T.p.vx=T.v}
 /* ちょうちん */
 for(const a of C.swings){a.om-=.0034*Math.sin(a.th);if(a!==held)a.om*=.985;a.th+=a.om;if(a.cd)a.cd--;a.hit*=.92;a.X=a.x+SL*Math.sin(a.th);a.Y=-150+SL*Math.cos(a.th)}
 if(!held&&!pl.on&&!pl.gr){const a=C.swings.find(a=>!a.cd&&Math.abs(a.X-pl.x)<26&&Math.abs(a.Y+34-pl.y)<30);if(a){held=a;a.hit=1;a.n=0;a.dx=pl.x-a.X;a.dy=pl.y-a.Y-38;a.om=Math.max(.036,pl.vx*.014);pl.buf=0;pl.pu=0;pl.kasa=false;pl.dash=0;tone('triangle',523,784,.14,.05);if(a.i)burst()}}
 if(held){const a=held;a.n++;a.dx*=.74;a.dy*=.74;pl.x=a.X+a.dx;pl.y=a.Y+38+a.dy;pl.vx=pl.vy=0;pl.f=a.om>=0?1:-1;if(Math.hypot(a.th,a.om/.0583)<.9)a.om*=1.025;
  if(pl.buf||(K.r&&a.n>120&&a.om>.03)){pl.vx=Math.max(1,SL*a.om*1.2);if(a.om<0)pl.vx=-1.5;pl.vy=-4.7-Math.max(0,a.om*20);pl.bst=20;pl.buf=0;a.cd=40;held=null;pl.flip=1;jumpS()}follow();return}
 /* 電線すべり */
 if(pl.gr){const w=pl.gr;if(w.co){const s=C.wy(w,Math.min(w.x1,pl.x+3))-C.wy(w,pl.x);pl.vx=clamp(pl.vx+s*.07+.012,3.3,6.6)}else pl.vx=Math.min(w.sl?6:4.4,pl.vx+(w.sl?.09:.05));pl.x+=pl.vx;if(w.nx&&!pl.buf&&pl.x>=w.x1){pl.gr=w.nx;pl.y=C.wy(w.nx,pl.x);pick();follow();return}pl.y=C.wy(w,pl.x);if(t%2===0)parts.push({x:pl.x-6,y:pl.y,vx:-1-Math.random(),vy:-Math.random()*1.4,l:12,c:Math.random()<.5?'#fff6d8':'#ffb84a',g:.1});if(t%5===0)tone('sawtooth',300+pl.vx*60,280+pl.vx*60,.06,.008);pl.pu=0;
  if(pl.buf||pl.x>=w.x1-(w.nx?0:4)){const j=pl.buf;pl.gr=null;pl.buf=0;pl.vy=(w.sl||w.co&&!w.nx)&&pl.x>w.x1-40?w.sn?-7.4:-6.4:j?-JV:-3.4;pl.bst=w.sl?60:40;pl.flip=1;jumpS()}pick();follow();return}
 /* 大水そう：押すたびに、ひとかき */
 const tk=C.tanks.find(q=>pl.x>q[0]&&pl.x<q[1]&&pl.y>(pl.swim?-176:-158));if(!!tk!==!!pl.swim){pl.swim=tk?1:0;for(let i=0;i<20;i++)parts.push({x:pl.x+(Math.random()-.5)*10,y:pl.y-Math.random()*40,vx:(Math.random()-.5)*2.4,vy:-1-Math.random()*2.4,l:30,c:'#dffaff',g:.1});tone('sine',tk?520:260,tk?160:620,.24,.06);if(!tk){pl.on=false;pl.ride=null;pl.vy=-5.4;pl.flip=1;pl.pu=0}else{pl.flip=0;if(!swum){swum=1;say('泳げ','押すたびに、ひとかき',80)}}pl.bst=40}
 if(tk&&pl.buf){pl.buf=pl.coy=0;pl.on=false;pl.ride=null;pl.jmp=0;pl.vy=-2.75;pl.bst=Math.max(pl.bst,16);bub(5);tone('sine',300,520,.13,.05)}
 /* 舟：ゆれる。乗っているあいだ前へ進む。つり橋の板：ふむと少しして落ちる */
 for(const p of C.plats){if(p.su){const on=pl.ride===p;p.go=p.go||0;if(on&&!p.st){p.st=1;tone('sine',160,330,.3,.06);tone('triangle',392,784,.18,.04,.05)}if(on&&p.fast)pl.fb=p;const v=p.st&&p.go<(p.fast||64)?p.fast?4.6:4.2:0;p.vx=(p.vx||0)+(v-(p.vx||0))*.12;if(!v&&p.vx<.05)p.vx=0;/* 乗りそこねても、下にすべりこんでくる */if(p.fast&&!p.st&&pl.x>p.x+20&&p.go<p.fast*.6)p.vx=Math.min(7,pl.x-p.x);p.x+=p.vx;p.go+=p.vx;p.y=p.nami?p.y0-Math.round(38*(1-Math.cos(p.go*.02243))):p.y0+Math.round(Math.sin((p.ti=(p.ti||0)+1)*.05+p.mv)*4);if(p.vx>2&&runT%2)parts.push({x:p.x-p.w/2,y:Math.min(6,p.y+14),vx:-1-Math.random()*1.5,vy:-1-Math.random()*1.4,l:22,c:runT%4===1?'#ffffff':W.splash,g:.1})}
  if(p.cup!==undefined){p.ti=(p.ti||0)+1;const a=p.ti*.045+p.cup,x=p.x0+Math.cos(a)*16;p.vx=p.x-x?x-p.x:0;p.x=x;p.y=p.y0+Math.round(Math.sin(a)*14)}
  if(p.fal&&(p.ft||pl.ride===p)){p.ft=(p.ft||0)+1;if(p.ft===1)tone('triangle',240,170,.05,.03);if(p.ft>20){p.fv=(p.fv||0)+.22;p.y+=p.fv;if(p.y>11){p.w=0;if(pl.ride===p)pl.ride=null}}}}
 for(const o of C.hits)if(o.rv&&!o.fly&&!o.hit&&o.x-pl.x<330){o.x-=o.rv;o.ro=(o.ro||0)-o.rv/13;if(!lnd(o.x+13)){o.fv=(o.fv||0)+.2;o.y+=o.fv}}
 for(const o of C.hits)if(o.mv!==undefined)o.y=o.y0+Math.round(Math.sin(t*.035+o.mv)*24);
 const go=(K.r?1:0)-(K.l?1:0),mx=pl.bike?4.9:pl.bst?4:tk?2.9:2.35+stage*.12+(TT.n>1&&!day?.15:0);if(pl.bst)pl.bst--;
 if(pl.dash){pl.dash--;pl.vy=0;pl.vx=pl.f*4.9}
 else if(go){const a=go*pl.vx<0?.3:pl.on?.15:.12;if(go*pl.vx<mx)pl.vx=go*Math.min(mx,go*pl.vx+a);else pl.vx-=go*.03;pl.f=go}else pl.vx*=pl.on?.86:.985;if(Math.abs(pl.vx)<.05)pl.vx=0;if(pl.lock){pl.lock--;if(go>=0&&!pl.pu)pl.vx=pl.lv}
 if(pl.buf)pl.buf--;if(pl.on)pl.coy=7;else if(pl.coy)pl.coy--;
 if(pl.buf&&pl.coy){pl.vy=-JV;pl.buf=pl.coy=0;pl.on=false;pl.jmp=1;if(pl.ride&&pl.ride.vx&&!pl.ride.fast&&pl.ride.cup===undefined){pl.vx+=pl.ride.vx*.5;pl.bst=30}pl.ride=null;dust(pl.x,pl.y,4);jumpS()}
 power(J);
 if(!J&&pl.jmp&&pl.vy<-2.4)pl.vy=-2.4;if(pl.vy>=0)pl.jmp=0;
 if(pl.kar)pl.kar--;if(pl.iru)pl.iru--;if(pl.hov){pl.hov--;pl.vy=J?-1.1:.2;parts.push({x:pl.x+(Math.random()-.5)*26,y:pl.y+2,vx:-pl.vx*.3,vy:.3+Math.random()*.5,l:26,c:t%2?'#ffc4d6':'#ff9dbb',g:.01})}else if(!pl.dash)pl.vy=tk?Math.min(pl.vy+.105,1.7):Math.min(pl.vy+(pl.kar?GR*.55:GR),6.5);if(tk&&t%14===0)bub(1);
 const q=C.winds.find(q=>Math.abs(pl.x-q.x)<q.w/2+8);if(q&&!pl.on){if(!pl.kasa)tone('sine',300,700,.3,.05);pl.kasa=true;pl.jmp=0;pl.vy+=((pl.y<-170?0:-6.4)-pl.vy)*.17-GR*.6;pl.pu=0}
 if(pl.kasa&&pl.vy>.95)pl.vy=.95;
 const ox=pl.x,oy=pl.y,was=pl.on;if(pl.ride&&pl.ride.vx)pl.x+=pl.ride.vx;pl.x+=pl.vx;/* 速い舟・波：とんでも舟からはなれない */if(pl.fb){const q=pl.fb;if(pl.ride&&pl.ride!==q||pl.on&&!pl.ride||q.go>=q.fast-4){if(q.go>=q.fast-4){pl.vx=4.4;pl.bst=50}pl.fb=null}else{/* はしに乗ったときは、すこしずつ寄せる */const d=clamp(pl.x,q.x-16,q.x+16)-pl.x;pl.x+=clamp(d,-3,3)}}if(pl.x<cam+8)pl.x=cam+8;pl.y+=pl.vy;if(tk&&pl.y<-129&&pl.vy<0)pl.vy*=.6;if(pl.y<-215&&pl.vy<0)pl.vy*=.72;if(T&&pl.ride===T.p&&pl.x>T.x0+458&&T.v){pl.x=T.x0+458}
 let on=false,ride=null;
 if(lnd(pl.x)&&pl.y>=0){pl.y=0;on=true}
 if(!on&&pl.vy>=0)for(const p of T?[...C.plats,...LS,T.p]:LS.length?[...C.plats,...LS]:C.plats)if(p.w&&Math.abs(pl.x-p.x)<p.w/2+6&&((oy<=p.y+2&&pl.y>=p.y)||(was&&Math.abs(oy-p.y)<10&&pl.vy<1))){pl.y=p.y;on=true;ride=p;if(!was&&!p.pw)p.b=-1;if(p.tr&&!T.go){T.go=1;tone('sine',660,660,.14,.04);tone('sine',880,880,.2,.04,.14)}break}
 if(!on&&pl.vy>=0&&!pl.dash)for(const w of C.wires)if(pl.x>w.x0&&pl.x<w.x1-12){const y=C.wy(w,pl.x);if(oy<=y+5&&pl.y>=y-1){pl.gr=w;pl.y=y;pl.vx=Math.max(3,pl.vx);pl.kasa=false;pl.flip=0;tone('sawtooth',500,300,.12,.02);break}}
 /* 水に落ちても止まらない：はね返って先へ */
 if(!on&&pl.y>12){pl.y=12;pl.vy=-6.6;pl.vx=Math.max(pl.vx*.7,1.7);pl.pu=0;pl.jmp=0;pl.kasa=false;pl.bst=0;pl.f=1;const c=(W||NIGHT).splash;for(let i=0;i<18;i++)parts.push({x:pl.x+(Math.random()-.5)*14,y:12,vx:(Math.random()-.5)*2.6,vy:-1.6-Math.random()*2.6,l:34,c,g:.13});const n=Math.min(3,lights%NEED);lights-=n;lamp();shake=4;tone('sine',420,120,.2,.06)}
 if(on){pl.lock=pl.up=0;if(!was&&pl.vy>2){pl.land=5;dust(pl.x,pl.y,5);tone('sine',150,80,.06,.04)}pl.vy=0;pl.pu=ride&&ride.pw?1:0;pl.pn=0;pl.kasa=false;pl.flip=pl.hov=pl.kar=0;pl.jmp=0}
 pl.on=on;pl.ride=ride;if(pl.land)pl.land--;if(pl.inv)pl.inv--;if(pl.flip){pl.flip++;if(pl.flip>22)pl.flip=0}
 for(const s of C.springs)if(Math.abs(pl.x-s.x)<19&&pl.vy>=0&&pl.y>=s.y-(s.y?6:16)&&oy<=s.y+6){s.f=1;pl.y=Math.min(pl.y,s.y-(s.y?4:14));pl.vy=upV(s.h);pl.on=false;pl.ride=null;pl.jmp=0;pl.flip=1;pl.pu=0;if(s.vx&&pl.vx<s.vx)pl.vx=s.vx;if(s.k){pl.lock=24;pl.lv=s.vx;for(let i=0;i<22;i++)parts.push({x:s.x+(Math.random()-.5)*30,y:4,vx:(Math.random()-.5)*3,vy:-2-Math.random()*3,l:34,c:i%2?'#ffffff':'#aeeef8',g:.14});tone('sine',700,1700,.16,.05);tone('sine',1000,1900,.14,.04,.12)}if(s.n){pl.lock=30;pl.lv=s.vx;pl.up=30;shake=5;tone('sine',90,900,.5,.07);spark(s.x,-28,20,'#ffb84a',2.4)}tone('triangle',392,1047,.2,.055);dust(s.x,s.y,6,'#fff6df');break}
 if(pl.on)for(const p of C.pads)if(!p.f&&Math.abs(pl.x-p.x)<22&&Math.abs(pl.y-(p.y||0))<2){p.f=40;pl.vx=4.4;pl.f=1;pl.bst=70;shake=2;tone('sawtooth',180,720,.25,.03);tone('sine',90,240,.25,.07)}
 if(pl.up){parts.push({x:pl.x,y:pl.y,vx:(Math.random()-.5)*.8,vy:1,l:20,c:t%2?'#ffd27a':'#ff8a6a',g:.05});if(!--pl.up)hana(pl.x,pl.y-18)}
 pick();
 const r0=Math.floor(pl.run);if(on)pl.run+=Math.abs(pl.vx)*.085;if(on&&Math.floor(pl.run)!==r0&&Math.floor(pl.run)%3===0){tone('sine',110,70,.04,.016);dust(pl.x-6*pl.f,pl.y,1)}
 if(pl.x>C.end&&ring<0){if(wk==='asa'){{st='goal';endT=0;if(day)owari();pl.x=C.goal;pl.on=false;const d=pl.y;pl.vy=-7.4;pl.flip=1;pl.y=Math.min(d,0);jumpS()}}else if(stage<5)enter(opts[opts[1]&&pl.y>-30?1:0]);else enter(null)}
 follow()}
const SL=66;
/* 横長の画面のはじめ：題名に重なる高い物は描かない */
/* 部員の体：立っているときは幅14・高さ26、泳いでいるときは丸。絵より少しだけ小さくして、かすっただけでは当たらない */
function bump(o){const H=HIT[o.n];if(H.r)return Math.hypot(o.x+o.w/2-pl.x,o.y-H.c-(pl.y-17))<H.r+(pl.swim?9:10);return H.some(([l,r,h])=>pl.x+7>o.x+l&&pl.x-7<o.x+r&&pl.y-1>o.y-h+3&&pl.y-28<o.y)}
const tail=()=>Math.min(14,Math.ceil(lights/10)),save=n=>{try{localStorage.setItem(MK,n===undefined?done:n)}catch(e){}};
/* 花火：空で大きく開く */
const hana=(x,y)=>{const c=['#ffd27a','#ff8a6a','#9fd8ff','#ffb0d0','#c8f0a0'][Math.random()*5|0];for(let i=0;i<96;i++){const a=i/96*6.283,r=[3.4,2.5,1.6,.8][i%4];parts.push({x,y,vx:pl.vx*.5+Math.cos(a)*r,vy:Math.sin(a)*r,l:52+Math.random()*20,c:i%4===3?'#fff6df':i%4===1?'#fff0b0':c,g:.022,s:3})}flash=3;shake=5;tone('sine',95,45,.5,.09)};
const hito=()=>{const o=[[pl.x,pl.y]];if(pl.bun)for(let i=1;i<=lvOf('shashin');i++)o.push([pl.x-i*7,pl.y-i*32]);return o};
/* 走りきったごほうび（万円） */
const HOBI=50;
const stars=()=>{hoshi+=lights;try{localStorage.setItem(HK,hoshi)}catch(e){}};
/* 犬：部員の後ろを走り、近くの光を取ってくる */
function walk(){const n=MACHI.lv.inu||0;while(dogs.length<n)dogs.push({x:pl.x-30-dogs.length*20,y:0,f:1,o:null});dogs.length=n;const R=st==='play'?[74,92,110][n-1]:0;dogs.forEach((d,i)=>{if(d.x<cam-90||d.x>cam+VW+90){d.x=cam-20-i*18;d.o=null}
  if(d.o&&(d.o.g||st!=='play'))d.o=null;if(R&&!d.o&&(t+i*5)%6===0){let b=1e9;for(const o of C.orbs)if(!o.g&&o.x>pl.x-40&&o.x-pl.x<R&&Math.abs(o.y-pl.y+14)<R&&!dogs.some(q=>q.o===o)){const e=Math.hypot(o.x-d.x,o.y-d.y);if(e<b){b=e;d.o=o}}}
  const tx=d.o?d.o.x-8:pl.x-(26+i*17)*pl.f,ty=d.o?d.o.y+8:Math.min(0,pl.y),v=d.o?7.5:Math.max(3.2,Math.abs(pl.vx)+1.6),dx=tx-d.x,dy=ty-d.y,q=Math.hypot(dx,dy);d.mv=q>2;if(q<=v){d.x=tx;d.y=ty;if(d.o){take(d.o);d.o=null}}else{d.x+=dx/q*v;d.y+=dy/q*v}if(Math.abs(dx)>3)d.f=dx>0?1:-1;else if(!d.o)d.f=pl.f})}
function pick(){const mg=pl.mag?(pl.mag--,60):0;for(const o of C.orbs)if(!o.g)for(const[hx,hy]of hito())if(Math.abs(o.x-hx)<17+mg&&Math.abs(o.y-(hy-16))<24+mg){take(o);break}
 for(const r of C.rides)if(!r.g&&Math.abs(r.x-pl.x)<18&&pl.y>-34){r.g=1;if(r.n==='chari'){pl.bike=140+lvOf('chari')*80;pl.vx=Math.max(pl.vx,4);[880,1175,880,1175].forEach((f,i)=>tone('triangle',f,f,.12,.05,i*.08))}else{pl.bun=170+lvOf('shashin')*40;flash=9;shake=3;tone('square',1600,300,.09,.03);[784,1047,1319].forEach((f,i)=>tone('triangle',f,f,.3,.05,.08+i*.06))}}
 for(const[i,f]of C.fus.entries())if(!f.g&&Math.abs(f.x-pl.x)<22&&Math.abs(pl.y-14-f.y)<28){f.g=1;const n=C.fus[i+1],V=5.2;pl.vy=-V;pl.on=false;pl.jmp=pl.pu=pl.buf=0;pl.kasa=false;pl.flip=1;const e=n&&n.x-pl.x<140?n:{x:pl.x+92,y:f.y},T=(V+Math.sqrt(Math.max(0,V*V+2*GR*(e.y+14-pl.y))))/GR;pl.lock=Math.round(T);pl.lv=clamp((e.x-pl.x)/T,1.5,4);spark(f.x,f.y,16,BLC[f.c],2.2);tone('triangle',440*Math.pow(2,i/6),880*Math.pow(2,i/6),.14,.06);tone('square',900,200,.04,.02)}
 for(const b of C.boxes)if(!b.hit&&Math.abs(b.x-pl.x)<19&&pl.y>b.y-20&&pl.y-32<b.y){b.hit=1;shake=Math.max(shake,3.5);for(let i=0;i<5;i++)parts.push({x:b.x,y:b.y-10,vx:pl.vx*.7+Math.random()*2,vy:-1-Math.random()*3,l:34,g:.17,im:1});tone('square',150+Math.random()*60,60,.09,.03);if(Math.random()<.6)take({x:b.x,y:b.y-12})}
 for(const o of C.hits)if(!o.hit&&!pl.inv&&!pl.dash&&bump(o)){o.hit=1;if(pl.bike){o.fly=1;shake=5;for(let i=0;i<9;i++)parts.push({x:o.x+o.w/2,y:o.y-12,vx:2+Math.random()*4,vy:-1-Math.random()*4,l:34,g:.17,im:1});tone('square',140,50,.12,.05)}else hurt(o)}}
function follow(){lt.push([pl.x,pl.y]);if(lt.length>90)lt.shift();const tr=pl.tr;tr.push([pl.x,pl.y]);if(tr.length>9)tr.shift();const sp=pl.vx+(pl.ride&&pl.ride.vx||0);vv+=(sp-vv)*.08;const T=VH>VW?VH*.3:46,want=pl.x-VW*(.34-Math.min(.12,Math.abs(vv)*.03))+(pl.f<0?-VW*.1:0);cam+=vv+(want-cam-vv)*.14;if(cam<C.land[0][0])cam=C.land[0][0];/* 高く飛んでも、上の字に重ならない */cy+=(Math.max(0,-pl.y+T+18-(G0-20))-cy)*.16;cy=Math.max(cy,T-G0-pl.y)}
/* ---------- 描く ---------- */
let ue=6,VW=170,VH=296,G0=230,G=230,dot=2,M,m,B,b,L,l,Q,q,Z,z;
const cv=$('#cv'),out=cv.getContext('2d');
function fit(){const s=$('#stage'),w=s.clientWidth,h=s.clientHeight,d=window.devicePixelRatio||1,p=$('.pad'),ph=p.offsetHeight,sb=parseFloat(getComputedStyle(p).paddingBottom)-18||0,tate=h>w,k=Math.max(1,Math.round(Math.min(w/178,(h-ph*.6)/250)*d));dot=k/d;ue=Math.round(parseFloat(getComputedStyle($('#hud')).top)/dot)||6;VW=Math.min(900,Math.ceil(w/dot));VH=Math.ceil(h/dot);G0=G=VH-(document.body.classList.contains('owari')&&h>w?/* 書く所にかくれない高さまで、道を上げる */Math.round(((h<620?238:268)+sb)/dot):Math.max(Math.min(70,Math.round(VH*.25)),ph&&Math.round((ph+10)/dot),tate&&ph?Math.round(VH*.27):0));
 cv.width=VW;cv.height=VH;cv.style.width=VW*dot+'px';cv.style.height=VH*dot+'px';[M,B,L,Q,Z]=[0,0,0,0,0].map(()=>mk(VW,VH));[m,b,l,q,z]=[M,B,L,Q,Z].map(c=>{const x=c.getContext('2d');x.imageSmoothingEnabled=false;return x})}
const col=a=>`rgb(${a.map(Math.round).join()})`;
const STAR=[...Array(26)].map((_,i)=>[(i*.6180339+.07)%1,(i*61.7+i*i*3.1)%170,i%5]);
const kit={I,get b(){return b},get m(){return m},get t(){return t},get VW(){return VW},get VH(){return VH},get G(){return G},get fw(){return fw},get c(){return Math.round(cam)},
 X:x=>Math.round(x-Math.round(cam)),put(n,x,y){const X=kit.X(x),i=J(n);if(X<VW&&X+i.width>0)b.drawImage(i,X,Math.round(G+y))},
 tile(x,img,off,y,w=img.width){for(let i=-((off%w)+w)%w;i<VW;i+=w)x.drawImage(img,Math.round(i),y)},
 clip(x,a,e,f){const p=Math.max(0,kit.X(a)),r=Math.min(VW,kit.X(e));if(r<=p)return;x.save();x.beginPath();x.rect(p,0,r-p,VH);x.clip();f();x.restore()},
 sky(n,al){for(let x=0;x<VW;x+=8)m.drawImage(J(n),0,0,8,320,x,0,8,G+20)},
 stars(){for(const[a,y,k]of STAR){if((t+k*40)%260<14)continue;m.fillStyle=k?'#9fb3e6':'#fff6df';m.globalAlpha=k?.55:.95;m.fillRect(Math.round(a*VW),y,1,1)}m.globalAlpha=1},
 city(s){kit.tile(m,J('far_'+s),cam*.15,G-128);kit.tile(m,J('mid_'+s),cam*.36+90,G-92)},
 sora(){sky2();m.drawImage(SC,0,Math.round((G-G0)*.4));m.globalAlpha=1},night(){const o=['#2a3050','#1d2240'];m.fillStyle=o[0];m.fillRect(0,G-78,VW,6);m.fillStyle=o[1];m.fillRect(0,G-72,VW,2);kit.tile(m,PIL(o),kit.c*.6,G-70);const x=((40-kit.c*.6+t*1.7+500)%1700+1700)%1700-500;for(let i=0;i<4;i++)m.drawImage(i===3?NC.f:NC.c,Math.round(x+i*118),G-128)},
 wire(n){kit.tile(m,n?WN:I.wire,cam*.7,G-(VH<260?116:150))}};
/* 走った日の数だけ咲く花の場所：箱の両がわから、道にそってふえる */
const hx=i=>i<16?i%2?180+(i>>1)*8:90-(i>>1)*8:244+(i-16)*8;
const vis=(x,w=60)=>x>cam-w&&x<cam+VW+w;
const koma=()=>{const F=A.f;return held||pl.gr?F.down[0]:!pl.on?(pl.vy<.4&&!pl.kasa?F.up[0]:F.down[0]):pl.land?F.land[0]:Math.abs(pl.vx)>.15?F.run[0]+Math.floor(pl.run)%6:t%170<7?F.blink[0]:F.idle[0]+(Math.floor(t/26)%2)};
/* 前の自分：青白い光の姿 */
const HK2={},hikari=w=>HK2[w]||(HK2[w]=(()=>{const i=I['c_'+w],c=mk(i.width,i.height),x=c.getContext('2d');x.drawImage(i,0,0);x.globalCompositeOperation='source-atop';x.globalAlpha=.72;x.fillStyle='#aee4ff';x.fillRect(0,0,c.width,c.height);return c})());
function sprite(x,y,ghost){const F=A.f,k=koma();
 b.save();b.translate(kit.X(x),G+Math.round(y)+2);b.scale(pl.f,1);if(ghost)b.globalAlpha=ghost;if(pl.kasa&&!ghost){b.fillStyle='#3a2a20';b.fillRect(9,-A.h-6,1,28);b.drawImage(I.kasa,-12,-A.h-26)}
 if(pl.swim&&!pl.on){b.translate(0,-18);b.rotate(clamp(.75+pl.vy*.16,.35,1.1));b.translate(0,18)}else if(pl.flip){b.translate(0,-20);b.rotate(Math.floor(pl.flip/22*8)/8*6.283);b.translate(0,20)}if(!ghost&&pl.gr&&pl.gr.co){const w=pl.gr,q=Math.atan2(C.wy(w,pl.x+3)-C.wy(w,pl.x-3),6);b.rotate(clamp(q,-.9,.9));b.drawImage(I.kuruma,-23,-26);b.translate(-2,-9)}if(!ghost&&pl.kar){b.save();b.rotate(clamp(pl.vy*.08,-.5,.5));b.fillStyle='#2a3a6a';b.fillRect(-19,0,38,4);b.fillRect(17,-3,4,4);b.fillStyle='#ff6a5a';b.fillRect(-19,0,38,2);b.restore()}if(!ghost&&pl.iru){b.save();b.rotate(clamp(pl.vy*.11,-.8,.8));b.drawImage(I.iruka,(t>>2&1)*50,0,50,34,-25,-14,50,34);b.restore()}if(pl.bike&&!ghost){b.drawImage(I.chari,(t>>2&1)*44,0,44,28,-22,-29,44,28);b.translate(-3,-13)}b.drawImage(I['c_'+who],(pl.bike&&!ghost?F.idle[0]:k)*A.w,0,A.w,A.h,-20,-A.h,A.w,A.h);b.restore()}
function scene(){const w=W||NIGHT,{X,c}=kit;m.globalAlpha=1;m.globalCompositeOperation='source-over';
 w.back(kit);
 b.globalCompositeOperation='source-over';b.clearRect(0,0,VW,VH);
 for(const[a,e,k]of C.gaps)if(X(e)>0&&X(a)<VW){if(k==='track')kit.clip(b,a,e,()=>{for(let x=Math.floor(cam/190)*190;x<cam+VW+190;x+=190)kit.put('kasen',x,-168);b.fillStyle='#4a4c58';b.fillRect(0,G-154,VW,1);kit.tile(b,I.track,c,G+8);b.fillStyle='#7f7568';b.fillRect(0,G+66,VW,60)});else kit.clip(b,a,e,()=>w.under?w.under(kit):kit.tile(b,J('far_bank'),c,G-10))}
 for(const o of C.deco)if(vis(o.x,330)){const h=DECO[o.n][0];if(o.n==='globe'){b.fillStyle='#8a6a4e';b.fillRect(X(o.x)+11,0,1,Math.max(0,G-176))}kit.put(o.n,o.x,-h);if(o.n==='store'){b.drawImage(J('door'),X(o.x)+88,G-64);b.drawImage(J('door'),X(o.x)+103,G-64)}}
 for(const x of C.poles)if(vis(x))kit.put(wk==='fest'?'hashira':'hashira',x-5,-168);
 const line=(x0,x1,fy,cc)=>{b.fillStyle=cc;for(let x=Math.max(0,X(x0));x<Math.min(VW,X(x1));x++)b.fillRect(x,Math.round(G+fy(x+Math.round(cam))),1,1)};
 for(const[a,e]of C.ropes)line(a,e,x=>-162+12*4*((x-a)/(e-a))*(1-(x-a)/(e-a)),'#3a2a2a');for(const w of C.wires)if(w.sl){for(let x=w.x0+20;x<w.x1;x+=56)if(vis(x)){const y=Math.round(C.wy(w,x));b.fillStyle='#c9c0b0';b.fillRect(X(x),G+y+6,4,20-y);b.fillStyle='#8f8678';b.fillRect(X(x)+3,G+y+6,1,20-y)}if(w.sn){b.fillStyle='#dce8fa';for(let x=Math.max(0,X(w.x0));x<Math.min(VW,X(w.x1));x++){const y=Math.round(C.wy(w,x+Math.round(cam)));b.fillStyle='#b4c8ea';b.fillRect(x,G+y+16,1,6+(x+Math.round(cam))*7%5);b.fillStyle='#ffffff';b.fillRect(x,G+y,1,9);b.fillStyle='#dce8fa';b.fillRect(x,G+y+9,1,7)}}else for(const[o,c]of[[0,'#e4f8ff'],[1,'#e4f8ff'],[2,'#5ab0e0'],[3,'#5ab0e0'],[4,'#5ab0e0'],[5,'#5ab0e0'],[6,'#3a78a8'],[7,'#3a78a8']])line(w.x0,w.x1,x=>C.wy(w,x)+o,c)}else if(w.co){const e=x=>C.wy(w,x);for(let x=Math.ceil(w.x0/26)*26;x<w.x1;x+=26)if(vis(x)){const y=Math.round(e(x));b.fillStyle='#8a6ad0';b.fillRect(X(x),G+y+6,3,40-y);b.fillStyle='#6a4cae';for(let k=0;k<26;k+=2){const q=G+y+14+k;if(q<G+36)b.fillRect(X(x)+k,q,2,2)}b.fillStyle=(x/26+(t>>4))%3<1?'#fff6c0':'#ffb84a';b.fillRect(X(x),G+y+8,3,3)}for(const[o,c]of[[0,'#ffd0ea'],[1,'#ff6fae'],[2,'#ff6fae'],[5,'#c84a90'],[6,'#8a2f6c']])line(w.x0,w.x1,x=>e(x)+o,c)}else{line(w.x0,w.x1,x=>C.wy(w,x),'#ffe2a0');line(w.x0,w.x1,x=>C.wy(w,x)+1,'#8a5a34')}
 for(const a of C.swings)if(vis(a.x,90)){b.fillStyle='#d8a878';for(let k=0;k<SL-14;k++)b.fillRect(X(a.x+Math.sin(a.th)*k),Math.round(G-150+Math.cos(a.th)*k),1,1);b.drawImage(I[a.i%2?'cho_b':'cho_a'],X(a.X)-11,Math.round(G+a.Y)-22+Math.round(a.hit*2))}
 for(const[a,e]of C.land)if(X(e)>-12&&X(a)<VW+12){kit.clip(b,a,e,()=>{b.save();b.beginPath();b.rect(0,G,VW,VH);b.clip();const i=J(w.floor||'ground'),h=i.height;kit.tile(b,i,c,G);for(let y=G+h;y<VH;y+=6)for(let x=-((c%i.width)+i.width)%i.width;x<VW;x+=i.width)b.drawImage(i,0,h-6,i.width,6,x,y,i.width,6);b.restore()});if(X(e)<VW+12)b.drawImage(J(w.bank?'bank_'+w.bank:'bank'),X(e)-10,G);if(X(a)>-12){b.save();b.scale(-1,1);b.drawImage(J(w.bank?'bank_'+w.bank:'bank'),-X(a)-10,G);b.restore()}}
 for(const[a,e]of C.tanks)if(X(e)>0&&X(a)<VW){kit.clip(b,a,e,()=>{b.globalAlpha=.3;b.fillStyle='#38c0e0';b.fillRect(0,G-172,VW,172);b.globalAlpha=1;kit.tile(b,I.sango,c,G-58);kit.tile(b,I.suna,c,G-3)})}
 /* 信号は線路から立つ柱の先（電車の向こう側）。だから上を跳びこえられる */
 for(const o of C.hits)if(o.sig&&vis(o.x)){b.fillStyle='#5d656b';b.fillRect(X(o.x)+7,G+o.y-4,4,14-o.y);b.fillStyle='#8b949c';b.fillRect(X(o.x)+7,G+o.y-4,1,14-o.y)}
 const T=C.train;if(T&&T.x0!==undefined)for(let i=0;i<4;i++)kit.put(i===3?'car_f':'car',T.x0+i*118,-50);
 for(const p of C.plats)if(p.n&&vis(p.x)){let al=1;if(p.lit){const near=p.x-pl.x<130;if(near&&!p.a){p.a=.01;p.b=1;tone('sine',620+p.i*40,700+p.i*40,.1,.025)}if(p.a)p.a=Math.min(1,p.a+.2);al=Math.max(.16,p.a||0)}if(p.nami){/* 波：板の下がいちばん高い */for(let d=-96;d<64;d+=2){const u=d<0?1+d/96:1-d/64,s=u*u*(3-2*u),y=Math.round(6+(p.y+2)*s-6*s),x=X(p.x)+d;b.fillStyle='#2f9fe0';b.fillRect(x,G+y,2,8-y+10);b.fillStyle='#8adcf4';b.fillRect(x,G+y+3,2,2);b.fillStyle='#ffffff';b.fillRect(x,G+y,2,d<0?3:4)}}b.globalAlpha=al;b.drawImage(I[p.n==='tray_a'&&p.i%2?'tray_b':p.n],X(p.x-p.w/2),Math.round(G+p.y-p.b*3));b.globalAlpha=1}
 for(const p of LS){if(p.bk)b.drawImage(I.book,Math.min(4,1+Math.floor((22-p.l)/5))*48,0,48,40,X(p.x)-24,G+Math.round(p.y)-30,48,40);else for(let i=0;i<p.w;i+=15){const k=(95-p.l)*9-i;if(k<0)continue;const x=X(p.x-p.w/2+i);b.globalAlpha=p.l<26&&p.l%6<3?.35:1;b.fillStyle='#fff6d8';b.fillRect(x,G+Math.round(p.y),14,2);b.fillStyle='#ffcf7a';b.fillRect(x+1,G+Math.round(p.y)+2,12,2)}b.globalAlpha=1}
 for(const p of C.pads)if(vis(p.x))b.drawImage(I.pad,(Math.floor(t/(p.f?2:5))%3)*44,0,44,9,X(p.x)-22,G+(p.y||0)-3,44,9);
 for(const s of C.springs)if(vis(s.x)&&s.k){/* イルカ：波間でゆれ、ふまれると大きく跳ぶ */const u=s.f/17,y=s.f?-Math.sin(u*3.1416)*46:Math.sin(t*.06+s.x)*3+3;b.save();b.translate(X(s.x),Math.round(G+y-2));if(s.f)b.rotate(-.7+u*1.5);b.drawImage(I.iruka,(t>>3&1)*50,0,50,34,-25,-18,50,34);b.restore()}else if(vis(s.x)){const k=s.f?(s.f<5?3:-Math.round(4*Math.sin(s.f*.6))):0;if(!s.n&&(w.spr==='book'||s.y))b.drawImage(I.book,(s.f?Math.min(4,1+Math.floor(s.f/4)):0)*48,0,48,40,X(s.x)-24,G+s.y-27,48,40);else{const i=I[s.n||w.spr];b.drawImage(i,X(s.x)-(i.width>>1),G-i.height+Math.max(0,k),i.width,i.height-k)}}
 for(const r of C.rides)if(!r.g&&vis(r.x))r.n==='chari'?b.drawImage(I.chari,0,0,44,28,X(r.x)-22,G-27,44,28):kit.put('kamera',r.x-17,-58);
 for(const f of C.fus)if(!f.g&&vis(f.x))b.drawImage(I.fusen,f.c*24,0,24,40,X(f.x)-12,Math.round(G+f.y-14+Math.sin(t*.05+f.x)*2),24,40);
 for(const o of C.boxes)if(!o.hit&&vis(o.x))kit.put('hako',o.x-11,o.y-20);
 for(const o of C.hits)if(vis(o.x)&&!o.fly){if(o.n==='kurage')b.drawImage(I.kurage,((t+o.x)/22&1)*26,0,26,34,X(o.x),G+o.y-32,26,34);else if(o.ro){b.save();b.translate(X(o.x)+13,Math.round(G+o.y)-13);b.rotate(Math.round(o.ro*4)/4*1.57);b.drawImage(I[o.n],-13,-13);b.restore()}else kit.put(o.n,o.x,o.y-o.h)}
 for(const o of C.orbs)if(!o.g&&vis(o.x))b.drawImage(I.orb,(Math.floor((t+o.x)/9)%2)*9,0,9,9,X(o.x)-4,Math.round(G+o.y-4+Math.sin((t+o.x)*.09)*1.5),9,9);
 if(wk==='town')for(let i=0;i<Math.min(200,KY.n);i++){const x=hx(i);if(!vis(x))continue;const y=G-6-i*7%4,c=['#ff8fa8','#ffd45c','#ffffff','#b79bf0','#ff9a5c'][i*3%5];b.fillStyle='#5f9a55';b.fillRect(X(x)+1,y+3,1,G-y-3);b.fillRect(X(x)+(i%2?2:0),G-3,1,1);b.fillStyle=c;b.fillRect(X(x),y,3,3);b.fillRect(X(x)-1,y+1,5,1);b.fillRect(X(x)+1,y-1,1,5);b.fillStyle='#e09a2e';b.fillRect(X(x)+1,y+1,1,1)}
 /* 箱の前で、住人と村長が出むかえる */
 if(wk==='asa'){const e=st!=='play',f=(x,i)=>-Math.abs(Math.sin(t*(e?.2:.13)+i*1.3))*(e?13:Math.abs(pl.x-x)<260?7:0);for(let i=0;i<Math.min(16,MACHI.jin);i++){const x=C.goal+(i%2?74+(i>>1)*15:-62-(i>>1)*15);if(vis(x)){b.save();b.translate(X(x),Math.round(G+f(x,i)));b.scale(i%2?-1:1,1);b.drawImage(I.hito,14,i%10*21,14,21,-7,-20,14,21);b.restore()}}/* 手前の道ぞいにも並んで、来た所からとびはねる */for(let i=0;i<14;i++){const x=C.goal-190-i*44,d=pl.x-x;if(!vis(x))continue;const y=!e&&Math.abs(d)<120?-Math.abs(Math.sin(t*.2+i))*11:0;b.save();b.translate(X(x),Math.round(G+y));b.scale(d<0?-1:1,1);b.drawImage(I.hito,14,(i*7+3)%10*21,14,21,-7,-20,14,21);b.restore()}const x=C.goal+52;if(vis(x))b.drawImage(I.sonchou,(e?2:1)*34,0,34,40,X(x)-17,Math.round(G-39+f(x,9)),34,40)}
 for(const[i,d]of dogs.entries())if(vis(d.x)){b.save();b.translate(X(d.x),Math.round(G+d.y));b.scale(d.f,1);b.drawImage(I.inu,(d.mv?(t+i*3>>2)%4:0)*28,i*20,28,20,-14,-18,28,20);b.restore()}
 if(!pl.gone&&!(pl.inv&&t%6<3)){if(Math.abs(vv)>3.3||pl.dash)pl.tr.forEach(([x,y],i)=>i%3===0&&i<8&&sprite(x,y,.13+i*.035));if(pl.bun&&(pl.bun>40||t%6<3))hito().slice(1).forEach(([x,y])=>sprite(x,y,.6));sprite(pl.x,pl.y)}
 if(st==='play'||st==='goal')for(const[x,y]of tailPos())b.drawImage(I.orb,(Math.floor((t+x)/9)%2)*9,0,9,9,X(x)-4,Math.round(G+y)-4,9,9);
 for(const p of parts){if(p.im)b.drawImage(I.kakera,X(p.x)-4,G+Math.round(p.y)-4);else{b.fillStyle=p.c;const s=p.l>14?p.s||2:1;b.fillRect(X(p.x),G+Math.round(p.y),s,s)}}
 if(W){const Li=(cc,s)=>(im,x,y,a=1)=>{x=X(x);if(x>VW||x+im.width<0||a<=0)return;cc.globalAlpha=Math.min(1,a*s);cc.drawImage(im,x,Math.round(G+y));cc.globalAlpha=1};
  const all=f=>{for(const o of C.deco){const d=DECO[o.n];if(d[1]&&vis(o.x,330))d[1](LT,o.x,f)}for(const a of C.swings)if(a.X)f(LT.globe,a.X-70,a.Y-84,.8+a.hit*.4);for(const p of C.plats)if(p.lit&&p.a&&vis(p.x))f(LT.glow,p.x-75,p.y-50,p.a*.9);for(const p of LS)f(LT.stall,p.x-130,p.y-110,.9);for(const p of C.pads)if(vis(p.x))f(LT.glow,p.x-75,(p.y||0)-60,.8);for(const s of C.springs)if(vis(s.x))f(LT.glow,s.x-75,s.y-58,.6);for(const o of C.hits)if(o.sig)f(LT.red,o.x-26,o.y-50,1);if(T){f(LT.head,T.x0+470,-70,.8);for(let i=0;i<4;i++)f(LT.glow,T.x0+i*118-16,-72,.6)}for(const[a,e]of C.tanks)for(let x=a;x<e;x+=130)f(LT.aqua,x-65,-170,.8);if(W.mt&&W.mt.yoru){const bx=wk==='town'?136:C.goal,on=st==='goal'&&endT>40;f(LT.stall,bx-130,-150,on?1:.4)}if(fl>.05&&fw.bx!==undefined)f(LT.sky,cam+fw.bx-160,-330,fl*.8)};
  l.globalCompositeOperation='source-over';l.fillStyle=col(W.amb);l.fillRect(0,0,VW,VH);l.globalCompositeOperation='lighter';all(Li(l,1));Li(l,1)(LT.stall,pl.x-130,pl.y-130,.7);
  l.fillStyle='rgb(224,214,190)';const R=(x,y,w,h)=>l.fillRect(X(x),G+y,w,h);for(const o of C.deco)if(vis(o.x,330))for(const[x,y,w,h]of DECO[o.n][2]||[])R(o.x+x,y,w,h);for(const o of C.orbs)if(!o.g&&vis(o.x))R(o.x-5,o.y-6,11,12);for(const p of C.plats)if(p.lit&&p.a&&vis(p.x))R(p.x-19,p.y-1,38,10);for(const[x,y]of tailPos())R(x-5,y-5,10,10);for(const p of C.pads)if(vis(p.x))R(p.x-22,(p.y||0)-1,44,4);for(const f of C.fus)if(!f.g&&vis(f.x))R(f.x-11,f.y-12,23,24);for(const r of C.rides)if(!r.g&&vis(r.x))R(r.x-20,-30,40,30);for(const w of C.wires)if(w.sl)for(let x=Math.max(w.x0,cam);x<Math.min(w.x1,cam+VW);x+=2)R(x,Math.round(C.wy(w,x)),2,4);if(T)for(let i=0;i<4;i++)for(const x of[22,40,74,90])R(T.x0+i*118+x,-35,11,11);
  q.globalCompositeOperation='copy';q.drawImage(B,0,0);b.globalCompositeOperation='multiply';b.drawImage(L,0,0);b.globalCompositeOperation='destination-in';b.drawImage(Q,0,0);b.globalCompositeOperation='source-over';m.drawImage(B,0,0);m.globalCompositeOperation='lighter';all(Li(m,.15));m.globalAlpha=1;m.globalCompositeOperation='source-over'}
 /* 前の自分：暗い所でも光って見える。重なったときは、自分が見えるようにうすくする */
 const mg=mae();if(mg&&vis(mg[0])){const i=hikari(KY.w),y=Math.round(G+mg[1])+2-A.h,al=.3+.5*clamp((Math.hypot(mg[0]-pl.x,mg[1]-pl.y)-12)/40,0,1);m.globalCompositeOperation='lighter';m.globalAlpha=.5*al;m.drawImage(LT.glow,X(mg[0])-75,Math.round(G+mg[1])-90);m.globalCompositeOperation='source-over';for(const[d,k]of[[14,.25],[7,.45],[0,1]]){m.globalAlpha=al*k;m.drawImage(i,mg[2]*A.w,0,A.w,A.h,X(mg[0])-20-d,y,A.w,A.h)}m.globalAlpha=1}
 /* 映りこみ */
 const rf=(x0,x1,y0,y1,base,sc,al,am)=>{x0=Math.max(0,x0);x1=Math.min(VW,x1);if(x1<=x0)return;for(let y=y0;y<y1&&y<VH;y++){const s=Math.round(base-(y-y0)*sc)-1;if(s<0)break;const o=Math.round(Math.sin(y*.9+t*.045)*am*Math.min(1.6,.4+(y-y0)/40));m.globalAlpha=al*(1-(y-y0)/(y1-y0)*.55);/* はしにすき間ができないよう、写す側をずらして幅いっぱいにのばす */const p=Math.max(0,x0-o),r=Math.min(VW,x1-o);m.drawImage(M,p,s,r-p,1,x0,y,x1-x0,1)}m.globalAlpha=1};
 for(const[a,e,k]of C.gaps)if(k!=='track')kit.clip(m,a,e,()=>{const x0=Math.max(0,X(a)),x1=Math.min(VW,X(e)),wy=G+15;m.fillStyle=w.paper?'#b9926a':col(w.amb.map(v=>v*(w.day?.62:.24)));m.fillRect(x0,wy,x1-x0,VH-wy);if(!w.paper)rf(x0,x1,wy,VH,G+14,1.5,.62,2.2);m.fillStyle=w.paper?'#fff0d0':'#dfe9ff';for(let i=0;i<(w.paper?26:9);i++){const y=wy+3+(i*5)%Math.max(20,VH-wy-4),x=((i*53+Math.floor(t/7)*(i%2?1:-1)-c)%230+230)%230;m.globalAlpha=w.paper?.55:.22;m.fillRect(Math.round(x),y,w.paper?9+i%3*4:5+i%4*2,w.paper?2:1)}m.globalAlpha=1});
 if(W)for(const[a,e]of C.land){rf(X(a),X(e)-1,G+3,G+14,G-1,2.6,.26*w.wet,.6);rf(X(a),X(e)-1,G+22,VH,G-4,2.1,.3*w.wet,1.6)}
 /* 大水そうの水：前からも青をかける。水面とあわ */
 for(const[a,e]of C.tanks)if(X(e)>0&&X(a)<VW)kit.clip(m,a,e,()=>{const x0=Math.max(0,X(a)),x1=Math.min(VW,X(e)),y=G-172;m.globalAlpha=.09;m.fillStyle='#38c0e0';m.fillRect(x0,y,x1-x0,VH);m.globalAlpha=.9;m.fillStyle='#dffaff';for(let x=x0;x<x1;x+=2)m.fillRect(x,y+Math.round(Math.sin((x+c)*.07+t*.06)*2),2,2);m.globalAlpha=.4;for(let i=0;i<16;i++){const q=G-((t*(.5+i%4*.2)+i*41)%170);m.fillRect(Math.round(((i*47-c)%260+260)%260+Math.sin(t*.05+i)*3),Math.round(q),i%3?2:3,i%3?2:3)}m.globalAlpha=.55;for(const x of[X(a),X(e)-4]){m.fillStyle='#e9fdff';m.fillRect(x,y-14,3,G-y+14);m.fillStyle='#4e90b0';m.fillRect(x+3,y-14,1,G-y+14)}m.globalAlpha=1});
 /* 風・雨・速さの線 */
 m.fillStyle='#f4fbff';for(const o of C.winds)if(vis(o.x))for(let i=0;i<9;i++){const h=26+i%3*14,y=G+10-((t*(3.4+i%3*.7)+i*37)%230);m.globalAlpha=.42;for(let j=0;j<h;j+=2)m.fillRect(Math.round(X(o.x)-23+i*5+Math.sin((y+j)*.07+i)*3),Math.round(y+j),1,2);if(i<4){m.globalAlpha=.9;m.drawImage(I.leaf,X(o.x)-20+i*11+Math.round(Math.sin(y*.05+i)*5),Math.round(y))}}
 if(wk==='rain')for(let i=0;i<54;i++){const s=i%3,y=(((i*.618)%1+t*.022*(.8+s*.25))%1)*(G+50)-20,x=(((i*.377)%1*1.3-y*.0016-cam*.005*(1+s))%1+1)%1*(VW+20)-10;m.fillStyle='#e6f0fb';m.globalAlpha=.2+s*.1;for(let j=0;j<4+s*2;j+=2)m.fillRect(Math.round(x-j*.4),Math.round(y+j),1,2)}
 const sp=Math.abs(vv);if(sp>2.9){m.fillStyle='#fff';for(let i=0;i<11;i++){const x=((i*97-t*(9+i%3*3))%(VW+80)+VW+80)%(VW+80)-60,y=14+(i*53)%Math.max(60,G-40);m.globalAlpha=Math.min(.34,(sp-2.9)*.22);m.fillRect(Math.round(x),y,24+i%3*14,1)}}m.globalAlpha=1;
}
/* 集めた光は、数だけでなく後ろについてくる */
const tailPos=()=>{const o=[],n=lt.length;for(let i=0;i<tail()&&n>7+i*5;i++){if(st==='goal'&&pl.gone&&endT>30+i*5)continue;const[x,y]=lt[n-8-i*5];o.push([x-6-Math.abs(vv<1?i*3:0),y-18+Math.sin(t*.12+i*.9)*4])}return o};
const PC={},PIL=o=>PC[o]||(PC[o]=(()=>{const c=mk(84,80),x=c.getContext('2d');x.fillStyle=o[0];x.fillRect(20,0,9,80);x.fillStyle=o[1];x.fillRect(27,0,3,80);return c})());
function render(){if(st==='menu'){HM.draw();return}G=G0+Math.round(cy);scene();
 if(ring>=0){const[cx,y0]=rc;z.globalCompositeOperation='destination-out';z.beginPath();for(let y=-Math.ceil(ring);y<=ring;y+=2){const w=Math.sqrt(Math.max(0,ring*ring-y*y))+Math.sin(y*.13+ring*.05)*5;if(w>0)z.rect(Math.round(cx-w),Math.round(y0+y),Math.round(w*2),2)}z.fill()}
 out.imageSmoothingEnabled=false;out.drawImage(M,shake?Math.round((Math.random()-.5)*shake):0,shake?Math.round((Math.random()-.5)*shake):0);
 if(ring>=0){out.drawImage(Z,0,0);out.fillStyle='#fff0c0';for(let i=0;i<140;i++){const a=i/140*6.283,r=ring+Math.sin(i*7.7)*4;out.globalAlpha=.75;out.fillRect(Math.round(rc[0]+Math.cos(a)*r),Math.round(rc[1]+Math.sin(a)*r),i%3?1:2,i%3?1:2)}out.globalAlpha=1}
 if(flash){out.globalAlpha=flash/9;out.fillStyle='#fff6df';out.fillRect(0,0,VW,VH);out.globalAlpha=1}
 if(st==='play'){/* 箱までの道のり：世界5つぶんの点と、いまいる所 */const n=wk==='asa'?6:stage,u=clamp((n+clamp((pl.x-wx[seg])/Math.max(1,C.end-wx[seg]),0,1))/7,0,1),w=70,x=VW-w-22,y=ue+7,R=(a,b,c,d,e)=>{out.fillStyle=e;out.fillRect(Math.round(a),Math.round(b),c,d)};R(x-2,y-2,w+4,6,'#131a3e');R(x,y,w,2,'#6d75a8');R(x,y,Math.round(w*u),2,'#ffd45c');for(let i=1;i<7;i++){const a=x+w*i/7,g=u*7>=i;R(a-2,y-2,5,6,'#131a3e');R(a-1,y-1,3,4,g?'#ffd45c':'#9aa2cc')}const a=x+w+2;R(a-1,y-7,16,15,'#131a3e');R(a,y-4,14,11,'#e0a050');R(a+1,y-6,12,2,'#f2c078');R(a+4,y-5,6,1,'#3a2418');R(a+2,y-1,10,6,'#fff6e4');R(a+6,y,2,3,'#f0a020');const m=x+w*u,h=Math.abs(Math.sin(t*.16))*(Math.abs(pl.vx)>.4?2:0);R(m-4,y-6-h,9,9,'#131a3e');R(m-3,y-5-h,7,7,{gear:'#d9a441',memo:'#f08aa0',radio:'#5aa0e0'}[who]||'#fff6e4');R(m-1,y-3-h,1,2,'#131a3e');R(m+2,y-3-h,1,2,'#131a3e')}
 /* 次のことばの紙：近づくと画面の右はしに先に見える */
 const ox=($('#stage').clientWidth-VW*dot)/2,gx=C.end;[0,1].forEach(i=>{const s=$('#s'+i);if(s.hidden)return;const d=gx-pl.x,sh=stage<5&&d<430&&d>-20&&st==='play'&&ring<0&&!(wk==='town'&&wordT);s.style.opacity=sh?1:0;if(!sh)return;if(d<(wk==='town'?200:440)&&wordT>1)wordT=1;const w=s.offsetWidth,h=s.offsetHeight,x=Math.min((gx-Math.round(cam))*dot+ox-w/2,$('#stage').clientWidth-w-10);s.style.transform=`translate(${x}px,${Math.max(8,(G-(i?6:52))*dot-h-(i?0:Math.max(0,$('#s1').hidden?0:$('#s1').offsetHeight-46*dot+8)))}px) rotate(${Math.sin(t*.05+i)*1.6}deg)`})}
/* 夜空の星：光1つで星1つ。場所と明るさは番号で決まるので、次に見ても同じ空。帯のように集まる所を作る */
let SC=null,sn=0;const rn=i=>{let x=Math.imul(i^0x9e3779b9,0x85ebca6b);x^=x>>>13;x=Math.imul(x,0xc2b2ae35);return((x^x>>>16)>>>0)/4294967296};
function sky2(){const n=Math.min(3000,hn);if(!SC||SC.width!==VW||sn>n){SC=mk(VW,Math.max(120,G0-40));sn=0}const x=SC.getContext('2d'),H=SC.height;for(;sn<n;sn++){const i=sn*5,a=rn(i),q=rn(i+1),v=rn(i+2),k=rn(i+3);let y=q*H;const X=a*VW;if(k<.5)y=H*(.62-.5*a)+(q+rn(i+4)-1)*H*.2;if(y<0)continue;const br=.16+.84*Math.pow(v,5),hd=1-Math.max(0,y/H-.55)*1.6;x.globalAlpha=Math.max(.08,br*hd);x.fillStyle=k*7%1<.18?'#ffe2bd':k*7%1<.5?'#cfdcff':'#ffffff';x.fillRect(X|0,y|0,1,1);if(v>.985){x.globalAlpha*=.4;x.fillRect((X|0)-1,y|0,3,1);x.fillRect(X|0,(y|0)-1,1,3)}}x.globalAlpha=1}
const NC=(()=>{const f=n=>{const i=I[n],c=mk(i.width,i.height),x=c.getContext('2d');x.drawImage(i,0,0);x.globalCompositeOperation='multiply';x.fillStyle='#4c5488';x.fillRect(0,0,c.width,c.height);x.globalCompositeOperation='destination-in';x.drawImage(i,0,0);x.globalCompositeOperation='source-over';for(const p of[22,40,74,90])x.drawImage(i,p,15,11,11,p,15,11,11);return c};return{c:f('car'),f:f('car_f')}})();
/* ---------- くり返し（見えないときは止める） ---------- */
let raf=0,last=0,ac=0;
function loop(ts){raf=requestAnimationFrame(loop);if(!last)last=ts;ac+=Math.min(80,ts-last);last=ts;let n=0;while(ac>=16.6){step();ac-=16.6;n++}if(n)render()}
const run=()=>{if(!raf){last=0;raf=requestAnimationFrame(loop)}};
document.addEventListener('visibilitychange',()=>{if(document.hidden){cancelAnimationFrame(raf);raf=0;K.l=K.r=K.j=0}else{if(st==='menu')HM.bar();run()}});
addEventListener('resize',()=>{if(st==='menu'){HM.fit();fit();return}if(st==='card')return;fit();ring=-1;render()});
/* ---------- はじめ・おわり ---------- */
const show=id=>{document.querySelectorAll('.ov').forEach(o=>o.classList.toggle('on',o.id===id));document.body.classList.toggle('menu',!!id);{/* おわりの画面は、下のボタンの場所まで景色を広げる */const o=id==='o1'||id==='o2',c=document.body.classList;if(c.contains('owari')!==o){c.toggle('owari',o);fit()}}$('#o0').classList.remove('usui');if(id==='o0')hiLabel()};
const hiLabel=()=>{const d=kyou();$('#kyou').hidden=done===null;$('#kyou small').textContent=KY.d===d&&KY.t?(KY.n%KIN_HI?`金まで あと${KIN_HI-KY.n%KIN_HI}日`:'また明日'):HI[michi(d).k]+'の日';};
const hajime=()=>{hana1=0;const h=st==='menu';if(day)day=michi(kyou());reset();cam=Math.min(0,Math.round(60-VW*.36));st='play';if(h){const o=$('#o0');o.classList.add('iku');setTimeout(()=>o.classList.remove('iku'),420)}else open(VW>>1,G-40);show('');tone('triangle',523,1047,.2,.05);MU.play('town');MU.prep([...opts.map(k=>'bed:'+k)]);if(day)say('今日の道',HI[day.k]+'の日',60);else if(!TT.t[0].i.length)say('お金を集めて<br>箱へ走れ','',60)};
const begin=()=>{MU.boot();if(st==='menu'&&HM.st().tn)return;if(done===null){done=1;save()}hajime()};
$('#start').onclick=()=>{day=null;begin()};$('#kyou').onclick=()=>{day={};begin()};$('#again').onclick=begin;$('#again2').onclick=begin;
/* 町へもどる */
const machiHe=()=>{const n=st==='card'?lights+HOBI+(hana1?60:0)+tasu:0;lights=0;day=null;reset();st='menu';t=0;MU.play('town');show('o0');HM.open(n);tone('triangle',784,523,.2,.05)};$('#home').onclick=$('#home2').onclick=machiHe;
/* 今日の道を走り終えた：いちばん速ければ残す。その日の1回目は、60万円と町の花1つ */
function owari(){kaku();const nw=KY.d!==day.d;day.b=nw?0:KY.t;if(nw){hana1=1;TT.h+=60;KY.n++;kin1=KY.n%KIN_HI?'':morau()}if(nw||!KY.t||runT<KY.t)Object.assign(KY,{d:day.d,t:runT,w:who,g:rec});try{localStorage.setItem(KK,JSON.stringify(KY))}catch(e){}saveT()}
$('#who').innerHTML=[['gear','ギア先輩'],['memo','メモ子'],['radio','ラジオ']].map(([k,n])=>`<button data-k="${k}" aria-label="${n}" aria-pressed="${k===who}"><canvas width="40" height="38"></canvas></button>`).join('');
document.querySelectorAll('#who button').forEach(x=>{const g=x.querySelector('canvas').getContext('2d');g.drawImage(I['c_'+x.dataset.k],0,0,A.w,A.h,0,0,A.w,A.h);x.onclick=()=>{who=x.dataset.k;document.querySelectorAll('#who button').forEach(y=>y.setAttribute('aria-pressed',y===x));tone('triangle',700,700,.06,.05)}});
let two=[];const mix=()=>{const b=two.join();do two=shuf([...pool]).slice(0,2);while(pool.length>2&&two.join()===b);$('#w0').textContent=two[0]||'';$('#w1').textContent=two[1]||''};
const BK='ideabox.bouken',fmt=s=>s<60?`${s.toFixed(1)}秒`:`${Math.floor(s/60)}分${(s%60).toFixed(1)}秒`;
/* お金を、チャリンと数えあげる */
function kazoe(e,n){const f=v=>e.textContent=`＋${v}万円`;f(n);if(raf===1)return;const t0=performance.now();let b=-1;const go=()=>{const u=Math.min(1,(performance.now()-t0)/900),v=Math.round(n*(1-(1-u)**3));f(v);if((u*12|0)!==b){b=u*12|0;tone('triangle',900+b*50,900+b*50,.05,.025)}if(u<1)requestAnimationFrame(go);else e.animate([{transform:'scale(1.22)'},{transform:'none'}],{duration:260,easing:'cubic-bezier(.2,1.6,.4,1)'})};go()}
/* 書いた紙が、箱の口へ飛んで入る */
function ireru(s,fin){const r=$('#ta').getBoundingClientRect(),z=$('#stage').getBoundingClientRect(),d=document.createElement('div'),x=z.left+(C.goal-cam)*dot,y=z.top+(G-54)*dot,a=r.left+r.width/2,b=r.top+r.height/2;d.className='kami';d.textContent=s;document.body.append(d);$('#ta').blur();$('#o1').classList.add('tobu');tone('triangle',500,1000,.3,.05);
 d.animate([{transform:`translate(${a}px,${b}px) scale(1)`},{transform:`translate(${(a+x)/2}px,${Math.min(b,y)-120}px) rotate(-14deg) scale(.7)`,offset:.5,easing:'ease-in'},{transform:`translate(${x}px,${y-10}px) rotate(4deg) scale(.24,.2)`,offset:.9},{transform:`translate(${x}px,${y+14}px) scale(.24,.02)`}],{duration:620,easing:'ease-out',fill:'forwards'}).finished.finally(()=>{d.remove();$('#o1').classList.remove('tobu');shake=9;spark(C.goal,-56,40,'#ffd27a',3.4);spark(C.goal,-56,26,'#fff',2);tone('sine',120,50,.3,.1);[659,784,988,1319].forEach((f,i)=>tone('triangle',f,f,.5,.05,i*.07));fin()})}
function card(){$('#word').className='';MU.play('end',been.slice(-2));mix();$('#ta').value='';$('#post').disabled=true;const s=runT/60;if(day){two=day.w.slice();$('#w0').textContent=two[0];$('#w1').textContent=two[1]}$('#mix').hidden=!!day;$('#ta').placeholder=day?'みんな同じ2つ。何ができる？':'この2つで、何ができる？';let best=0;if(!day)try{best=+localStorage.getItem(BK)||0;if(!best||s<best)localStorage.setItem(BK,s.toFixed(1))}catch(e){}$('#res').textContent=fmt(s)+(best&&s<best?'　いちばん速い！':'');kazoe($('#kasegi'),lights+HOBI+(hana1?60:0));if(day){const q=(day.b-runT)/60;$('#res').textContent=hana1?(kin1?`${MONO[kin1].n}を もらった！`:`あと${KIN_HI-KY.n%KIN_HI}日で ${MONO[KIN[TT.k%KIN.length]].n}`):q>0?`${fmt(s)}　今日の自分より ${Math.max(.1,q).toFixed(1)}秒 速い！`:`${fmt(s)}　今日の自分まで あと${Math.max(.1,-q).toFixed(1)}秒`}tasu=0;$('#post small').hidden=!ryou();show('o1');try{P&&P.IB.medal&&P.IB.medal.add(3,'game')}catch(e){}}
$('#mix').onclick=()=>{mix();tone('triangle',659,880,.1,.05);['#w0','#w1'].forEach(q=>$(q).animate([{transform:'translateY(-12px)',opacity:0},{transform:'none',opacity:1}],{duration:220,easing:'ease-out'}))};
/* アイデア料：その日はじめて箱に入れると100万円 */
let tasu=0;const ryou=()=>TT.a===kyou()?0:100;
$('#ta').oninput=()=>{$('#post').disabled=!$('#ta').value.trim()};
$('#post').onclick=()=>{const v=$('#ta').value.trim();if(!v)return;const s=two.length?`${v}\n（${two.join(' × ')}）`:v;let ok=0;try{if(P&&P.IB.addMine){P.IB.addMine(s,'ideal',{from_game:'bouken'});ok=1}}catch(e){}$('#o2 h1').textContent=ok?'箱に入れました':'思いついたこと';$('#o2 small').hidden=!!ok;$('#done').textContent=v;const o=ryou();$('#ryou').hidden=!o;if(o){TT.a=kyou();TT.h+=o;tasu+=o;saveT()}ireru(v,()=>show('o2'))};
const snd=()=>{const b=$('#snd');b.classList.toggle('off',!MU.on);b.setAttribute('aria-label',MU.on?'音楽を消す':'音楽を流す');b.setAttribute('aria-pressed',MU.on)};$('#snd').onclick=()=>{MU.toggle();snd()};snd();
/* ホーム（oka.js） */
const HM=OKA({$,I,LT,orb,mk,TT,MACHI,TATE,A,clamp,tone,saveT,machi,morau,hoshi:()=>hoshi,hana:()=>KY.n,asonda:()=>done!==null,menu:()=>st==='menu'});
fit();reset();hiLabel();HM.open();if(document.fonts)document.fonts.ready.then(()=>st==='menu'&&HM.fit());run();
window.__bk={gate,cam:()=>Math.round(cam),G:()=>G0+Math.round(cy),bump,I,MACHI,michi,kyou,yomu,machi,HM,NIGHT,st:()=>({done,hoshi,hn,tt:TT,day,ky:KY,rec:rec.length,gh:day&&gh?maeno():null,two,bike:pl.bike,bun:pl.bun,night:!!(W&&W.mt&&W.mt.yoru),swim:!!pl.swim,skip,x:pl.x,y:pl.y,vx:pl.vx,vy:pl.vy,on:pl.on,st,w:wk,stage,pw,pu:pl.pu,held:held?held.i:-1,th:held?held.th:0,om:held?held.om:0,gr:!!pl.gr,kasa:pl.kasa,lights,pool,been,runT,VW,VH,G,dot,t,opts}),
 warp(k,x){ring=-1;st='play';stage=Math.max(1,stage);been=been.length?been:[k];course(WORLDS[k]||town(),k||'asa',x||pl.x);Object.assign(pl,{fb:null,x:x||pl.x,y:0,vx:0,vy:0,on:true,gr:null,ride:null,pu:0,kasa:false,inv:0,bst:0,dash:0,flip:0});cam=pl.x-VW*.3},lit:n=>{lights=n;lamp()},town,SIG,pow:k=>{pw=k},stop:()=>{cancelAnimationFrame(raf);raf=1},K,WORLDS,step,render,michiY:()=>G*dot,get C(){return C},get pl(){return pl}};
})();
