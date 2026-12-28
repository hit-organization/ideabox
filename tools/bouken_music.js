/* アイデア大冒険の曲を作る道具（tools/bouken_music.py がブラウザで動かす）。楽譜と楽器はここ。
   全部の曲が同じ速さ・同じ和音・同じ旋律で、世界ごとに楽器だけが違う。だから途中で入れかえても途切れない。
   bed＝その世界の曲。car＝その世界から持っていく楽器（2つ目の世界の曲に重なる） */
window.MK=(()=>{
const BPM=84,Bt=60/BPM,BARS=16,LEN=BARS*4*Bt,TAIL=3,SR=32000;
const CH=[[43,[59,62,66,69]],[45,[61,64,66,69]],[42,[57,61,64,69]],[47,[57,62,66,69]],[40,[55,59,62,66]],[45,[55,59,62,64]],[38,[57,61,64,66]],[38,[54,60,64,69]]];
const TH=[[[0,78,1.5],[1.5,76,.5],[2,74,1],[3,69,1]],[[0,73,2],[2.5,76,1.5]],[[0,73,1.5],[1.5,69,.5],[2,76,2]],[[0,74,2.5],[3,78,1]],[[0,79,1.5],[1.5,78,.5],[2,76,1],[3,71,1]],[[0,74,2],[2.5,76,.5],[3,69,1]],[[0,69,1],[1,74,1],[2,76,.5],[2.5,78,1.5]],[[0,76,3]]],TH2=[[[0,78,1],[1,76,1],[2,74,2]],[[0,74,3]]];
const f=m=>440*2**((m-69)/12);let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
/* ---------- 楽器 ---------- */
function kit(c,dry,wet){const nb=c.createBuffer(1,c.sampleRate*2,c.sampleRate),nd=nb.getChannelData(0);for(let i=0;i<nd.length;i++)nd[i]=rnd()*2-1;const ks={};
 const outp=(pan,s)=>{const g=c.createGain();let n=g;if(c.createStereoPanner){n=c.createStereoPanner();n.pan.value=pan;g.connect(n)}n.connect(dry);const w=c.createGain();w.gain.value=s;n.connect(w);w.connect(wet);return g};
 const osc=(t,ty,fr,d,to)=>{const o=c.createOscillator();o.type=ty;o.frequency.value=fr;o.connect(to);o.start(t);o.stop(t+d);return o};
 const dec=(t,a,v,d,to)=>{const g=c.createGain();g.gain.setValueAtTime(.00001,t);g.gain.linearRampToValueAtTime(v,t+a);g.gain.exponentialRampToValueAtTime(.00001,t+d);g.connect(to);return g};
 const nz=(t,d,v,ty,fr,q,to)=>{const s=c.createBufferSource(),b=c.createBiquadFilter();s.buffer=nb;b.type=ty;b.frequency.value=fr;b.Q.value=q;s.connect(b);b.connect(dec(t,.002,v,d,to));s.start(t,rnd());s.stop(t+d)};
 return{
 piano(t,m,d,v,p=0){const o=outp(p,.45),F=f(m);[[1,1,2.6],[2,.32,1.5],[3,.12,.9],[4.01,.05,.5]].forEach(([k,a,l])=>osc(t,'sine',F*k,l+.05,dec(t,.006,v*a,l,o)));nz(t,.05,v*.12,'lowpass',500,1,o)},
 ep(t,m,d,v,p=0){const o=outp(p,.3),F=f(m),L=Math.max(.6,d*1.3),g=dec(t,.005,v,L,o),a=osc(t,'sine',F,L,g),mg=c.createGain();mg.gain.setValueAtTime(F*1.3,t);mg.gain.exponentialRampToValueAtTime(F*.05,t+.7);mg.connect(a.frequency);osc(t,'sine',F,L,mg);osc(t,'sine',F*7,.3,dec(t,.002,v*.07,.25,o))},
 bell(t,m,d,v,p=0){const o=outp(p,.6),F=f(m);[[1,1,1.8],[3.01,.22,.7],[6.2,.07,.3]].forEach(([k,a,l])=>osc(t,'sine',F*k,l,dec(t,.003,v*a,l,o)))},
 marimba(t,m,d,v,p=0){const o=outp(p,.4),F=f(m);[[1,1,.55],[3.95,.25,.14]].forEach(([k,a,l])=>osc(t,'sine',F*k,l,dec(t,.003,v*a,l,o)));nz(t,.02,v*.2,'bandpass',1800,1,o)},
 harp(t,m,d,v,p=0){if(!ks[m]){const r=c.sampleRate,N=Math.round(r/f(m)-.5),n=Math.floor(r*1.7),b=c.createBuffer(1,n,r),x=b.getChannelData(0);let l=0;for(let i=0;i<N;i++){l=l*.55+(rnd()*2-1)*.45;x[i]=l}for(let i=N;i<n;i++)x[i]=(x[i-N]+x[Math.max(0,i-N-1)])*.4985;for(let i=n-2000;i<n;i++)x[i]*=(n-i)/2000;ks[m]=[b,f(m)*(N+.5)/r]}
  const s=c.createBufferSource(),g=c.createGain();s.buffer=ks[m][0];s.playbackRate.value=ks[m][1];g.gain.value=v*2;s.connect(g);g.connect(outp(p,.5));s.start(t)},
 flute(t,m,d,v,p=0){const o=outp(p,.6),F=f(m),g=c.createGain(),e=t+d*.95;g.gain.setValueAtTime(.00001,t);g.gain.linearRampToValueAtTime(v,t+.09);g.gain.setValueAtTime(v,Math.max(t+.1,e-.08));g.gain.linearRampToValueAtTime(.00001,e+.12);g.connect(o);
  const a=osc(t,'triangle',F,d+.2,g);a.frequency.setValueAtTime(F*.97,t);a.frequency.linearRampToValueAtTime(F,t+.07);const l=c.createGain();l.gain.setValueAtTime(0,t);l.gain.linearRampToValueAtTime(F*.009,t+Math.min(.5,d));l.connect(a.frequency);osc(t,'sine',5.4,d+.2,l);nz(t,Math.max(.12,d*.6),v*.16,'bandpass',F*2,2,o)},
 reed(t,m,d,v,p=0){const o=outp(p,.5),F=f(m),b=c.createBiquadFilter(),g=c.createGain();b.type='lowpass';b.frequency.value=F*3.2;g.gain.setValueAtTime(.00001,t);g.gain.linearRampToValueAtTime(v*.7,t+.08);g.gain.linearRampToValueAtTime(v*.5,t+d*.8);g.gain.linearRampToValueAtTime(.00001,t+d+.12);b.connect(g);g.connect(o);osc(t,'square',F,d+.2,b)},
 pad(t,ms,d,v,lp=750){const o=outp(0,.7),b=c.createBiquadFilter(),g=c.createGain();b.type='lowpass';b.frequency.value=lp;g.gain.setValueAtTime(.00001,t);g.gain.linearRampToValueAtTime(v,t+.8);g.gain.setValueAtTime(v,t+d-.2);g.gain.linearRampToValueAtTime(.00001,t+d+.9);b.connect(g);g.connect(o);ms.forEach(m=>[-5,5].forEach(k=>{osc(t,'sawtooth',f(m),d+1,b).detune.value=k}))},
 bass(t,m,d,v){v*=.5;const o=outp(0,.06),g=c.createGain();g.gain.setValueAtTime(.00001,t);g.gain.linearRampToValueAtTime(v,t+.015);g.gain.exponentialRampToValueAtTime(v*.35,t+d*.8);g.gain.linearRampToValueAtTime(.00001,t+d);g.connect(o);osc(t,'sine',f(m),d,g);const h=c.createGain();h.gain.value=.5;h.connect(g);osc(t,'triangle',f(m+12),d,h)},
 kick(t,v){v*=.6;const o=outp(0,.05),a=osc(t,'sine',110,.3,dec(t,.003,v,.26,o));a.frequency.setValueAtTime(110,t);a.frequency.exponentialRampToValueAtTime(46,t+.09)},
 brush(t,v,p=.15){nz(t,.13,v,'bandpass',2600,.6,outp(p,.25))},hat(t,v,p=-.25){nz(t,.045,v,'highpass',7000,.7,outp(p,.1))},
 taiko(t,v,hi=0){if(!hi)v*=.7;const o=outp(hi?.25:-.05,.5),F=hi?170:92,L=hi?.3:.7,a=osc(t,'sine',F,L,dec(t,.003,v,L,o));a.frequency.setValueAtTime(F*1.5,t);a.frequency.exponentialRampToValueAtTime(F,t+.06);nz(t,.05,v*.5,'lowpass',900,1,o)},
 kane(t,v){const o=outp(.35,.35);[2093,3130,4712].forEach((F,i)=>osc(t,'sine',F,.35,dec(t,.001,v/(i+1),.3,o)))},
 rail(t,v){const o=outp(0,.15);nz(t,.07,v,'bandpass',420,1.2,o);osc(t,'sine',74,.1,dec(t,.002,v*.8,.09,o))},
 air(t,d,v,fr){const s=c.createBufferSource(),b=c.createBiquadFilter(),g=c.createGain();s.buffer=nb;s.loop=true;b.type='bandpass';b.frequency.value=fr;b.Q.value=.4;g.gain.value=v;s.connect(b);b.connect(g);g.connect(dry);s.start(t);s.stop(t+d)}}}
/* ---------- 曲 ---------- */
const bars=fn=>{for(let b=0;b<BARS;b++)fn(b*4*Bt,CH[b%8],b)},theme=(fn,tr=0,sw=0)=>bars((t,c,b)=>{const L=b>13?TH2[b-14]:TH[b%8];L.forEach(([q,m,d])=>fn(t+(q+(q%1?sw:0))*Bt,m+tr,d*Bt,b))});
const SONG={
 town(k){bars((t,[r,n],b)=>{k.pad(t,n.slice(0,3),4*Bt,.012,600);k.piano(t,r+12,3,.13,-.2);if(b%2)k.piano(t+2*Bt,n[2],2,.07,.2)});theme((t,m,d,b)=>b<8?k.piano(t,m,d,.15,.1):b%2||k.piano(t,m,d,.13,.1))},
 conv(k){bars((t,[r,n],b)=>{[0,2.58].forEach((q,i)=>n.forEach((m,j)=>k.ep(t+q*Bt+j*.012,m,i?1:1.6,.07,(j-1.5)*.2)));k.bass(t,r,1.4*Bt,.2);k.bass(t+2.58*Bt,r+(b%2?7:12),1*Bt,.15);k.kick(t,.3);k.kick(t+2.58*Bt,.22);k.brush(t+Bt,.09);k.brush(t+3*Bt,.1);for(let i=0;i<8;i++)k.hat(t+(i/2+(i%2?.08:0))*Bt,i%2?.028:.018)});theme((t,m,d)=>k.bell(t,m,d,.17,.1),0,.08)},
 rain(k){k.air(0,LEN+.01,.012,5200);bars((t,[r,n],b)=>{k.pad(t,n,4*Bt,.013,820);k.bass(t,r,3.6*Bt,.15);[0,2,1,3,2,1,3,2].forEach((j,i)=>k.marimba(t+i/2*Bt,n[j]+(i%3===2?12:0),.3,i%4?.075:.11,(i%4-1.5)*.3))});theme((t,m,d)=>k.reed(t,m,d*.96,.095,-.1),-12)},
 lib(k){bars((t,[r,n],b)=>{k.pad(t,[r+12,n[1]],4*Bt,.016,520);k.bass(t,r,3.8*Bt,.09);const a=[n[0],n[1],n[2],n[3],n[0]+12,n[3],n[2],n[1]];a.forEach((m,i)=>k.harp(t+i/2*Bt,m,.5,i?.13:.18,(i-4)*.12))});theme((t,m,d)=>k.bell(t,m,d,.095,.1),12)},
 fest(k){bars((t,[r,n],b)=>{[[0,1,0],[1.5,.55,0],[2,.8,0],[3,.4,1],[3.5,.5,1]].forEach(([q,v,h])=>k.taiko(t+q*Bt,.24*v,h));if(b%4===3)[3,3.25,3.5,3.75].forEach((q,i)=>k.taiko(t+q*Bt,.07+i*.03,1));[0,1,1.5,2,3,3.5].forEach((q,i)=>k.kane(t+q*Bt,i%3?.012:.022));k.bass(t,r,1.8*Bt,.13);k.bass(t+2*Bt,r+7,1.6*Bt,.1);[1,3].forEach(q=>n.forEach((m,j)=>k.harp(t+(q+j*.03)*Bt,m,.3,.07,(j-1.5)*.2)))});
  theme((t,m,d,b)=>{if(d>1)k.flute(Math.max(0,t-.07),m+2,.08,.04,.05);k.flute(t,m,d*.97,.10,.05)})},
 eki(k){bars((t,[r,n],b)=>{k.pad(t,n,4*Bt,.014,1100);for(let i=0;i<8;i++)k.bass(t+i/2*Bt,r+(i%4===3?12:0),.42*Bt,i%2?.11:.17);[0,.25,2,2.25].forEach((q,i)=>k.rail(t+q*Bt,i%2?.1:.15));for(let i=0;i<16;i++)k.hat(t+i/4*Bt,i%4===2?.036:.013);k.kick(t,.24);k.kick(t+2*Bt,.2);k.brush(t+Bt,.07);k.brush(t+3*Bt,.08);[0,1,2,3,2,1].forEach((j,i)=>k.harp(t+(i*.75)*Bt,n[j]+12,.3,.085,(i%2-.5)*.7))});theme((t,m,d)=>{k.reed(t,m-12,d*.95,.085,-.15);k.ep(t,m,d,.10,.15)})}};
const CAR={
 conv(k){bars((t,[,n],b)=>{k.bell(t+1.5*Bt,n[3]+12,1,.12,.35);k.bell(t+2*Bt,n[2]+12,1,.08,-.35);if(b%2)k.bell(t+3.5*Bt,n[1]+24,1,.06,.2)})},
 rain(k){bars((t,[,n],b)=>{for(let i=0;i<12;i++)if(rnd()<.5)k.marimba(t+i/3*Bt,n[Math.floor(rnd()*4)]+12+(rnd()<.3?12:0),.3,.06+rnd()*.07,rnd()*1.4-.7)})},
 lib(k){bars((t,[,n],b)=>{const u=[...n,...n.map(m=>m+12)];u.forEach((m,i)=>k.harp(t+(b%2?2+i/4:i/4)*Bt,(b%4===3?u[7-i]:m)+(b%2?0:0),.4,.09+i*.008,(i-4)*.16))})},
 fest(k){bars((t,[,n],b)=>{[[2.5,.5],[3,.8],[3.5,.6]].forEach(([q,v])=>k.taiko(t+q*Bt,.13*v,1));if(b%2){k.flute(t+1*Bt,n[3]+12,.45*Bt,.06,.3);k.flute(t+1.5*Bt,n[2]+12,.45*Bt,.055,.3);k.flute(t+2*Bt,n[3]+12,1.6*Bt,.065,.3)}k.kane(t+Bt*3,.014)})},
 eki(k){bars((t,[r,n],b)=>{for(let i=0;i<8;i++)k.harp(t+i/2*Bt,(i%2?n[2]:n[0])+12,.3,i%4?.08:.12,i%2?.5:-.5);for(let i=0;i<16;i++)k.hat(t+i/4*Bt,i%4===0?.05:.024,.3);[0,.25].forEach(q=>k.rail(t+q*Bt,.09))})}};
const buf={},use=[];
function make(id){if(buf[id]){use.splice(use.indexOf(id),1);use.push(id);return buf[id]}use.push(id);while(use.length>9){const o=use.shift();delete buf[o]}
 return buf[id]=(async()=>{const O=window.OfflineAudioContext||window.webkitOfflineAudioContext,mk=r=>new O(2,Math.ceil((LEN+TAIL)*r),r);let c;try{c=mk(SR)}catch(e){c=mk(44100)}const r=c.sampleRate;seed=7+id.length*31+id.charCodeAt(2);
  const dry=c.createGain(),wet=c.createGain(),cv=c.createConvolver(),ir=c.createBuffer(2,r*2.2|0,r);for(let h=0;h<2;h++){const x=ir.getChannelData(h);let l=0;for(let i=0;i<x.length;i++){const q=i/x.length;l+=((rnd()*2-1)-l)*(.75-.55*q);x[i]=l*Math.pow(1-q,3.2)}}cv.buffer=ir;wet.connect(cv);cv.connect(c.destination);dry.connect(c.destination);
  const [a,n]=id.split(':');(a==='bed'?SONG:CAR)[n](kit(c,dry,wet));const s=await new Promise((ok,ng)=>{c.oncomplete=e=>ok(e.renderedBuffer);const p=c.startRendering();p&&p.then&&p.then(ok,ng)});
  const N=Math.round(LEN*r),ch=[0,1].map(h=>s.getChannelData(h));let e=0,pk=0;for(const x of ch){for(let i=N;i<x.length;i++)x[i-N]+=x[i];for(let i=0;i<N;i++){e+=x[i]*x[i];const v=Math.abs(x[i]);if(v>pk)pk=v}}
  return{b:s,g:Math.min((a==='bed'?.06:.036)/Math.sqrt(e/N/2),.5/pk),pk,rms:Math.sqrt(e/N/2)}})().catch(e=>{delete buf[id];throw e})}
return{make,LEN,ids:[...Object.keys(SONG).map(k=>'bed:'+k),...Object.keys(CAR).map(k=>'car:'+k)]}})();
