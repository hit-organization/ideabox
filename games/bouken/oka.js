/* 町おこし大冒険：ホーム画面。1画面で見える坂の町に、お店で買った物を好きな場所へ置く。
   走る画面（game.js）とは別のキャンバス。町と品物のデータは mati.js。
   TT＝{h:お金, m:いまいる町, n:行ける町の数, z:さいごに買った建物, u:{'町:建物':お金を集めた時刻},
        t:[町ごとに {i:[[名前,段(0〜3),横(0〜1),大きさ1〜3]…置いた物], s:{しまった物:数}, g:お願いをかなえた数, w:いまのお願い, x:いちどMAXになった}]} */
const OKA=g=>{const{$,I,LT,mk,TT,MACHI,TATE,A,clamp,tone}=g,MAXH=8*36e5,GEN=5;
let VW=260,VH=560,dot=1.5,rows=4,Y=[],Q=480,cv=$('#hm'),x=cv.getContext('2d'),still=null,ie=[],hi=[],t=0,ps=[],ob=[],fu=[],hold=null,an=null,kaz=new Map(),wide=false,boxx=0,say=0,sk=0,kao=0,yo=0,tn=0,tab=0;
const rn=n=>{let v=Math.imul(n^0x9e3779b9,0x85ebca6b);v^=v>>>13;v=Math.imul(v,0xc2b2ae35);return((v^v>>>16)>>>0)/4294967296};
const T=()=>TT.t[TT.m],M=()=>MATI[TT.m],big=k=>!!TATE[k],na=k=>big(k)?TATE[k][0]:MONO[k].n,src=(k,l)=>I[big(k)?'t_'+k+l:MONO[k].i||'m_'+k],find=k=>T().i.find(o=>o[0]===k);
const lvl=k=>{const o=find(k);return o?o[3]:0},neda=k=>big(k)?Math.round(NE[k]*(NB[lvl(k)]||0)/10)*10:MONO[k].p;
const jin=()=>T().i.reduce((a,[k,,,l])=>a+(big(k)?l:MONO[k].jin||0),0);
/* 村長の満足度：高い物ほど上がる。同じ物をならべると、2つ目からは少しずつ。お願いをかなえると大きく上がる */
const NEGAI=12;function man(){const c={};let p=T().g*NEGAI;for(const[k,,,l]of T().i)if(big(k)){for(let j=0;j<l;j++)p+=NE[k]*NB[j]/10}else{c[k]=(c[k]||0)+1;p+=Math.max(1,MONO[k].p/10*[1,.6,.4,.25][Math.min(3,c[k]-1)])}return Math.min(1,p/M().max)}
const ALL=Object.keys(TATE),aru=()=>[...Object.keys(MONO).filter(k=>(MONO[k].m||0)<=TT.m&&!MONO[k].kin)];
/* まだ置いていない金の物。お願いを聞けるか（満足度MAXのあとも、次の町を始めたら、また聞ける） */
const kins=()=>KIN.filter(k=>T().s[k]>0),kiku=()=>man()<1||TT.m===MATI.length-1||!!TT.t[TT.m+1].i.length;
/* 村長のお願い：まだ町に無い物から1つ。はじめの町のはじめの3つだけは決まっている */
const okeru=k=>big(k)?lvl(k)<3:aru().includes(k);
function negai(){const s=T();if(s.w&&okeru(s.w)&&!(big(s.w)&&s.wl!==lvl(s.w)))return;const f=TT.m===0&&['ki','inu','bench'][s.g];let k=f&&!find(f)?f:'';if(!k){const a=aru().filter(k=>!find(k)&&k!==s.w&&neda(k)<=220+s.g*130&&(MONO[k].m===TT.m||!TT.m||Math.random()<.3)),b=ALL.filter(k=>lvl(k)<(s.g>4?3:1)),l=[...a,...a.filter(k=>MONO[k].m===TT.m&&TT.m),...b,...b],q=l.length?l:aru();k=q[Math.random()*q.length|0]}s.w=k;s.wl=big(k)?lvl(k):0;g.saveT()}
const onegai=()=>{const s=T(),k=s.w;return !g.asonda()?'町をにぎやかにしてくれ！':tn>=1&&!s.i.length?'':kins().length&&kiku()?`${na(kins()[0])}を 置いておくれ`:man()>=1&&(kao>=200||!kiku())?'さいこうの町じゃ！':big(k)&&lvl(k)?`${na(k)}を大きくしてくれ`:`${na(k)}がほしいのう`};
/* 段と横の位置。横長の画面では、4段を2段に折りたたんで見せる */
const toP=(r,u)=>wide?[(r&1)*.5+u*.5,r>>1]:[u,r],PX=o=>{const[a,r]=toP(o[1],o[2]);return[Math.round(a*VW),Y[r]]};
const toR=(px,py)=>{let r=0,d=1e9;Y.forEach((y,i)=>{const q=Math.abs(py-y);if(q<d){d=q;r=i}});let u=clamp(px/VW,.03,.97);return wide?[r*2+(u>=.5?1:0),(u%.5)*2]:[r,u]};
/* 夜や夕方の色にした絵。明るい窓だけ、もとの色のまま */
const SP={},lit=(k,l)=>big(k)?A.tate[k+l].lit:MONO[k].lit||[];const spr=(k,l)=>{const q=MONO[k],fr=q&&q.f?(t/q.d|0)%q.f:0,n=k+l+'_'+TT.m+'_'+fr;return SP[n]||(SP[n]=(()=>{const i=fr?I['m_'+k+'_'+fr]:src(k,l),c=mk(i.width,i.height),y=c.getContext('2d');y.drawImage(i,0,0);if(M().iro==='#ffffff'||q&&q.kin)return c;y.globalCompositeOperation='multiply';y.fillStyle=M().iro;y.fillRect(0,0,c.width,c.height);y.globalCompositeOperation='destination-in';y.drawImage(i,0,0);y.globalCompositeOperation='source-over';for(const[a,b,w,h]of lit(k,l))y.drawImage(i,a,c.height+b,w,h,a,c.height+b,w,h);return c})())};
/* 離れているあいだに、建物の上へお金がたまる（8時間でいっぱい。1段につき3枚、1枚＝5万円） */
const tama=o=>{const[k,,,l]=o;if(!big(k)||an&&an.o===o)return 0;const q=TT.m+':'+k,u=TT.u[q],now=Date.now();if(!(u>0)||u>now){TT.u[q]=now;return 0}return Math.floor(Math.min(MAXH,now-u)/MAXH*3*l+1e-6)};
function fit(){const w=innerWidth,h=innerHeight,d=window.devicePixelRatio||1;wide=w>h;const k=Math.max(1,Math.round(Math.min(w/(wide?520:270),h/(wide?h<440?340:400:560))*d));dot=k/d;VW=Math.ceil(w/dot);VH=Math.ceil(h/dot);cv.width=VW;cv.height=VH;cv.style.width=VW*dot+'px';cv.style.height=VH*dot+'px';x.imageSmoothingEnabled=false;
 const lg=$('#logo'),lk=Math.max(1,Math.floor(Math.min(w*(wide?.24:.46)/197,h*.2/116)*d));lg.style.width=197*lk/d+'px';lg.style.height=116*lk/d+'px';$('#who').querySelectorAll('canvas').forEach(c=>{const z=h<440?1:dot;c.style.width=40*z+'px';c.style.height=38*z+'px'});
 rows=wide?2:4;boxx=h<440?-99:VW-44;const wh=$('#who').getBoundingClientRect();Q=Math.round(((wh.height?wh.bottom:h-150)-2)/dot);const yl=Q-(h<440?50:62),y0=wide?(h<440?88:120):Math.max(142,116*lk/d/dot+50),sp=Math.min(wide?112:104,(yl-y0)/(rows-1));Y=[...Array(rows)].map((_,r)=>Math.round(yl-(rows-1-r)*sp));
 /* うしろにならぶ小さな家や木 */ie=[];for(let r=0;r<rows;r++){const b=(r<rows-1?Y[r+1]:Y[r]+sp)-Y[r];for(let q=0;q<2;q++){if(q&&r===rows-1)continue;const yy=q?Math.round(Y[r]+Math.min(b*.52,46)):Y[r]-1;for(let p=8+rn(r*9+q)*14,n=0;p<VW-14;n++){const s=r*100+q*50+n,tr=!M().yoru||rn(s+7)<.16;if(tr&&rn(s+11)<(M().yoru?0:.45)){p+=24;continue}ie.push({x:Math.round(p),y:yy,k:tr?n%3:rn(s)*6|0,ki:tr,r,q,o:rn(s+3)});p+=tr?(M().yoru?17:30):27+rn(s+5)*9;/* 詰めこまない：ところどころ、あける */if(rn(s+17)<(M().yoru?.62:.4))p+=22+rn(s+19)*22}}}
 ie.map((_,i)=>i).sort((a,b)=>ie[a].o-ie[b].o).forEach((j,i)=>ie[j].o=(i+.5)/ie.length);
 kaku();if(!hi.length)for(let i=0;i<26;i++)hi.push({r:i%4,x:rn(i+50)*VW,d:i%2?1:-1,c:i%10,s:.16+rn(i+9)*.16,w:rn(i+80)*200|0,j:0});for(const p of hi){p.r=Math.min(p.r,rows-1);p.x=Math.min(p.x,VW-8)}}
/* 動かない景色：空・月・山・段々の石がき・海 */
function kaku(){still=mk(VW,VH);const s=still.getContext('2d'),m=M(),R=(a,b,w,h,c)=>{s.fillStyle=c;s.fillRect(Math.round(a),Math.round(b),Math.round(w),Math.round(h))},H=Y[0];
 if(m.sora){const n=m.sora.length-1;for(let y=0;y<H+40;y++){const u=y/(H+40)*n,i=Math.min(n-1,u|0),f=u-i;R(0,y,VW,1,m.sora[i]);for(let a=0;a<VW;a++)if(f>BAY[(y&3)*4+(a&3)])R(a,y,1,1,m.sora[i+1])}
  const a=wide?VW-120:VW*.72,b=H*.46;s.globalAlpha=.25;s.fillStyle='#fff6d0';for(const q of[30,24]){s.beginPath();s.arc(a,b,q,0,7);s.fill()}s.globalAlpha=1;for(let y=-17;y<=17;y++){const w=Math.sqrt(300-y*y)|0;R(a-w,b+y,w*2,1,'#fff4c8')}
  for(let i=0;i<5;i++){const a=rn(i+400)*VW,b=H*(.16+rn(i+410)*.6),w=26+rn(i+420)*34;s.globalAlpha=.75;R(a-w/2,b,w,4,'#ffffff');R(a-w/3,b-4,w*.6,4,'#ffffff');R(a-w/8,b-7,w*.3,3,'#ffffff')}s.globalAlpha=1}
 else{for(let a=0;a<VW;a+=8)s.drawImage(I.sky_n,0,0,8,320,a,0,8,H+30);const n=Math.min(2600,260+g.hoshi());for(let i=0;i<n;i++){const a=rn(i*5)*VW,k=rn(i*5+3),y=k<.5?H*(.7-.5*a/VW)+(rn(i*5+1)+rn(i*5+4)-1)*H*.3:rn(i*5+1)*H;if(y<0)continue;s.globalAlpha=(.2+.8*Math.pow(rn(i*5+2),4))*(1-Math.max(0,y/H-.5));s.fillStyle=k*7%1<.18?'#ffe2bd':k*7%1<.5?'#cfdcff':'#fff';s.fillRect(a|0,y|0,1,1)}s.globalAlpha=1;s.drawImage(I.tsuki,wide?Math.round(VW*.62):VW-58,Math.round(H*(wide?.12:.42)))}
 m.yama.forEach((c,i)=>{const h=[46,26][i],f=[.021,.034][i];for(let a=0;a<VW;a++)R(a,H-h-Math.sin(a*f+h)*11-Math.sin(a*f*2.7)*5,1,h+60,c)});
 const yk=m.furu==='yuki';for(let r=0;r<rows;r++){const y=Y[r],b=r<rows-1?Y[r+1]:Q-6,c=m.oka[r+4-rows];
  for(let a=0;a<VW;a+=2){const e=Math.min(a,VW-a),q=r?0:Math.max(0,18-e*.5);R(a,y+q,2,b-y+2,c)}
  for(let i=0;i<VW/3;i++){const a=rn(r*1e3+i)*VW,q=rn(r*1e3+i+400)*(b-y-20)+y+18;R(a,q,2+rn(i)*3,1,m.ten[i%2])}
  const[k0,k1,k2,k3]=m.yoru?['#a79fc4','#6d6896','#4a4f7c','#6f74a4']:['#f6e2c0','#c9a884','#a08a86','#c4aea2'];
  if(b-y>50){const q=y+Math.min((b-y)*.52,46);R(0,q,VW,2,k3);R(0,q+2,VW,5,k2)}
  /* 道と石がき */R(0,y-1,VW,4,yk?'#f2f6ff':k0);R(0,y+3,VW,1,k1);R(0,y+4,VW,12,k2);for(let j=0;j<3;j++)for(let a=-(j%2)*6;a<VW;a+=12){R(a,y+4+j*4,11,3,rn(r*77+j*31+a)<.4?k1:k2);R(a,y+4+j*4,11,1,k3)}
  /* 坂の石だん */if(r<rows-1){const u=VW*(r%2?.44:.56);for(let a=0,z=b-y;a<z;a+=4)R(u-6+Math.sin(a/z*3.1)*(r%2?9:-9),y+a,13,3,a%8?k3:k0)}}
 /* 岸と海 */const n=m.yoru;R(0,Q-6,VW,3,yk?'#f2f6ff':n?'#c9bedb':'#fff0d4');R(0,Q-3,VW,VH-Q+3,n?'#5b5f8e':'#b89a84');for(let a=0;a<VW;a+=16)R(a,Q-2,15,6,n?'#666b9c':'#cbb09a');R(0,Q+5,VW,2,n?'#2b2f5c':'#7c5f64');
 for(let y=Q+7;y<VH;y++){const f=(y-Q-7)/Math.max(1,VH-Q-7);R(0,y,VW,1,m.umi[f<.3?0:f<.65?1:2])}}
/* 町ごとに開くステージの名前 */
const HIRAKU={};for(const k in WORLDS)if(WORLDS[k].m)HIRAKU[WORLDS[k].m]=WORLDS[k].word;
const BAY=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5].map(v=>(v+.5)/16);
/* ---------- 画面の字：お金・町の名前・村長 ---------- */
function bar(){negai();const m=man();if(m>=.5&&!T().y){T().y=1;g.saveT();const n=HIRAKU[TT.m+1];if(n&&m<1&&TT.n<TT.m+2){kao=300;yo=60;iu(['「'+n+'」','への道が','ひらいた！'].map(q=>`<span style="display:inline-block">${q}</span>`).join(''),'つぎのプレイで走れる');[392,523,659,784,1047].forEach((q,i)=>tone('triangle',q,q,.4,.05,i*.07))}}const f=m>=1&&!kiku(),o=!!hold&&hold.nw;if(m>=1&&!T().x){T().x=1;TT.n=Math.max(TT.n,Math.min(MATI.length,TT.m+2));g.saveT();kao=600;iu('満足度 MAX！',TT.m<MATI.length-1?'次の町へ行けるようになった':'ぜんぶの町が にぎやかになった');for(let i=0;i<5;i++)hibana(VW*(.15+i*.18),Y[0]-20-(i%2)*36,26,['#ff8fa8','#ffd45c','#9ae0ff'][i%3],2.6);[523,659,784,1047,1319,1568].forEach((q,i)=>tone('triangle',q,q,.5,.05,i*.08))}
 /* 4分の1と4分の3で、村長からおこづかい */{const q=Math.min(3,m*4|0),s=T();if(q>(s.q||0)){s.q=q;if(q!==2&&m<1){const n=q===1?60:150;TT.h+=n;iu('村長から おこづかい',`＋${n}万円`);tobu(VW*.2,Q+20,q===1?8:16);[659,784,988].forEach((f,i)=>tone('triangle',f,f,.4,.05,i*.08))}g.saveT()}}
 const mf=m>=1&&kao<200&&kiku();$('#kane b').textContent=TT.h;$('#man em').style.transform=`scaleX(${mf?TT.f/KIN_MATSURI:m})`;$('#man small').textContent=mf?'お祭りまで':'満足度';$('#man').classList.toggle('max',m>=1);$('#man').classList.toggle('han',!T().y&&!!HIRAKU[TT.m+1]&&TT.n<TT.m+2);const s=onegai();$('#fuki').textContent=s;$('#fuki').hidden=!s;$('#tsugi').hidden=!f;$('#machi').hidden=TT.n<2;$('#mise').hidden=!g.asonda();$('#machi span').textContent=M().n;
 const w=T().w;$('#mise').classList.toggle('ima',g.asonda()&&(!!kins().length||!!w&&kiku()&&TT.h>=neda(w)));document.body.classList.toggle('oku',o);if(o){const n=T().s[hold.k];$('#oke').textContent='ここに置く';$('#yame').textContent=hold.c?'おわる':'やめる'}}
const iu=(a,b='')=>{const w=$('#hs');w.innerHTML=`<b>${a}</b>${b?`<small>${b}</small>`:''}`;w.className='';void w.offsetWidth;w.className='on';say=120};
const hibana=(a,b,n,c,v=2)=>{for(let i=0;i<n;i++){const q=i/n*6.283+Math.random()*.2,z=v*(.5+Math.random()*.7);ps.push({x:a,y:b,vx:Math.cos(q)*z,vy:Math.sin(q)*z-.6,l:26+Math.random()*22,c,g:.05})}},suna=(a,b,w)=>{for(let i=0;i<10;i++)ps.push({x:a+(Math.random()-.5)*w,y:b,vx:(Math.random()-.5)*1.6,vy:-Math.random()*.9,l:16+Math.random()*10,c:'#e8dcc8',g:.03})};
/* お金は右上へ、よろこびのハートは村長の所へ飛ぶ */
const mid=e=>{const r=$(e).getBoundingClientRect();return[(r.left+r.width*.4)/dot,(r.top+r.height/2)/dot]};
const tobu=(a,b,n,h=0)=>{const q=mid(h?'#man':'#kane');for(let i=0;i<n;i++)ob.push({x:a+(Math.random()-.5)*26,y:b-Math.random()*14,t:-i*3-1,h,s:sk++%12,cx:a+(Math.random()-.5)*90,cy:b-40-Math.random()*50,q})};
function atumeru(o){const n=tama(o);if(!n)return false;const[a,b]=PX(o);TT.u[TT.m+':'+o[0]]=Date.now();tobu(a,b-src(o[0],o[3]).height,n);kaz.set(o,14);TT.h+=n*5;g.saveT();return true}
/* 1つ置いた・大きくなったあとの、みんなのよろこび */
function yokatta(o,w0,m0){const[a,b]=PX(o),k=o[0],h=src(k,o[3]).height,w=w0===k;tobu(a,b-h*.6,w?12:3+Math.min(6,neda(k)/40|0),1);if(w){const mx=m0>=1&&kiku();T().g++;T().w='';kao=260;yo=60;hibana(a,b-h*.6,30,'#ff8fa8',3);iu('村長 大よろこび！');[659,784,988,1319].forEach((f,i)=>tone('triangle',f,f,.4,.05,.12+i*.07));if(mx&&++TT.f>=KIN_MATSURI){TT.f=0;matsuri()}}else kao=Math.max(kao,90);hi.forEach(p=>{if(!p.j&&Math.abs(p.x-a)<90)p.j=20+Math.random()*24|0});atsumare(o,big(k)?10:6);g.machi();g.saveT();bar()}
/* 満足度MAXのあとは、お願い4つでお祭り。花火が上がりつづけ、町じゅうがとびはねて、金の物をもらえる */
function matsuri(){const k=g.morau();iu('町のお祭り！',na(k)+'を もらった');say=260;kao=700;yo=200;for(let i=0;i<44;i++)hana.push([6+i*8,VW*(.08+.84*((i*.618)%1)),Math.max(30,Y[0]-20-(i*37%5)*24),['#ff8fa8','#ffd45c','#9ae0ff','#b7f0a0'][i%4]]);hi.forEach((p,i)=>{p.j=300+i*3;p.w=p.j});/* 紙ふぶき */for(let i=0;i<260;i++)ps.push({x:Math.random()*VW,y:-10-Math.random()*VH*1.1,vx:(Math.random()-.5)*.7,vy:1.3+Math.random()*1.1,l:330+Math.random()*60,c:['#ff6f91','#ffd45c','#5ab0e0','#ffffff','#7cc27a'][i%5],g:0,s:3});[523,659,784,1047,784,1047,1319,1568].forEach((f,i)=>tone('triangle',f,f,.5,.05,i*.1))}
/* ---------- お店 ---------- */
function mise(op){hold=null;const w=T().w,W=w&&kiku(),K=kins(),fu=k=>big(k)?0:MONO[k].t?1:2;if(op&&K.length)tab=2;else if(op&&W)tab=fu(w);/* この町ではじめて買える物を先に */const l=(tab?aru().filter(k=>fu(k)===tab).sort((a,b)=>(MONO[b].m||0)-(MONO[a].m||0)):ALL).slice();if(W&&l.includes(w)){l.splice(l.indexOf(w),1);l.unshift(w)}if(tab===2)l.unshift(...K);$('#tana').innerHTML=l.map(k=>{const s=T().s[k]||0,m=big(k)&&lvl(k)>2,p=neda(k),no=!s&&!m&&TT.h<p;return `<button data-k="${k}" class="${k===w&&W?'ho':MONO[k]&&MONO[k].kin?'kin':''}${no?' no':''}"${m?' disabled':''}><span><canvas></canvas></span><b>${na(k)}</b><small>${m?'かんせい':s?'持っている':(big(k)&&lvl(k)?'大きく ':'')+p+'万円'}</small></button>`}).join('');
 $('#ten').classList.add('on');document.body.classList.add('misu');$('#ten .kane b').textContent=TT.h;document.querySelectorAll('#ten .tab button').forEach((b,i)=>b.setAttribute('aria-pressed',i===tab));$('#tana').scrollTop=0;
 $('#tana').querySelectorAll('button').forEach(b=>{const k=b.dataset.k,i=src(k,Math.min(3,lvl(k)+1)),c=b.querySelector('canvas');c.width=i.width;c.height=i.height;const f=Math.min(3,112/i.height,(b.clientWidth-14)/i.width);c.style.width=i.width*f+'px';c.style.height=i.height*f+'px';c.getContext('2d').drawImage(i,0,0);
  b.onclick=()=>{if(!(T().s[k]>0)&&TT.h<neda(k)){tone('triangle',330,262,.1,.05);b.animate([{transform:'translateX(-5px)'},{transform:'translateX(5px)'},{transform:'none'}],{duration:160});return}toji();if(big(k)&&lvl(k)){okii(find(k));return}motsu(k)}})}
const toji=()=>{$('#ten').classList.remove('on');document.body.classList.remove('misu')};
/* 買った物を手に持つ。町をさわった所へ動き、「ここに置く」で決まる */
function motsu(k){const[a,b]=aki(k);hold={k,l:1,x:a,y:b,r:0,nw:1,c:0};snap();bar();tone('triangle',523,784,.12,.05)}
/* あいている所をさがす（手前の段から） */
function aki(k){const w=src(k,1).width,B=T().i.map(o=>{const[a,b]=PX(o),i=src(o[0],o[3]);return[a,b,i.width]});let be=[VW/2,Y[rows-1]],s=1e9;for(let r=rows-1;r>=0;r--)for(let a=w/2+6;a<VW-w/2-4;a+=8){let q=(rows-1-r)*4;for(const[c,b,v]of B)if(b===Y[r])q+=Math.max(0,(v+w)/2+3-Math.abs(a-c));if(q<s-.01){s=q;be=[a,Y[r]]}}return be}
const snap=()=>{const[r,u]=toR(hold.x,hold.y+(hold.nw?0:14)),w=src(hold.k,hold.l).width/2/VW*(wide?2:1),v=clamp(u,Math.min(.5,wide&&(r&1)?.03:w*.8),Math.max(.5,wide&&!(r&1)?.97:1-w*.8));let q=r;/* 背の高い物は、上のボタンにかくれない段まで下げる */const n=src(hold.k,hold.l).height;while(q<4-(wide?2:1)&&!big(hold.k)&&PX([0,q,v])[1]-n<56)q+=wide?2:1;hold.r=q;hold.u=v};
function oku(){if(!hold||!hold.nw)return;const h=hold,k=h.k,s=T().s,p=neda(k),w0=T().w,m0=man();if(s[k]>0){if(!--s[k])delete s[k]}else if(TT.h>=p)TT.h-=p;else return;const o=[k,h.r,h.u,1];T().i.push(o);const[a,b]=PX(o);
 if(big(k)){hold=null;TT.z=k;TT.u[TT.m+':'+k]=Date.now();an={o,t:0,old:0,w0,m0};g.saveT();bar();tone('triangle',659,988,.16,.06);return}
 kaz.set(o,29);yokatta(o,w0,m0);
 if(MONO[k].kin){iu(na(k));hibana(a,b-src(k,1).height*.6,40,'#ffd45c',3.4);[784,988,1175,1568].forEach((f,i)=>tone('triangle',f,f,.5,.05,i*.07))}if(T().i.length<90&&(s[k]>0||TT.h>=p&&!MONO[k].kin)&&w0!==k){const v=hold.x+src(k,1).width+6;hold.x=v>VW-10?src(k,1).width/2+4:v;hold.c=1;snap()}else hold=null;bar()}
function okii(o){const p=neda(o[0]);if(TT.h<p||o[3]>2)return;const w0=T().w,m0=man();TT.h-=p;TT.z=o[0];an={o,t:0,old:o[3],w0,m0};o[3]++;g.saveT();bar();tone('triangle',659,988,.16,.06)}
/* ドスンと着地：砂けむり、星、ゆれ */
function dosun(o){const[a,b]=PX(o),w=src(o[0],1).width;for(let i=0;i<3;i++)suna(a+(i-1)*w*.3,b,w);for(const s of[-1,1])for(let i=0;i<9;i++)ps.push({x:a+s*w*.45,y:b-1,vx:s*(1+Math.random()*2.4),vy:-Math.random()*1.1,l:18+Math.random()*12,c:i%3?'#e8dcc8':'#fff',g:.04});hibana(a,b-src(o[0],1).height*.6,16,'#ffe08a',2.6);yure(4);tone('sine',150,45,.2,.14);tone('triangle',784,1175,.16,.05,.05)}
const yure=n=>cv.animate([0,n,-n*.7,n*.4,0].map(y=>({transform:`translateY(${y}px)`})),{duration:240});
/* 町の人が、できた物のまわりへ走って集まって、とびはねる */
function atsumare(o,n){const[a,b]=PX(o),r=toP(o[1],o[2])[1],w=src(o[0],o[3]).width/2,m=jin();let c=0;hi.slice(0,m).sort((p,q)=>(p.r!==r)-(q.r!==r)||Math.abs(p.x-a)-Math.abs(q.x-a)).slice(0,n).forEach(p=>{const s=c++%2?1:-1;if(p.r!==r){p.r=r;p.x=s<0?-8:VW+8}p.w=0;p.g=clamp(a+s*(w*.5+6+(c>>1)*10),8,VW-8)})}
function dekita(){const{o,w0,m0}=an,[a,b]=PX(o),k=o[0];an=null;kaz.set(o,20);for(let i=0;i<6;i++)hana.push([8+i*11,VW*(.14+.72*((i*.62)%1)),Math.max(40,Y[0]-30-(i%3)*34),['#ff8fa8','#ffd45c','#9ae0ff'][i%3]]);cv.animate([{transform:'scale(1)'},{transform:'scale(1.07)',offset:.25},{transform:'scale(1)'}].map(f=>({...f,transformOrigin:`${a*dot}px ${b*dot}px`})),{duration:420,easing:'ease-out'});hibana(a,b-30,40,'#ffd27a',3.6);hibana(a,b-30,24,'#fff',2.2);[523,659,784,1047,1319].forEach((f,i)=>tone('triangle',f,f,.5,.05,i*.06));tone('sine',120,50,.3,.1);yokatta(o,w0,m0);if(w0!==k&&!(man()>=1&&m0<1))iu(na(k),TATE[k][1][o[3]-1])}
/* ---------- さわる ---------- */
const pos=e=>[e.clientX/dot,e.clientY/dot];
const at=(a,b)=>{let f=null,s=1e9;for(const o of T().i){const[c,d]=PX(o),i=src(o[0],o[3]),w=Math.max(16,i.width/2+3);if(Math.abs(a-c)<w&&b<d+9&&b>d-Math.max(30,i.height)-5){const q=(d<b-12?1e3:0)-d+Math.abs(a-c)*.4+(big(o[0])||MONO[o[0]].t?18:0);if(q<s){s=q;f=o}}}return f};
let ptr=null;const o0=$('#o0');
o0.addEventListener('pointerdown',e=>{if(!g.menu()||an||tn||document.body.classList.contains('misu')||e.target.closest('button'))return;const[a,b]=pos(e);ptr={id:e.pointerId,a,b,o:hold?null:at(a,b),mv:0,dx:hold?hold.x-a:0,dy:hold?hold.y-b:0};if(hold&&hold.nw){const n=src(hold.k,1);if(Math.abs(ptr.dx)>n.width/2+14||b>hold.y+14||b<hold.y-n.height-20){ptr.dx=0;ptr.dy=0;hold.x=a;hold.y=b;snap()}}try{o0.setPointerCapture(e.pointerId)}catch(_){}});
o0.addEventListener('pointermove',e=>{if(!ptr||ptr.id!==e.pointerId)return;const[a,b]=pos(e);if(Math.hypot(a-ptr.a,b-ptr.b)>6)ptr.mv=1;if(!ptr.mv)return;if(hold&&hold.nw){hold.x=a+ptr.dx;hold.y=b+ptr.dy;const r=hold.r;snap();if(r!==hold.r)tone('triangle',440,520,.05,.03);return}
 if(ptr.fuku||ptr.o&&tama(ptr.o)){ptr.fuku=1;const o=at(a,b);if(o)atumeru(o);return}if(ptr.o){if(!hold){const[c,d]=PX(ptr.o);ptr.dx=c-ptr.a;ptr.dy=d-ptr.b;hold={k:ptr.o[0],l:ptr.o[3],o:ptr.o};document.body.classList.add('ugoku');tone('triangle',523,700,.07,.04)}hold.x=a+ptr.dx;hold.y=b+ptr.dy;hold.s=e.clientY>$('.mati').getBoundingClientRect().top;snap()}});
const up=e=>{if(!ptr||ptr.id!==e.pointerId)return;const q=ptr;ptr=null;const ok=e.type==='pointerup';document.body.classList.remove('ugoku');
 if(hold&&hold.o){const h=hold;hold=null;if(ok){if(h.s){const s=T();s.i=s.i.filter(o=>o!==h.o);if(big(h.k)){s.i.push(h.o);iu('建物は しまえない')}else{s.s[h.k]=(s.s[h.k]||0)+1;tone('triangle',523,330,.14,.05);iu('しまった','お店の「持っている」から出せる')}}else{h.o[1]=h.r;h.o[2]=h.u;const[a,b]=PX(h.o);kaz.set(h.o,16);suna(a,b,src(h.k,h.l).width);tone('sine',150,60,.12,.09)}g.machi();g.saveT();bar()}return}
 if(!ok||q.mv||hold||!q.o)return;const o=q.o,[a,b]=PX(o);if(!atumeru(o)){kaz.set(o,16);tone('triangle',523,784,.12,.05);hi.forEach(p=>{if(Math.abs(p.x-a)<60&&Math.abs(Y[p.r]-b)<4)p.j=20})}else bar()};
['pointerup','pointercancel','lostpointercapture'].forEach(n=>o0.addEventListener(n,up));
$('#mise').onclick=()=>{if(!an&&!tn){mise(1);tone('triangle',660,880,.09,.05)}};$('#ten .x').onclick=toji;$('#ten').onclick=e=>{if(e.target.id==='ten')toji()};
document.querySelectorAll('#ten .tab button').forEach((b,i)=>b.onclick=()=>{tab=i;mise();tone('triangle',600,700,.05,.04)});
$('#oke').onclick=oku;$('#yame').onclick=()=>{hold=null;bar();tone('triangle',523,392,.09,.04)};$('#son').onclick=()=>{yo=40;kao=Math.max(kao,60);tone('triangle',420,560,.1,.05)};
/* 町をうつる：幕が下りて、次の町で上がる */
function utsuru(n){if(tn||an||n===TT.m||!(n>=0&&n<TT.n))return;hold=null;tn=1;tn_=n;tone('sine',300,900,.5,.05)}let tn_=0;
$('#tsugi').onclick=()=>utsuru(TT.m+1);$('#machi').onclick=()=>utsuru((TT.m+1)%TT.n);
/* ---------- 毎コマ ---------- */
let hana=[];
function step(){t++;hana=hana.filter(h=>{if(--h[0]>0)return true;hibana(h[1],h[2],34,h[3],3);hibana(h[1],h[2],14,'#fff',1.5);tone('sine',90,50,.16,.05);return false});for(const[o,v]of kaz)if(v===21)dosun(o);if(say&&!--say)$('#hs').className='off';if(kao&&--kao===199&&man()>=1)bar();if(yo)yo--;ps.forEach(p=>{p.x+=p.vx;p.y+=p.vy;p.vy+=p.g;p.l--});ps=ps.filter(p=>p.l>0);for(const[k,v]of kaz)v>1?kaz.set(k,v-1):kaz.delete(k);
 let c=0;ob=ob.filter(o=>{o.t++;if(o.t>=30){const f=523*Math.pow(2,o.s/12);tone('triangle',f,f,.09,.03);c=1;return false}return true});if(c)$('#kane').classList.add('pyo');else if(t%12===0)$('#kane').classList.remove('pyo');
 if(an){an.t++;const[a,b]=PX(an.o);if(an.t%9===4&&an.t<44){tone('square',190,80,.05,.05);tone('triangle',900,500,.04,.03);hibana(a+(an.t%2?26:-26),b-14-an.t*.6,7,'#e0c8a0',1.3)}if(an.t>=46)dekita()}
 if(tn){tn++;if(tn===24){TT.m=tn_;g.machi();g.saveT();ob=[];ps=[];fu=[];hana=[];fit();bar()}if(tn===34){iu(M().n,T().i.length?'':'新しい町おこしの はじまり');[523,784,1047].forEach((f,i)=>tone('triangle',f,f,.5,.05,i*.09))}if(tn>=48)tn=0}
 const fr=M().furu;if(fr){if(fu.length<(wide?70:46))fu.push({x:Math.random()*VW*1.2,y:-4,s:.25+Math.random()*.5,p:Math.random()*6,c:Math.random()});for(const p of fu){p.y+=p.s*(fr==='yuki'?1:.8);p.x+=Math.sin(t*.02+p.p)*.3-(fr==='yuki'?.05:.25)}fu=fu.filter(p=>p.y<Q+4&&p.x>-6)}
 const n=jin();hi.forEach((p,i)=>{if(p.j)p.j--;if(i>=n)return;if(p.g!==undefined){const d=p.g-p.x;p.d=d<0?-1:1;if(Math.abs(d)<2.6){p.x=p.g;p.g=undefined;p.j=40+Math.random()*50|0;p.w=p.j}else p.x+=p.d*2.4;return}if(p.w>0){p.w--;return}p.x+=p.d*p.s;if(p.x<8||p.x>VW-8){p.d*=-1;p.x=clamp(p.x,8,VW-8);if(Math.random()<.5)p.r=Math.random()*rows|0}if(Math.random()<.002)p.w=60+Math.random()*160;if(Math.random()<.001)p.d*=-1})}
/* 暖かい明かり。重なっても白く飛ばないように弱くしてある */
const HOT=g.orb(230,170,[120,66,18],1.2),AKA=g.orb(60,60,[96,60,20],1);
const P=(a,b,w,h,c)=>{x.fillStyle=c;x.fillRect(Math.round(a),Math.round(b),w,h)};
const hikari=(i,a,b,v)=>{x.globalCompositeOperation='lighter';x.globalAlpha=v;x.drawImage(i,Math.round(a-i.width/2),Math.round(b-i.height/2));x.globalAlpha=1;x.globalCompositeOperation='source-over'};
const COIN=(a,b,q=0)=>x.drawImage(I.orb,((t+q>>3)&1)*9,0,9,9,Math.round(a-4),Math.round(b-4),9,9),HART=(a,b)=>{P(a-3,b-2,3,3,'#ff6f91');P(a+1,b-2,3,3,'#ff6f91');P(a-3,b,7,2,'#ff6f91');P(a-2,b+2,5,1,'#ff6f91');P(a-1,b+3,3,1,'#ff6f91');P(a-2,b-1,1,1,'#fff')};
function mono(k,l,a,b,al=1,z=0){const i=spr(k,l),w=Math.round(i.width*(1-z*.7)),h=Math.round(i.height*(1+z));x.globalAlpha=al;x.drawImage(i,Math.round(a-w/2),Math.round(b-h),w,h);x.globalAlpha=1}
function hitotsu(o){const[k,,,l]=o,[a,b]=PX(o);if(hold&&hold.o===o)return;if(an&&an.o===o){const u=an.t/46;if(an.old)mono(k,an.old,a+(an.t%4<2?1:-1),b);x.drawImage(I.kouji,a-33,b-33);for(let j=0;j<4;j++)P(a-44+j*29,b-20-u*56,2,20+u*56,'#c9a06a');for(let j=0;j<=u*3;j++)P(a-46,b-20-j*20,92,2,'#e0bb84');return}
 const i=src(k,l),v=kaz.get(o),z=!v?0:v>20?.14:Math.sin(v/20*9.42)*-.22*v/20,ue=v>20?((v-20)/9)**2*80:0;if(M().yoru){if(big(k))hikari(HOT,a,b-Math.min(50,i.height*.4),.5);else if(MONO[k].hi)hikari(AKA,a,b+MONO[k].hi,1)}mono(k,l,a,b-ue,1,z);if(MONO[k]&&MONO[k].kin){const q=(t+a*3)%80,c=a+((a*7+(t+a*3)/80|0)*13%17/17-.5)*i.width*.7,d=b-i.height*(.35+((t+a*3)/80|0)*7%5/9);if(q<14){const s=q<4||q>9?1:2;P(c-s,d,s*2+1,1,'#fff');P(c,d-s,1,s*2+1,'#fff')}}const m=tama(o);for(let j=0;j<m;j++){const c=a+(j-(m-1)/2)*Math.min(14,96/m),d=Math.max(14,b-i.height-9)+Math.sin(t*.07+j*1.1)*3-(j%2)*5;hikari(AKA,c,d,.8);COIN(c,d,j*3)}}
function draw(){const ma=man(),n=jin(),yr=M().yoru;x.globalCompositeOperation='source-over';x.globalAlpha=1;x.drawImage(still,0,0);
 if(yr)for(let i=0;i<9;i++){const a=rn(i+300)*VW,b=rn(i+320)*Y[0]*.7,q=Math.sin(t*.03+i*2.1);if(q>.55){x.globalAlpha=(q-.55)*2;P(a-1,b,3,1,'#fff');P(a,b-1,1,3,'#fff')}}x.globalAlpha=1;
 const O=T().i.slice().sort((a,b)=>(big(b[0])||MONO[b[0]].t||0)-(big(a[0])||MONO[a[0]].t||0)),kd=M().ki||'',ien=I[M().ie||'ie6'],ieh=ien.height/2;
 /* 置いた物に重なる家や木は、かくす */const N=O.map(o=>{const[a]=PX(o),i=src(o[0],o[3]);return[toP(o[1],o[2])[1],a,i.width/2+11,i.height]});if(hold){const q=toP(hold.r,hold.u),i=src(hold.k,hold.l);N.push([q[1],q[0]*VW,i.width/2+11,i.height])}
 for(let r=0;r<rows;r++){for(const h of ie)if((h.r===r&&!h.q||h.r===r-1&&h.q)&&!N.some(n=>Math.abs(h.x-n[1])<n[2]&&(n[0]===h.r||h.q&&n[0]===h.r+1&&n[3]>44))){if(!h.ki){const l=h.o<ma;x.drawImage(ien,h.k*34,l?ieh:0,34,ieh,h.x-17,h.y-ieh+1,34,ieh);if(l)hikari(AKA,h.x,h.y-10,.5);}else if(kd){if(h.o<.35+ma*.65)mono(kd,1,h.x,h.y,h.q?.8:1)}else x.drawImage(I.ki,h.k*30,0,30,34,h.x-15,h.y-33,30,34)}
  if(hold){const q=toP(hold.r,hold.u);if(q[1]===r){x.globalAlpha=.5+.2*Math.sin(t*.15);P(0,Y[r]-1,VW,3,'#ffe08a');x.globalAlpha=1}}
  const R=O.filter(o=>toP(o[1],o[2])[1]===r),hito=()=>{hi.forEach((p,i)=>{if(i<n&&p.r===r){const y=Y[r]-(p.j?Math.abs(Math.sin(p.j*.24))*8:0),f=p.w>0&&!p.j?1:(t*p.s*.55|0)%4;x.save();x.translate(Math.round(p.x),Math.round(y));x.scale(p.d,1);x.drawImage(I.hito,f*14,p.c*21,14,21,-7,-20,14,21);x.restore()}});
   const v=find('inu');if(v&&toP(v[1],v[2])[1]===r&&!(an&&an.o===v)&&!(hold&&hold.o===v))for(let i=0;i<v[3];i++){const u=t*.011+i*2.1,a=PX(v)[0]+Math.sin(u)*34,f=Math.cos(u)>0?1:-1;x.save();x.translate(Math.round(a),Y[r]);x.scale(f,1);x.drawImage(I.inu,(t>>3)%4*28,i*20,28,20,-14,-19,28,20);x.restore()}};
  let d=0;for(const o of R){if(!d&&!big(o[0])&&!MONO[o[0]].t){d=1;hito()}hitotsu(o)}if(!d)hito();
  if(hold){const q=toP(hold.r,hold.u);if(q[1]===r&&!hold.s){const a=q[0]*VW,i=src(hold.k,hold.l),y=Y[r]-4-Math.abs(Math.sin(t*.08))*4;x.globalAlpha=.35;P(a-i.width/2,Y[r]-1,i.width,3,'#1a1030');x.globalAlpha=1;if(yr)hikari(HOT,a,Y[r]-i.height/2,.5);mono(hold.k,hold.l,a,y)}}
  for(let i=0;i<Math.min(60,TT.m?0:g.hana());i++)if(i%rows===rows-1-r){const a=(rn(i+700)*VW)|0,c=['#ff8fa8','#ffd45c','#fff','#c9adff','#ffa86a'][i%5],y=Y[r]+5+i%3;P(a-1,y,3,1,c);P(a,y-1,1,3,c);P(a,y+2,1,2,'#6fb06a')}}
 /* 岸の船と箱 */{const a=(t*.05)%(VW+90)-45;x.drawImage(I.fune,Math.round(a),Q+10+Math.round(Math.sin(t*.03)));x.drawImage(I.goal,boxx-36,Q-60);if(yr)hikari(HOT,boxx,Q-30,.6+.1*Math.sin(t*.06))}
 /* 海の映りこみ */for(let y=Q+7;y<VH;y++){const s=Q-3-Math.round((y-Q-7)*1.5);if(s<0)break;x.globalAlpha=.34*(1-(y-Q-7)/(VH-Q-7)*.6);x.drawImage(cv,0,s,VW,1,Math.round(Math.sin(y*.7+t*.05)*(1+(y-Q)*.03)),y,VW,1)}x.globalAlpha=1;
 for(const p of fu)M().furu==='yuki'?P(p.x,p.y,p.c<.4?2:1,p.c<.4?2:1,'#ffffff'):P(p.x,p.y,2+(Math.sin(t*.1+p.p)>0?1:0),2,M().furu==='momiji'?p.c<.5?'#ff9a3c':'#d8452c':p.c<.5?'#ffc4d6':'#ff9dbb');
 if(hold&&hold.s){x.globalAlpha=.6;mono(hold.k,hold.l,hold.x,Math.min(VH-10,hold.y),.6);x.globalAlpha=1}
 for(const p of ps){x.globalAlpha=Math.min(1,p.l/12);P(p.x,p.y,p.s||2,p.s?1+(p.l>>3&1)*2:2,p.c)}x.globalAlpha=1;
 for(const o of ob)if(o.t>0){const u=o.t/30,e=u*u*(3-2*u),a=(1-e)*(1-e)*o.x+2*e*(1-e)*o.cx+e*e*o.q[0],b=(1-e)*(1-e)*o.y+2*e*(1-e)*o.cy+e*e*o.q[1];if(o.h)HART(Math.round(a),Math.round(b));else COIN(a,b)}
 if(tn){const u=tn<24?tn/22:(48-tn)/22;P(0,0,VW,Math.ceil(VH*clamp(u,0,1)),'#0b1130')}
 const f=kao>=200||T().x&&man()>=1?2:kao?1:0,s=$('#son canvas').getContext('2d');s.clearRect(0,0,34,44);s.drawImage(I.sonchou,f*34,0,34,40,0,4-(yo?Math.round(Math.abs(Math.sin(yo*.3))*4):0),34,40)}
/* 走る道の後ろに見える、この町の景色：[空, 遠くの山, 坂の家なみ]。明かりは満足度でふえる */
const OB={};function obi(){const m=M(),v=Math.round(man()*8),key=TT.m+'_'+v;if(OB.k===key)return OB.v;const F=(c,a,b,w,h,q)=>{c.fillStyle=q;c.fillRect(Math.round(a),Math.round(b),w,h)},s=mk(8,320),y=s.getContext('2d');
 if(m.sora){const n=m.sora.length-1;for(let q=0;q<320;q++){const u=q/320*n,i=Math.min(n-1,u|0);for(let a=0;a<8;a++)F(y,a,q,1,1,m.sora[u-i>BAY[(q&3)*4+(a&3)]?i+1:i])}}else y.drawImage(I.sky_n,0,0,8,320,0,0,8,320);
 const a=mk(512,130),p=a.getContext('2d'),W=6.2832/512;for(let c=0;c<512;c++){F(p,c,44-Math.sin(c*W*2)*20-Math.sin(c*W*5+1)*9,1,130,m.yama[0]);F(p,c,70-Math.sin(c*W*3+2)*13-Math.sin(c*W*7)*5,1,130,m.yama[1])}
 const n=mk(704,132),r=n.getContext('2d'),kd=M().ki||'',ien=I[M().ie||'ie6'],ieh=ien.height/2;for(let l=0;l<2;l++){const g0=l?92:48;for(let c=0;c<704;c++){const e=l?0:Math.round(Math.sin(c/704*6.2832*3)*4);F(r,c,g0+e,1,132,m.oka[l+1]);F(r,c,g0+e,1,2,m.yoru?'#a79fc4':'#f6e2c0')}for(let i=0;i<90;i++)F(r,rn(i+l*200)*704,g0+10+rn(i+900)*34,2+i%3,1,m.ten[i%2]);
  for(let x=20,i=0;x<684;i++){const q=rn(i+l*70+30),yy=g0+(l?0:Math.round(Math.sin(x/704*6.2832*3)*4))+1;if(kd){if(q<.75){const z=spr(kd,1);r.drawImage(z,Math.round(x-z.width/2),yy-z.height+2)}x+=34+q*24}else if(q<.16){r.drawImage(I.ki,i%3*30,0,30,34,Math.round(x-15),yy-32,30,34);x+=20}else{r.drawImage(ien,(q*97|0)%6*34,rn(i+l*70+5)<.12+man()*.88?ieh:0,34,ieh,Math.round(x-17),yy-ieh+2,34,ieh);x+=30+q*12}}}
 OB.k=key;return OB.v=[s,a,n]}
return{obi,fit,step,draw,bar,iu,mise,motsu,oku,utsuru,okii,find,man,toji,
 /* ホームを開く。gain＝いま走ってもらったお金（箱から飛んでいく） */
 open(gain=0){hold=null;an=null;ptr=null;ps=[];ob=[];hana=[];tn=0;kaz.clear();toji();fit();bar();if(gain)tobu(boxx>0?boxx:VW/2,Q-40,Math.min(26,Math.ceil(gain/8)))},
 st:()=>({VW,VH,dot,Q,Y,an:an&&an.o[0],hold:hold&&{...hold,o:!!hold.o},jin:jin(),man:man(),tama:T().i.map(tama),tn,ie:ie.length,ob:ob.length,pos:T().i.map(o=>{const[a,b]=PX(o);return[o[0],a*dot,(b-6)*dot]})})}};
