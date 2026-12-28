/* アイデア大冒険：音楽を鳴らす。曲は tools/bouken_music.py で作った snd/*.mp3（要るものだけ読む）。
   bed＝その世界の曲。car＝その世界から持っていく楽器。1つ目の世界の楽器が、2つ目の世界の曲に重なる。
   全部の曲が同じ長さ・同じ速さなので、いつも同じ所から重ねて鳴らす。音楽のオン・オフは IDEA BOX の「BGMを消す」と同じ設定 */
window.MU=(()=>{
const LEN=16*4*60/160,PRE=.5,KEY='ideabox.bgm',buf={},use=[];
/* 前後に .5 秒ずつ続きが入っていて、その内側をくり返す（mp3 のつなぎ目の無音をよける） */
function make(id){if(buf[id]){use.splice(use.indexOf(id),1);use.push(id);return buf[id]}use.push(id);while(use.length>8)delete buf[use.shift()];
 return buf[id]=fetch(`snd/${id.replace(':','_')}.mp3`).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).then(a=>new Promise((ok,ng)=>C.decodeAudioData(a,ok,ng))).catch(e=>{delete buf[id];return null})}
/* ---------- 鳴らす ---------- */
let C=null,M=null,t0=0,now={},want=null,on=true;try{on=localStorage.getItem(KEY)!=='off'}catch(e){}
function boot(){if(C){if(C.state!=='running')C.resume();return}try{if(localStorage.getItem('ideabox.playback')&&navigator.audioSession)navigator.audioSession.type='playback'}catch(e){}
 try{C=new(window.AudioContext||window.webkitAudioContext)();M=C.createGain();M.gain.value=.66;M.connect(C.destination);t0=C.currentTime+.05;C.resume()}catch(e){C=null}}
const ramp=(g,v,d)=>{const t=C.currentTime;g.cancelScheduledValues(t);g.setValueAtTime(g.value,t);g.linearRampToValueAtTime(v,t+d)};
function sync(){if(!C)return;const w=on&&!document.hidden&&want?want:[];for(const id in now)if(!w.includes(id)){const o=now[id];delete now[id];ramp(o.g.gain,0,1.4);setTimeout(()=>{try{o.s.stop()}catch(e){}},1600)}
 w.forEach(async id=>{const r=await make(id);if(!r||now[id]||!C||!on||document.hidden||!want||!want.includes(id))return;const s=C.createBufferSource(),g=C.createGain();s.buffer=r;s.loop=true;s.loopStart=PRE;s.loopEnd=PRE+LEN;g.gain.value=0;s.connect(g);g.connect(M);const t=C.currentTime+.02;s.start(t,PRE+(((t-t0)%LEN)+LEN)%LEN);now[id]={s,g};ramp(g.gain,1,id[0]==='c'?2.6:1.2)})}
document.addEventListener('visibilitychange',()=>{if(!C)return;sync();document.hidden?C.suspend():C.resume()});
return{boot,play(b,c=[]){want=['bed:'+b,...c.map(x=>'car:'+x)];sync()},prep(ids){if(on&&C)ids.reduce((p,x)=>p.then(()=>make(x)),Promise.resolve())},get on(){return on},toggle(){on=!on;try{localStorage.setItem(KEY,on?'on':'off')}catch(e){}boot();sync();return on},
 info:()=>({on,want,now:Object.keys(now),state:C&&C.state})}})();
