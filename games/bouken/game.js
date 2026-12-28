/* アイデア大冒険：しくみ（動き・カメラ・光・場面の切りかえ）。世界の中身は worlds.js */
(async()=>{
const P=(()=>{try{return parent!==window&&parent.IB?parent:null}catch(e){return null}})();
const $=s=>document.querySelector(s),clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t;
/* ---------- 音（IDEA BOX の中なら、そちらの音量に従う） ---------- */
let AC=null;
const tone=(t,f0,f1,d,v,w=0)=>{try{if(P&&P.IB.tone){w?setTimeout(()=>P.IB.tone(t,f0,f1,d,v),w*1000):P.IB.tone(t,f0,f1,d,v);return}
 AC=AC||new (window.AudioContext||webkitAudioContext)();if(AC.state==='suspended')AC.resume();const o=AC.createOscillator(),g=AC.createGain(),n=AC.currentTime+w;o.type=t;o.frequency.setValueAtTime(f0,n);o.frequency.exponentialRampToValueAtTime(Math.max(20,f1),n+d);g.gain.setValueAtTime(v,n);g.gain.exponentialRampToValueAtTime(.0001,n+d);o.connect(g).connect(AC.destination);o.start(n);o.stop(n+d)}catch(e){}};
/* ---------- 絵 ---------- */
const I={},A=await (await fetch('img/atlas.json')).json();
await Promise.all('sky_n sky_d sky_r far_n far_d mid_n mid_d wire ground bank far_bank rail store door lamp hang vend tray_a tray_b truck wheel bins bush c_gear c_memo c_radio school pillar gate tree kasa dai tobi leaf lib_wall lib_far lib_floor case_a case_b case_c case_long book ladder step bigbook desk globe sky_f yama cho_a cho_b yatai0 yatai1 yatai2 torii hashira sky_e car car_f track dote home yane shingo kasen'.split(' ').map(n=>new Promise(r=>{const i=new Image();i.onload=i.onerror=r;i.src=`img/${n}.webp`;I[n]=i})));
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const WN=mk(256,170);{const x=WN.getContext('2d');x.drawImage(I.wire,0,0);x.globalCompositeOperation='source-in';x.fillStyle='#0b1028';x.fillRect(0,0,256,170)}
const BAY=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5].map(v=>v/16);
/* 光の形。明るさを数段に分け、段のさかいを市松のあみでつなぐ（ドット絵の光） */
function light(w,h,rgb,f,n=5){const c=mk(w,h),x=c.getContext('2d'),d=x.createImageData(w,h);for(let y=0;y<h;y++)for(let i=0;i<w;i++){const v=clamp(f(i+.5,y+.5),0,1)*n,q=Math.min(n,Math.floor(v)+(v%1>BAY[(y%4)*4+i%4]?1:0))/n,k=(y*w+i)*4;d.data[k]=rgb[0]*q;d.data[k+1]=rgb[1]*q;d.data[k+2]=rgb[2]*q;d.data[k+3]=255}x.putImageData(d,0,0);return c}
const cone=(w,h,top,rgb)=>light(w,h,rgb,(x,y)=>{const t=y/h,hw=lerp(top,w/2-3,t),e=Math.abs(x-w/2)/hw;return e>1?0:(1-e*e*.75)*(1-.28*t)});
const orb=(w,h,rgb,p=1)=>light(w,h,rgb,(x,y)=>{const a=(x-w/2)/(w/2),b=(y-h/2)/(h/2),r=Math.sqrt(a*a+b*b);return r>1?0:Math.pow(1-r,p)});
const LT={lamp:cone(112,112,7,[255,206,128]),hang:cone(116,122,8,[255,222,150]),glow:orb(150,100,[190,130,70],.9),globe:orb(140,150,[150,112,72],.9),
 store:light(300,120,[176,150,104],(x,y)=>{const e=Math.max(0,Math.abs(x-150)-96)/54,t=y/120;return e>1?0:(1-e)*(1-e)*(.55+.45*t)}),
 vend:orb(90,84,[130,144,170],.9),head:light(150,120,[255,236,184],(x,y)=>{const t=x/150,hw=6+52*Math.min(1,t*1.5),e=Math.abs(y-60)/hw;return e>1?0:(1-e*e*.7)*(1-Math.pow(t,3))}),
 body:orb(170,130,[176,140,92],.7),you:orb(76,76,[96,92,110],.8),
 stall:orb(260,220,[255,190,110],1),red:orb(70,70,[255,80,50],.9),sky:orb(320,300,[200,140,120],.8),
 shaft:light(130,190,[150,96,48],(x,y)=>{const u=x-26-y*.34,e=Math.abs(u-14)/22;return e>1?0:(1-e*e)*(.9-.35*y/190)})};
/* ---------- 状態 ---------- */
let cv0=0,pl,cam=0,cy=0,st='menu',t=0,W=null,ring=-1,rv=1,rc=[0,0],dawn=0,parts=[],fade=0,cp=[60,0],stage=0,opts=[],been=[],who='gear',endT=0,wordT=0;
/* 1つ目の世界から持ってくる力。2つ目の世界（と、その手前の町）で使える */
const POW={conv:['光の足場','空中で、もう一度押す'],rain:['傘','跳んだまま、押しつづける'],lib:['跳ねる本','空中で、もう一度押す'],fest:['打ち上げ花火','空中で、もう一度押す'],eki:['始発の速さ','同じ向きに、走りつづける']};
/* 3つ目のことば。2つ目の世界に1枚だけあり、持ってきた力で取れる（取らなくてもよい） */
const EXW='忘れ物 はじめての人 おばあちゃん 片手だけ 百人 五分だけ 音だけ 一人きり 雨やどり 交換 内緒 十年後 逆さま となりの席 予約制 無人 半分こ 朝まで 犬も一緒 声を出さずに 一日だけ 使いかけ 知らない人 押すと光る 持ち運べる 早い者勝ち ありがとう 練習中 二人一組 地図'.split(' ');
let pw='',LS=[],bk=null,ex=null,exw='';
let FX=[215,290];const TOWN={word:'',land:[[-900,9e3]],water:[],cps:[],amb:[255,255,255]};
const cur=()=>W||TOWN,solids=()=>W&&W.solids?W.solids():[],plats=()=>[...(W?W.plats():[]),...LS];
const dust=(x,y,n,c='#cbbfa8')=>{for(let i=0;i<n;i++)parts.push({x:x+(Math.random()-.5)*8,y,vx:(Math.random()-.5)*1.3,vy:-Math.random()*.8,l:14+Math.random()*10,c,g:.03})};
function pickOpts(){const r=Object.keys(WORLDS).filter(k=>!been.includes(k));for(let i=r.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[r[i],r[j]]=[r[j],r[i]]}opts=r.slice(0,2);opts.forEach((k,i)=>{const s=$('#s'+i);s.textContent=WORLDS[k].word;s.hidden=false})}
const stand=(x,y=0)=>{Object.assign(pl,{x,y,vx:0,vy:0,bx:0,on:true,coy:0,buf:0,land:0,dead:0,kasa:false,ride:null,leap:0})};
const clearP=()=>{LS=[];bk=null;ex=null;$('#s2').hidden=true};
/* 3つ目のことばの置き方は、力ごとに変える（足場・本・花火＝高い所／傘＝上がる風／速さ＝逃げる紙） */
function putEx(){if(!pw||!W.ex)return;ex={x:W.ex,x0:W.ex,y:pw==='rain'?-112:pw==='eki'?-14:-100,go:0,a:0};const s=$('#s2');exw='';s.textContent=EXW[Math.floor(Math.random()*EXW.length)];s.hidden=false}
function takeEx(){exw=$('#s2').textContent;$('#s2').hidden=true;for(let j=0;j<24;j++)parts.push({x:ex.x+(Math.random()-.5)*10,y:ex.y-Math.random()*50,vx:(Math.random()-.5)*2.4,vy:-Math.random()*1.8,l:36+Math.random()*24,c:'#fff3d0',g:.02});ex=null;tone('triangle',659,659,.3,.05);tone('triangle',880,880,.3,.05,.1);tone('triangle',1175,1175,.7,.05,.2)}
function stepEx(){LS=LS.filter(p=>--p.l>0);if(bk&&++bk.f>24)bk=null;if(!ex||pl.dead)return;ex.a=Math.min(1,ex.a+.05);
 if(pw==='eki'&&st==='play'){if(Math.abs(pl.x-ex.x)<70&&pl.x<ex.x+4)ex.go=1;if(ex.go){ex.x=Math.min(ex.x+1.85,W.end-34);if(pl.x<ex.x-120){ex.go=0}}else if(ex.x>ex.x0)ex.x-=1}
 if(st==='play'&&Math.abs(pl.x-ex.x)<17&&pl.y-36<ex.y&&pl.y>ex.y-60)takeEx()}
/* 力を使う（空中のボタン） */
function usePow(J){if(!pw)return;
 if(pw==='rain'){const o=J&&!pl.on&&pl.vy>-1.2;if(o&&!pl.kasa)tone('sine',300,520,.12,.045);pl.kasa=o;if(o){if(ex&&Math.abs(pl.x-ex.x)<30)pl.vy+=((pl.y<-116?.05:-2.3)-pl.vy)*.11-.27;else pl.vy=Math.min(pl.vy,.62)}return}
 if(pw==='eki'||!pl.buf||pl.on||pl.coy||pl.pu||st!=='play'||(pl.vy>1.5&&pl.y>-14&&pl.y<=0&&cur().land.some(([a,b])=>pl.x>=a&&pl.x<=b)))return;
 pl.buf=0;pl.pu=1;const y=pl.y;
 if(pw==='conv'){pl.vy=0;pl.bx=0;LS.push({x:pl.x,y,w:30,on:1,l:110,pw:1});dust(pl.x,y,8,'#fff0c0');tone('triangle',784,784,.25,.05);tone('sine',1568,1568,.2,.02,.05)}
 if(pw==='lib'){pl.vy=-6.2;pl.leap=1;bk={x:pl.x,y,f:0};dust(pl.x,y,7,'#fff6df');tone('triangle',392,784,.22,.05);tone('sine',900,1500,.14,.02,.05)}
 if(pw==='fest'){pl.vy=-4.4;pl.leap=1;pl.bx=pl.f*2.3;const C=['#ffd27a','#ff8a6a','#9fd8ff','#ffb0d0'];for(let i=0;i<34;i++){const a=i/34*6.283,r=i%2?1.7:1;parts.push({x:pl.x,y:y-8,vx:Math.cos(a)*r,vy:Math.sin(a)*r,l:26+Math.random()*14,c:C[i%4],g:.03})}tone('sine',130,50,.35,.09);tone('triangle',1200,500,.25,.015,.04)}}
function reset(keep){pl={f:1,run:0};stand(60);cam=0;cy=0;W=null;dawn=0;ring=-1;parts=[];stage=0;been=[];pw='';exw='';FX=[215,290];clearP();cp=[60,0];endT=0;fade=0;$('#word').className='';if(!keep)pickOpts()}
/* ---------- 入力 ---------- */
const K={l:0,r:0,j:0};let jp=0;
const hold=(id,k)=>{const b=$(id),on=e=>{e.preventDefault();K[k]=1;b.classList.add('on');try{b.setPointerCapture(e.pointerId)}catch(_){}},off=()=>{K[k]=0;b.classList.remove('on')};b.addEventListener('pointerdown',on);['pointerup','pointercancel','lostpointercapture'].forEach(n=>b.addEventListener(n,off))};
hold('#bl','l');hold('#br','r');hold('#bj','j');
const key=v=>e=>{if(e.target.tagName==='TEXTAREA')return;const k=e.key;if(k==='ArrowLeft'||k==='a')K.l=v;else if(k==='ArrowRight'||k==='d')K.r=v;else if((k===' '||k==='ArrowUp'||k==='w'||k==='z')&&st!=='menu'&&st!=='card'){K.j=v;e.preventDefault()}};
addEventListener('keydown',key(1));addEventListener('keyup',key(0));addEventListener('blur',()=>{K.l=K.r=K.j=0});
/* ---------- 場面の切りかえ：今の画面を写しておき、輪が広がった所から次の世界を見せる ---------- */
function open(cx,cyy,v){z.globalCompositeOperation='copy';z.drawImage(cv,0,0);z.globalCompositeOperation='source-over';ring=2;rv=v;rc=[cx,cyy]}
function grab(i){const k=opts[i],x=FX[i];W=WORLDS[k];W.init();been.push(k);clearP();putEx();MU.play(k,pw?[pw]:[]);dawn=0;cp=[Math.max(200,pl.x),0];st='word';open(x-Math.round(cam),G+(i?-34:-70),1);$('#s0').hidden=$('#s1').hidden=true;pl.vx=0;
 const w=$('#word');w.innerHTML=[...W.word].map((c,i)=>`<i style="--i:${i}">${c}</i>`).join('')+`<small>${W.rule}</small>`;w.className='on';wordT=190;
 tone('sine',196,392,1.1,.10);tone('triangle',392,392,.9,.05,.18);tone('triangle',494,494,.9,.05,.32);tone('triangle',587,587,1.4,.06,.46);
 for(let j=0;j<26;j++)parts.push({x:x+(Math.random()-.5)*10,y:(i?0:-40)-Math.random()*70,vx:(Math.random()-.5)*2.4,vy:-Math.random()*1.8,l:40+Math.random()*30,c:'#fff3d0',g:.015})}
/* 世界を通りぬけたら、また色のない町へ */
function next(){st='word';wordT=0;stage++;pw=been[been.length-1];FX=[345,420];clearP();const sx=pl.x-cam;W=null;{const w=$('#word');w.innerHTML=`<b>${POW[pw][0]}</b><small>${POW[pw][1]}</small>`;w.className='on town'}MU.play('town',[pw]);dawn=0;open(sx,G-20,2.2);stand(40);cam=40-sx;cp=[40,0];pickOpts();tone('triangle',523,523,.4,.045);tone('triangle',659,659,.6,.045,.14);MU.prep(['bed:'+opts[0],'bed:'+opts[1]])}
function step(){t++;parts.forEach(p=>{p.x+=p.vx;p.y+=p.vy;p.vy+=p.g;p.l--});parts=parts.filter(p=>p.l>0);if(wordT&&!--wordT)$('#word').className='off';
 if(ring>=0){ring+=rv*(1.2+ring*.045);if(ring>Math.hypot(VW,VH)+20){ring=-1;if(st==='word')st='play'}}
 if(W)W.step(pl,kit);stepEx();if(!W&&stage&&pl.x>FX[0]-130&&$('#word').className==='on town')$('#word').className='off town';
 if(pl.dead){pl.dead++;fade=pl.dead<22?pl.dead/22:pl.dead<34?1:Math.max(0,1-(pl.dead-34)/18);if(pl.dead===28){const d=pl.dead;stand(...cp);pl.dead=d;pl.f=1;W&&W.back0();LS=[];bk=null;cam=cp[0]-VW*.36;cy=0}if(pl.dead>52){pl.dead=0;fade=0}if(pl.dead&&pl.dead<28)pl.y+=1;return}
 const inp=st==='play'&&K.j;if(W&&W.hold){if(inp&&!jp)pl.buf=8;if(W.hold(pl,kit)){jp=inp;pl.pu=0;if(pl.buf)pl.buf--;pl.kasa=false;follow();return}if(pl.eat){pl.eat=0;jp=inp}}
 const go=st==='play'?(K.r?1:0)-(K.l?1:0):0,ac=pl.on?.16:.11;
 if(st==='word'&&W)pl.vx=0;
 const mx=1.5+(pw==='eki'?Math.min(1,(pl.sp||0)/45)*.95:0);if(pw==='eki'){if(go&&go*pl.vx>1.3){if(pl.on)pl.sp=Math.min(45,(pl.sp||0)+1)}else if(!go||go*pl.vx<0)pl.sp=0;if(mx>2.1&&t%2===0)parts.push({x:pl.x-pl.f*10,y:pl.y-6-Math.random()*26,vx:-pl.f*.6,vy:0,l:12,c:'#ffe2a0',g:0})}
 if(go){pl.vx=clamp(pl.vx+go*ac,-mx,mx);pl.f=go>0?1:-1}else pl.vx*=pl.on?.76:.86;if(Math.abs(pl.vx)<.04)pl.vx=0;
 const J=st==='play'&&K.j;if(J&&!jp)pl.buf=8;jp=J;if(pl.buf)pl.buf--;if(pl.on)pl.coy=7;else if(pl.coy)pl.coy--;
 if(pl.buf&&pl.coy){pl.vy=-5.1;pl.buf=pl.coy=0;pl.on=false;pl.bx=pl.ride&&pl.ride.vx||0;pl.ride=null;pl.leap=0;dust(pl.x,pl.y,4);tone('triangle',330,620,.12,.05)}
 if(!J&&pl.vy<-1.9&&!pl.leap&&st==='play')pl.vy=-1.9;
 pl.vy=Math.min(pl.vy+.27,6);if(pl.vy>0)pl.leap=0;if(W&&W.air)W.air(pl,J,kit);usePow(J);
 // 横
 const S=solids();if(pl.ride&&pl.ride.vx)pl.x+=pl.ride.vx;pl.x+=pl.bx?clamp(pl.vx+pl.bx,Math.min(-1.5,pl.bx),Math.max(1.9,pl.bx+.4)):pl.vx;if(pl.x<(W?180:8))pl.x=W?180:8;
 for(const s of S)if(pl.y>s.y0+1&&pl.y-30<s.y1&&pl.x>s.x0-8&&pl.x<s.x1+8){pl.x=pl.x<(s.x0+s.x1)/2?s.x0-8:s.x1+8;pl.vx=0;pl.bx=0;if(pl.ride&&pl.ride.vx){pl.ride=null;pl.on=false}}
 // たて
 const oy=pl.y;pl.y+=pl.vy;let on=false,ride=null;
 if(cur().land.some(([a,b])=>pl.x>=a&&pl.x<=b)&&oy<=.01&&pl.y>=0){pl.y=0;on=true}
 for(const s of S)if(pl.x>s.x0-7&&pl.x<s.x1+7){if(oy<=s.y0+1&&pl.y>=s.y0){pl.y=s.y0;on=true}else if(pl.vy<0&&oy-30>=s.y1&&pl.y-30<s.y1){pl.y=s.y1+30;pl.vy=0}}
 if(pl.vy>=0)for(const p of plats())if(p.on&&Math.abs(pl.x-p.x)<p.w/2+5&&oy<=p.y+1.5&&pl.y>=p.y){if(!p.pw&&W&&W.land_&&W.land_(p,pl,kit)){pl.y=p.y;on=false;pl.on=false;pl.bx=0;break}pl.y=p.y;on=true;ride=p;if(!pl.on)p.b=-1;break}
 if(pl.y>1)for(const[a,b]of cur().land){if(pl.x>a-7&&pl.x<a+20)pl.x=a-7;if(pl.x<b+7&&pl.x>b-20)pl.x=b+7}
 if(on){if(!pl.on&&pl.vy>1.5){pl.land=7;dust(pl.x,pl.y,5);tone('sine',150,80,.07,.05)}pl.vy=0;pl.bx=0;pl.kasa=false;for(const q of cur().cps){const[x,y]=Array.isArray(q)?q:[q,0];if(Math.abs(pl.y-y)<1&&pl.x>=x-22&&x>cp[0])cp=[x,y]}}
 pl.on=on;pl.ride=ride;if(on&&!(ride&&ride.pw))pl.pu=0;if(pl.land)pl.land--;
 const r0=Math.floor(pl.run);if(on)pl.run+=Math.abs(pl.vx)*.115;if(on&&Math.floor(pl.run)!==r0&&Math.floor(pl.run)%3===0){tone('sine',110,70,.04,.022);dust(pl.x-6*pl.f,pl.y,1)}
 if(pl.y>(cur().fallY&&!cur().water.some(([a,b])=>pl.x>a&&pl.x<b)?cur().fallY:30)){pl.dead=1;tone('sine',300,60,.4,.07);if(pl.y>28)for(let i=0;i<18;i++)parts.push({x:pl.x+(Math.random()-.5)*12,y:22,vx:(Math.random()-.5)*2.2,vy:-1.4-Math.random()*2.2,l:36,c:'#bcd4ff',g:.12})}
 if(!W&&st==='play'){if(Math.abs(pl.x-FX[0])<13&&pl.y<-12)grab(0);else if(pl.x>FX[1]-12)grab(1)}
 if(W){dawn=clamp((pl.x-W.dayAt)/(W.dayLen||140),0,1);if(st==='play'&&pl.x>W.end&&pl.on){if(stage<1)next();else{st='card';endT=0;tone('triangle',523,523,.5,.05);tone('triangle',659,659,.5,.05,.16);tone('triangle',784,784,1.2,.06,.32)}}}
 if(st==='card'&&++endT===50)card();
 follow()}
function follow(){const v=pl.ride?pl.ride.vx||0:pl.on?0:pl.bx>1.2?pl.bx:0;cv0+=((Math.abs(v)>1.6?v:v*.3)-cv0)*.06;const want=cv0*11-VW*.12*Math.min(1,Math.abs(cv0)/2.4)+Math.max(W?30:0,pl.x-VW*(.40-.06*pl.f)+pl.vx*6);if(ring<0||st==='play')cam+=(want-cam)*.09;cy+=(Math.max(0,-pl.y+(W&&W.air?66:44)-(G0-16))-cy)*.12}
/* ---------- 描く ---------- */
let VW=170,VH=296,G0=230,G=230,dot=2,WY=0,M,m,B,b,L,l,Q,q,Z,z;
const cv=$('#cv'),out=cv.getContext('2d');
function fit(){const s=$('#stage'),w=s.clientWidth,h=s.clientHeight,d=window.devicePixelRatio||1,k=Math.max(1,Math.round(Math.min(w/165,h/225)*d));dot=k/d;VW=Math.min(520,Math.ceil(w/dot));VH=Math.ceil(h/dot);G0=G=VH-Math.min(66,Math.round(VH*.24));
 cv.width=VW;cv.height=VH;cv.style.width=VW*dot+'px';cv.style.height=VH*dot+'px';[M,B,L,Q,Z]=[0,0,0,0,0].map(()=>mk(VW,VH));[m,b,l,q,z]=[M,B,L,Q,Z].map(c=>{const x=c.getContext('2d');x.imageSmoothingEnabled=false;return x})}
const col=(a,c,k)=>`rgb(${a.map((v,i)=>Math.round(lerp(v,c[i],k))).join()})`;
const STAR=[...Array(26)].map((_,i)=>[(i*.6180339+.07)%1,(i*61.7+i*i*3.1)%150,i%5]);
const kit={I,LT,tone,dust,get b(){return b},get m(){return m},get t(){return t},get VW(){return VW},get VH(){return VH},get G(){return G},get c(){return Math.round(cam)},get dw(){return W?dawn:1},
 X:x=>Math.round(x-Math.round(cam)),put(n,x,y){const X=kit.X(x),i=I[n];if(X<VW&&X+i.width>0)b.drawImage(i,X,G+y)},
 tile(x,img,off,y,w=img.width){for(let i=-((off%w)+w)%w;i<VW;i+=w)x.drawImage(img,Math.round(i),y)},
 clip(x,a,e,f){const p=Math.max(0,kit.X(a)),r=Math.min(VW,kit.X(e));if(r<=p)return;x.save();x.beginPath();x.rect(p,0,r-p,VH);x.clip();f();x.restore()},
 sky(n,al){m.globalAlpha=al;for(let x=0;x<VW;x+=8)m.drawImage(I[n],0,0,8,320,x,0,8,G+20);m.globalAlpha=1},
 stars(){for(const[a,y,k]of STAR){if((t+k*40)%260<14)continue;m.fillStyle=k?'#9fb3e6':'#fff6df';m.globalAlpha=k?.55:.95;m.fillRect(Math.round(a*VW),y,1,1)}m.globalAlpha=1},
 city(s,al){m.globalAlpha=al;kit.tile(m,I['far_'+s],cam*.15,G-128);kit.tile(m,I['mid_'+s],cam*.36+90,G-92);m.globalAlpha=1},
 wire(n,al=1){m.globalAlpha=al;kit.tile(m,n?WN:I.wire,cam*.7,G-(VH<260?116:150));m.globalAlpha=1}};
function scene(){const w=cur(),{X,c}=kit,dw=kit.dw;m.globalAlpha=1;m.globalCompositeOperation='source-over';
 if(W&&dw<1)W.back(kit);if(dw>0&&!(W&&W.split)){kit.sky('sky_d',dw);kit.city('d',dw);kit.wire(0,dw)}else if(dw>=1)W.back(kit);
 b.globalCompositeOperation='source-over';b.clearRect(0,0,VW,VH);
 if(W)W.draw(kit);else for(let x=-430;x<900;x+=190)kit.put('bush',x,-26);
 for(const[a,e]of w.land){const sp=W&&W.split;for(const[p,r,n]of sp?[[a,sp,'lib_floor'],[sp,e,'ground']]:[[a,e,w.floor||'ground']])kit.clip(b,p,r,()=>{b.save();b.beginPath();b.rect(0,G,VW,VH);b.clip();kit.tile(b,I[n],c,G);b.restore()});
  if(X(e)<VW+12&&X(e)>-2)b.drawImage(I.bank,X(e)-10,G);if(X(a)>-12&&X(a)<VW){b.save();b.scale(-1,1);b.drawImage(I.bank,-X(a)-10,G);b.restore()}}
 for(const p of plats()){const x=X(p.x);if(p.pw){const k=Math.min(1,p.l/30);b.globalAlpha=p.l<40&&p.l%8<3?.35:1;b.fillStyle='#fff6d8';b.fillRect(x-15,G+Math.round(p.y),30,2);b.fillStyle='#ffcf7a';b.fillRect(x-13,G+Math.round(p.y)+2,26,2);b.fillStyle='#e0953a';b.fillRect(x-9,G+Math.round(p.y)+4,18,1);b.globalAlpha=1}else if(x>-40&&x<VW+40)W.platDraw(kit,p)}
 if(bk)b.drawImage(I.book,Math.min(4,1+Math.floor(bk.f/6))*48,0,48,40,X(bk.x)-24,G+Math.round(bk.y)-30,48,40);
 if(ex&&pw==='rain'&&st!=='card'){b.fillStyle='#f4fbff';for(let i=0;i<8;i++){const y=6-((t*(1.6+i%3*.4)+i*31)%150);b.globalAlpha=.55*ex.a;for(let j=0;j<22;j+=2)b.fillRect(X(ex.x)-24+i*7+Math.round(Math.sin((y+j)*.07+i)*2),G+Math.round(y+j),1,1)}b.globalAlpha=1}
 if(pl.dead<28){const F=A.f,k=!pl.on?(pl.vy<.4&&!pl.kasa?F.up[0]:F.down[0]):pl.land?F.land[0]:Math.abs(pl.vx)>.15?F.run[0]+Math.floor(pl.run)%6:t%170<7?F.blink[0]:F.idle[0]+(Math.floor(t/26)%2),px=X(pl.x),py=G+Math.round(pl.y)+2-A.h;
  b.save();b.translate(px,py);b.scale(pl.f,1);if(pl.kasa){b.fillStyle='#3a2a20';b.fillRect(9,-6,1,28);b.drawImage(I.kasa,-12,-26)}b.drawImage(I['c_'+who],k*A.w,0,A.w,A.h,-20,0,A.w,A.h);b.restore()}
 for(const p of parts){b.fillStyle=p.c;const s=p.l>16?2:1;b.fillRect(X(p.x),G+Math.round(p.y),s,s)}
 // 暗さと明かり
 if(W&&dw<1){const k=1-dawn,Li=(cc,s)=>(im,x,y,a=1)=>{x=X(x);if(x>VW||x+im.width<0||a<=0)return;cc.globalAlpha=Math.min(1,a*s*k);cc.drawImage(im,x,Math.round(G+y));cc.globalAlpha=1};
  l.globalCompositeOperation='source-over';l.fillStyle=col(W.amb,[255,244,228],dawn);l.fillRect(0,0,VW,VH);l.globalCompositeOperation='lighter';W.lights(kit,Li(l,1));for(const p of LS)Li(l,1)(LT.globe,p.x-70,p.y-75,1);if(bk)Li(l,1)(LT.glow,bk.x-75,bk.y-50,1);if(ex)Li(l,1)(LT.globe,ex.x-70,ex.y-100,.7);Li(l,1)(LT.you,pl.x-38,pl.y-54,.8);
  l.fillStyle=`rgba(224,214,190,${k})`;W.solidLight(kit,(x,y,w,h)=>l.fillRect(X(x),G+y,w,h));
  q.globalCompositeOperation='copy';q.drawImage(B,0,0);b.globalCompositeOperation='multiply';b.drawImage(L,0,0);b.globalCompositeOperation='destination-in';b.drawImage(Q,0,0);b.globalCompositeOperation='source-over';
  m.drawImage(B,0,0);m.globalCompositeOperation='lighter';W.lights(kit,Li(m,.17));W.emit(kit,(x,y,w,h,cc,a=1)=>{m.fillStyle=cc;m.globalAlpha=clamp(a*k,0,1);m.fillRect(X(x),G+Math.round(y),w,h)});m.globalAlpha=1;m.globalCompositeOperation='source-over'}
 else m.drawImage(B,0,0);
 // 水と、ぬれた地面への映りこみ
 const rf=(x0,x1,y0,y1,base,sc,al,am)=>{x0=Math.max(0,x0);x1=Math.min(VW,x1);if(x1<=x0)return;for(let y=y0;y<y1&&y<VH;y++){const s=Math.round(base-(y-y0)*sc)-1;if(s<0)break;const o=Math.round(Math.sin(y*.9+t*.045)*am*(.4+(y-y0)/40));m.globalAlpha=al*(1-(y-y0)/(y1-y0)*.55);m.drawImage(M,x0,s,x1-x0,1,x0+o,y,x1-x0,1)}m.globalAlpha=1};
 for(const[a,e]of w.water)kit.clip(m,a,e,()=>{const x0=Math.max(0,X(a)),x1=Math.min(VW,X(e)),wy=G+15;m.fillStyle=col(W.amb.map(v=>v*(W===WORLDS.rain?.62:.24)),[120,150,180],dawn);m.fillRect(x0,wy,x1-x0,VH-wy);rf(x0,x1,wy,VH,G+14,1.5,.62,2.2);m.fillStyle='#dfe9ff';for(let i=0;i<9;i++){const y=wy+3+i*5,x=((i*53+Math.floor(t/7)*(i%2?1:-1)-c)%190+190)%190;m.globalAlpha=.22;m.fillRect(Math.round(x+x0),y,5+i%4*2,1)}m.globalAlpha=1});
 if(W&&dawn<1)for(const[a,e]of w.land){const k=(1-dawn)*w.wet,x1=Math.min(X(e)-1,W.split?X(W.split):1e9);rf(X(a),x1,G+3,G+14,G-1,2.6,.26*k,.6);rf(X(a),x1,G+22,VH,G-4,2.1,.30*k,1.6)}
 if(W&&W.front&&dawn<1)W.front(kit);
 if(!W){m.globalCompositeOperation='color';m.globalAlpha=.86;m.fillStyle='#c9ab7c';m.fillRect(0,0,VW,VH);m.globalCompositeOperation='screen';m.globalAlpha=.62;m.fillStyle='#d8c6a6';m.fillRect(0,0,VW,VH);m.globalAlpha=1;m.globalCompositeOperation='source-over'}}
function render(){G=G0+Math.round(cy);scene();
 if(ring>=0){const[cx,y0]=rc;z.globalCompositeOperation='destination-out';z.beginPath();for(let y=-Math.ceil(ring);y<=ring;y+=2){const w=Math.sqrt(Math.max(0,ring*ring-y*y))+Math.sin(y*.13+ring*.05)*5;if(w>0)z.rect(Math.round(cx-w),Math.round(y0+y),Math.round(w*2),2)}z.fill()}
 out.imageSmoothingEnabled=false;out.drawImage(M,0,0);
 if(ring>=0){out.drawImage(Z,0,0);out.fillStyle='#fff0c0';for(let i=0;i<140;i++){const a=i/140*6.283,r=ring+Math.sin(i*7.7)*4;out.globalAlpha=.75;out.fillRect(Math.round(rc[0]+Math.cos(a)*r),Math.round(rc[1]+Math.sin(a)*r),i%3?1:2,i%3?1:2)}out.globalAlpha=1}
 $('#fade').style.opacity=fade;
 const ox=($('#stage').clientWidth-VW*dot)/2;[0,1].forEach(i=>{const s=$('#s'+i);if(s.hidden)return;s.style.opacity=ring>=0&&!W?clamp((ring-120)/80,0,1):1;const w=s.offsetWidth,h=s.offsetHeight;s.style.transform=`translate(${(FX[i]-Math.round(cam))*dot+ox-w/2}px,${(G-(i?9:44))*dot-h+Math.sin(t*.035+i*2)*4}px) rotate(${Math.sin(t*.028+i)*1.6}deg)`});
 if(ex){const s=$('#s2'),w=s.offsetWidth,h=s.offsetHeight;s.style.opacity=ring>=0?0:ex.a;s.style.transform=`translate(${(ex.x-Math.round(cam))*dot+ox-w/2}px,${(G+ex.y)*dot-h+Math.sin(t*.05)*4}px) rotate(${Math.sin(t*.04)*2+(ex.go?6:0)}deg)`}}
/* ---------- くり返し（見えないときは止める） ---------- */
let raf=0,last=0,ac=0;
function loop(ts){raf=requestAnimationFrame(loop);if(!last)last=ts;ac+=Math.min(80,ts-last);last=ts;let n=0;while(ac>=16.6){step();ac-=16.6;n++}if(n)render()}
const run=()=>{if(!raf){last=0;raf=requestAnimationFrame(loop)}};
document.addEventListener('visibilitychange',()=>{if(document.hidden){cancelAnimationFrame(raf);raf=0;K.l=K.r=K.j=0}else run()});
addEventListener('resize',()=>{if(st==='card')return;fit();ring=-1;if(st==='word')st='play';render()});
/* ---------- はじめ・おわり ---------- */
const show=id=>{document.querySelectorAll('.ov').forEach(o=>o.classList.toggle('on',o.id===id));document.body.classList.toggle('menu',!!id)};
const begin=()=>{reset(st==='menu');st='play';show('');MU.boot();MU.play('town');MU.prep(['bed:'+opts[0],'bed:'+opts[1],'car:'+opts[0],'car:'+opts[1]]);tone('triangle',523,784,.2,.05)};
$('#start').onclick=begin;$('#again').onclick=begin;$('#again2').onclick=begin;
$('#who').innerHTML=[['gear','ギア先輩'],['memo','メモ子'],['radio','ラジオ']].map(([k,n])=>`<button data-k="${k}" aria-label="${n}" aria-pressed="${k===who}"><canvas width="40" height="38"></canvas></button>`).join('');
document.querySelectorAll('#who button').forEach(x=>{const g=x.querySelector('canvas').getContext('2d');g.drawImage(I['c_'+x.dataset.k],0,0,A.w,A.h,0,0,A.w,A.h);x.onclick=()=>{who=x.dataset.k;document.querySelectorAll('#who button').forEach(y=>y.setAttribute('aria-pressed',y===x));tone('triangle',700,700,.06,.05)}});
const words=()=>[...been.map(k=>WORLDS[k].word),...(exw?[exw]:[])];
function card(){MU.play('town',been);$('#s2').hidden=true;$('#word').className='';const w=words();$('#w0').textContent=w[0]||'';$('#w1').textContent=w[1]||'';$('#w2').textContent=w[2]||'';$('#w2').hidden=$('#x2').hidden=!w[2];$('#qq').textContent=`この${w[2]?'3つ':'ふたつ'}を合わせたら、何ができる？`;$('#ta').value='';$('#post').disabled=true;show('o1');try{P&&P.IB.medal&&P.IB.medal.add(3,'game')}catch(e){}}
$('#ta').oninput=()=>{$('#post').disabled=!$('#ta').value.trim()};
$('#post').onclick=()=>{const v=$('#ta').value.trim();if(!v)return;const s=`${words().join(' × ')}\n${v}`;let ok=0;try{if(P&&P.IB.addMine){P.IB.addMine(s,'ideal',{from_game:'bouken'});ok=1}}catch(e){}$('#o2 h1').textContent=ok?'箱に入れました':'思いついたこと';$('#o2 small').hidden=!!ok;$('#done').textContent=v;show('o2');tone('triangle',660,990,.3,.07)};
const snd=()=>{const b=$('#snd');b.classList.toggle('off',!MU.on);b.setAttribute('aria-label',MU.on?'音楽を消す':'音楽を流す');b.setAttribute('aria-pressed',MU.on)};$('#snd').onclick=()=>{MU.toggle();snd()};snd();
fit();reset();run();
window.__bk={st:()=>({x:pl.x,y:pl.y,vy:pl.vy,on:pl.on,kasa:pl.kasa,st,w:W?been[been.length-1]:'',stage,dawn,dead:pl.dead,cp,VW,VH,G,dot,t,pw,pu:pl.pu||0,vx:pl.vx,ex:ex?[ex.x,ex.y]:null,exw,FX,...(W&&W.info?W.info():{})}),
 warp:(k,x,y=0)=>{wordT=0;$('#word').className='';ring=-1;$('#s0').hidden=$('#s1').hidden=true;st='play';W=WORLDS[k];W.init();been=stage?[been[0]||'conv',k]:[k];dawn=0;cp=[Math.min(x,436),0];cv0=0;pl.f=1;stand(x,y);cam=x-VW*.36;clearP();if(pw)putEx()},pow:k=>{pw=k;stage=1},opts:v=>{opts=v;v.forEach((k,i)=>$('#s'+i).textContent=WORLDS[k].word)},K,WORLDS,step,render,plats,solids,land:()=>cur().land};
})();
