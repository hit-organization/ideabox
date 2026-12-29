/* 町おこし大冒険：曲と効果音。計算で作った音は「不快」と言われてやめた（2026-12-29）。人が作った曲と、録音された音だけを使う（credits.html）。
   曲は町で1つ、走るときは RUN から1つ。1回走るあいだは同じ曲が続き、次に走ると変わる。音の入り切りは IDEA BOX のスピーカーと同じ設定 */
window.MU=(()=>{
/* 長さ（秒）と調（ラからの半音）。mp3 は前後に .5 秒ずつ続きが入っていて、その内側をくり返す（つなぎ目の無音をよける） */
const SONG={town:[72.8276,-2],celtic:[61.9351,0],paradiso:[61.7144,5],snowy:[61.3333,5],west:[68.5714,-2]},RUN=['celtic','snowy','west','paradiso'],PRE=.5,KEY='ideabox.bgm';
const SE='hop zoom land don gata mizu kasha gita'.split(' '),raw={},buf={},use=[];
const get=f=>raw[f]||(raw[f]=fetch(f).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).catch(()=>{delete raw[f];return null}));
const dec=async f=>{const a=await get(f);return a&&C?new Promise((ok,ng)=>C.decodeAudioData(a.slice(0),ok,ng)).catch(()=>null):null};
/* 曲はほどくと大きいので、2つまで持つ */
function make(id){if(buf[id]){use.splice(use.indexOf(id),1);use.push(id);return buf[id]}use.push(id);while(use.length>2)delete buf[use.shift()];return buf[id]=dec(`snd/${id}.mp3`).then(b=>{if(!b){delete buf[id];use.splice(use.indexOf(id),1)}return b})}
/* ---------- 鳴らす ---------- */
let C=null,M=null,now={},want=null,on=true,n=Math.random()*RUN.length|0,run=RUN[n];try{on=localStorage.getItem(KEY)!=='off'}catch(e){}
function boot(){if(C){if(C.state!=='running'&&!document.hidden)C.resume();return}try{if(localStorage.getItem('ideabox.playback')&&navigator.audioSession)navigator.audioSession.type='playback'}catch(e){}
 try{C=new(window.AudioContext||window.webkitAudioContext)();M=C.createGain();M.gain.value=.9;M.connect(C.destination);C.resume();SE.forEach(async k=>{sb[k]=await dec(`snd/${k}.wav`)});dec('../../snd/coin.wav').then(b=>sb.coin=b);dec('../../snd/press.wav').then(b=>sb.ui=b);sync()}catch(e){C=null}}
const ramp=(g,v,d)=>{const t=C.currentTime;g.cancelScheduledValues(t);g.setValueAtTime(g.value,t);g.linearRampToValueAtTime(v,t+d)};
function sync(){if(!C)return;const id=on&&!document.hidden?want:null;for(const k in now)if(k!==id){const o=now[k];delete now[k];ramp(o.g.gain,0,.7);setTimeout(()=>{try{o.s.stop()}catch(e){}},900)}
 if(id)(async()=>{const r=await make(id);if(!r||now[id]||!C||!on||document.hidden||want!==id)return;const s=C.createBufferSource(),g=C.createGain();s.buffer=r;s.loop=true;s.loopStart=PRE;s.loopEnd=PRE+SONG[id][0];g.gain.value=0;s.connect(g);g.connect(M);s.start(C.currentTime+.02,PRE);now[id]={s,g};ramp(g.gain,1,.25)})()}
document.addEventListener('visibilitychange',()=>{if(!C)return;sync();document.hidden?C.suspend():C.resume()});
['pointerup','click','keydown'].forEach(t=>addEventListener(t,boot,{capture:true,passive:true}));
/* ---------- 効果音 ---------- */
const sb={},at={};
/* 曲より前に出ないように、小さめに。同じ音・ギターは、すぐ続けては鳴らさない */
function se(k,v=.5,w=0,r=1,gap=.06){if(!C||!on||document.hidden||!sb[k]||C.state!=='running')return;const t=C.currentTime+w,l=at[k]??-9;if(t<l+gap&&t>l-1)return;at[k]=t;const s=C.createBufferSource(),g=C.createGain();s.buffer=sb[k];s.playbackRate.value=r;g.gain.value=v*.6;s.connect(g).connect(C.destination);s.start(t)}
/* ギターを1音。高さ（Hz）を、いま流れている曲に合う音（5つの音の長調）へ寄せるので、曲とぶつからない */
function ti(f,v=.3,w=0,gap){const k=SONG[want||'town'][1],m=Math.round(12*Math.log2(f/440)-k),o=Math.floor(m/12),d=m-o*12,p=[0,2,4,7,9,12].reduce((a,b)=>Math.abs(b-d)<Math.abs(a-d)?b:a);se('gita',v,w,Math.pow(2,(o*12+p+k-7)/12),gap)}
return{boot,se,ti,play(b){want=b==='run'?run:b;sync()},
 /* 次に走る曲へ進める（同じ曲は続かない） */
 next(){run=RUN[n=(n+1)%RUN.length];get(`snd/${run}.mp3`);return run},prep(){get(`snd/${run}.mp3`)},
 get on(){return on},toggle(){on=!on;try{localStorage.setItem(KEY,on?'on':'off');localStorage.setItem('ideabox.se',on?'on':'off')}catch(e){}try{parent!==window&&parent.IB&&parent.IB.sndOn&&parent.IB.sndOn(on)}catch(e){}boot();sync();return on},
 info:()=>({on,want,run,now:Object.keys(now),se:Object.keys(sb).filter(k=>sb[k]),state:C&&C.state})}})();
