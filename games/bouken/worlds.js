/* アイデア大冒険：ことばの世界。1つの世界＝1つのことばと、その世界だけの足場の決まり。
   x は1ドット、y は地面が0で上がマイナス。町（色のない道）から続けて始まり、分かれ道の紙は x=215 と 290 にある。
   E＝描く道具（game.js の kit）。世界に要るもの：word, end, land, cps, init(), step(pl,E), plats(), back/draw/lights/emit(E) */
const WORLDS={};
/* ================= 真夜中のコンビニ：光が当たっている間だけ足場がある ================= */
WORLDS.conv=(()=>{const SX=690,L0=456,HANG=584,VX=897,W={word:'真夜中のコンビニ',rule:'光の中だけ、足場がある',end:1850,land:[[-900,470],[640,1010],[1670,2900]],water:[[470,640],[1010,1670]],cps:[436,700,940],dayAt:1690,amb:[54,60,112],wet:1};
 const TR=[[506,-12],[558,-26],[610,-14],...[-8,-20,-32,-20,-34,-44,-30,-16,-30,-18,-6].map((y,i)=>[1048+58*i,y])].map(([x,y],i)=>({x,y,w:38,i,on:0,a:0,b:0}));let tk,door;
 /* またたく明かり：2.4秒つく → 0.7秒ちらつく → 0.9秒消える */
 const blink=t=>{const c=t%236;return c<144?1:c<184?(Math.floor(c/5)%2?.35:1):0};
 W.init=()=>{W.back0();TR.forEach(p=>p.on=p.a=p.b=0);door=0};W.back0=()=>{tk={x:1032,v:0,go:0,w:0}};W.plats=()=>TR;W.info=()=>({truck:tk.x});
 W.step=(pl,E)=>{const t=E.t;for(const p of TR){const on=p.i===0||(p.i<3?t%236<184:p.x>tk.x-116&&p.x<tk.x+116)?1:0;if(on&&!p.on&&Math.abs(p.x-pl.x)<150){p.b=1;E.tone('sine',760+p.i*22,900+p.i*22,.09,.025)}p.on=on;p.a+=(on-p.a)*.3;p.b*=.86}
  if(tk.go){tk.w++;if(tk.w>46){tk.v=tk.x>1690?2.4:Math.min(1.28,tk.v+.03);tk.x+=tk.v}}else if(pl.x>952){tk.go=1;E.tone('square',392,392,.12,.03);E.tone('square',392,392,.22,.03,.2)}
  const near=Math.abs(pl.x-(SX+103))<46?1:0;if(near&&door<.02)[659,523,587,784].forEach((f,i)=>E.tone('triangle',f,f,.34,.045,i*.17));door+=(near-door)*.14};
 W.back=E=>{E.sky('sky_n',1);E.stars();E.city('n',1);E.wire(1)};
 W.draw=E=>{const{b,I,X,G,t}=E;for(const[a,e]of W.water)E.clip(b,a,e,()=>{E.tile(b,I.far_bank,E.c,G-18);E.tile(b,I.rail,E.c,G-18)});
  if(X(tk.x)>-20&&X(tk.x)-112<E.VW){const x=X(tk.x)-110;b.drawImage(I.truck,x,G-64+(tk.v&&t%14<7?0:1));const w=Math.floor(tk.x/5)%4;for(const wx of[14,82])b.drawImage(I.wheel,w*18,0,18,18,x+wx,G-22,18,18)}
  E.put('bush',300,-26);E.put('bush',1700,-26);E.put('bush',1880,-26);E.put('store',SX,-104);const d=X(SX+88),k=Math.round(door*13);b.drawImage(I.door,d-k,G-64);b.drawImage(I.door,d+15+k,G-64);
  E.put('bins',SX+150,-24);E.put('vend',VX,-52);E.put('lamp',L0-26,-118);E.put('lamp',1746,-118);b.fillStyle='#3a3944';b.fillRect(X(HANG),0,1,Math.max(0,G-122));E.put('hang',HANG-13,-122)};
 W.platDraw=(E,p)=>{E.b.globalAlpha=Math.max(.13,p.a);E.b.drawImage(E.I[p.i%2?'tray_b':'tray_a'],E.X(p.x)-19,E.G+p.y-Math.round(p.b*3));E.b.globalAlpha=1};
 W.lights=(E,Li)=>{const L=E.LT,bl=blink(E.t);Li(L.lamp,L0-56,-108,1);Li(L.hang,HANG-58,-111,bl);Li(L.store,SX-48,-92,1);Li(L.vend,VX-34,-76,.8);Li(L.lamp,1716,-108,1);if(tk.x<1900){Li(L.head,tk.x-4,-88,tk.go&&tk.w<10&&tk.w%6<3?.4:1);Li(L.body,tk.x-140,-96,.9)}};
 W.solidLight=(E,R)=>{R(SX+7,-66,190,60);R(SX+86,-95,34,19);R(VX+3,-48,19,25)};
 W.emit=(E,P)=>{const bl=blink(E.t);P(L0-7,-108,14,2,'#fff1c0');P(1765,-108,14,2,'#fff1c0');P(HANG-5,-112,10,4,'#ffe9b0',bl);P(tk.x-6,-29,5,5,'#fff0c4');P(tk.x-110,-26,3,5,'#ff5a44');
  for(let i=0;i<5;i++){const a=E.t*.05+i*2.1;P((i<3?L0:HANG)+Math.sin(a*1.3)*(9+i*3),-98+Math.round(Math.cos(a*1.7+i)*8),1,1,'#fff6d8',i<3?.9:bl)}};
 W.TR=TR;return W})();
/* ================= 雨の日の校門：跳んだまま押していると傘が開き、風に乗れる ================= */
WORLDS.rain=(()=>{const W={word:'雨の日の校門',rule:'跳んだまま押すと、傘が開く',end:1840,land:[[-900,470],[590,700],[880,1180],[1640,2900]],water:[[470,590],[700,880],[1180,1640]],cps:[436,640,905,1140,[1330,-20],1690],dayAt:1680,amb:[150,164,190],wet:1.5,day:'d'};
 const GX=1000,COL=[{x:738,w:58},{x:938,w:52},{x:1212,w:54,k:0},{x:1398,w:54,k:110}],PL=[{x:1330,y:-20,w:52,on:1,n:'dai'},{x:1512,y:-32,w:42,on:1,n:'tobi'}],DR=[...Array(120)].map((_,i)=>[(i*.618034)%1,(i*.3819+i*i*.017)%1,1+i%3]);
 const blow=(q,t)=>q.k===undefined?1:(t+q.k)%220<150?1:0;let lv=[];
 W.init=()=>{lv=[]};W.back0=()=>{};W.plats=()=>PL;W.solids=()=>[{x0:GX,x1:GX+122,y0:-96,y1:0}];
 W.step=(pl,E)=>{const t=E.t;COL.forEach(q=>{q.a=(q.a||0)+(blow(q,t)-(q.a||0))*.12;if(q.a>.3&&t%3===0)lv.push({x:q.x+Math.random()*q.w,y:6,v:1.6+Math.random()*1.4,s:Math.random()*6,k:Math.random()<.3?1:0,l:90})});lv.forEach(o=>{o.y-=o.v;o.x+=Math.sin(o.s+o.y*.06)*.7;o.l--});lv=lv.filter(o=>o.l>0&&o.y>-170)};
 /* 傘：空中で押している間だけ開く */
 W.air=(pl,J,E)=>{const open=J&&!pl.on&&pl.vy>-1.2;if(open&&!pl.kasa){E.tone('sine',300,520,.12,.045)}pl.kasa=open;if(!open)return;const q=COL.find(q=>pl.x>q.x-6&&pl.x<q.x+q.w+6&&q.a>.4);
  if(q){pl.vy+=((pl.y<-122?.05:-2.3)-pl.vy)*.11-.27;if(E.t%16===0)E.tone('sine',420-pl.y,560-pl.y,.18,.018)}else pl.vy=Math.min(pl.vy,.62)};
 W.back=E=>{E.sky('sky_r',1);E.city('d',1);E.wire(0);const m=E.m;m.globalCompositeOperation='multiply';m.globalAlpha=1;m.fillStyle='#8b9ab4';m.fillRect(0,0,E.VW,E.G+30);m.globalCompositeOperation='source-over'};
 W.draw=E=>{E.put('school',1224,-134);E.clip(E.b,1180,1640,()=>{E.tile(E.b,E.I.far_bank,E.c,E.G-10)});for(const[a,e]of[[470,590],[700,880]])E.clip(E.b,a,e,()=>E.tile(E.b,E.I.far_bank,E.c,E.G-18));
  E.put('bush',300,-26);E.put('tree',610,-126);E.put('bush',612,-26);E.put('tree',1130,-126);E.put('tree',1700,-126);E.put('bush',1780,-26);E.put('pillar',GX,-100);E.put('gate',GX+26,-86);E.put('pillar',GX+96,-100)};
 W.platDraw=(E,p)=>{E.put(p.n,p.x-p.w/2,p.y)};
 W.lights=(E,Li)=>{for(const[x,y]of[[1268,-82],[1340,-82],[1420,-82],[1480,-48]])Li(E.LT.glow,x-75,y-50,.55)};
 W.solidLight=(E,R)=>{const w=[[86,0],[8,1],[86,1],[8,2],[60,2],[86,2],[188,0],[266,0],[214,1],[188,2],[240,2],[130,0],[154,0],[130,1],[154,1]];for(const[x,r]of w)R(1224+x,-90+r*34,x===130||x===154?15:19,19);R(1357,-19,34,34)};
 W.emit=()=>{};
 W.front=E=>{const m=E.m,k=1-E.dw;
  for(const q of COL){if(q.a<.05)continue;const x=E.X(q.x),g=q.a*k;for(let i=0;i<7;i++){const h=26+i%3*14,y=E.G+10-((E.t*(2.2+i%3*.5)+i*37)%190);m.globalAlpha=g*.34;m.fillStyle='#f4fbff';for(let j=0;j<h;j+=2)m.fillRect(Math.round(x+(i+.5)*q.w/7+Math.sin((y+j)*.07+i)*3),Math.round(y+j),1,2)}}
  for(const o of lv){m.globalAlpha=Math.min(1,o.l/20)*k;o.k?m.drawImage(E.I.leaf,E.X(o.x),E.G+Math.round(o.y)):(m.fillStyle='#e8f4ff',m.fillRect(E.X(o.x),E.G+Math.round(o.y),1,2))}
  m.fillStyle='#e6f0fb';const H=E.G+30;for(const[a,b,s]of DR){const y=((b+E.t*.016*(.8+s*.25))%1)*(H+30)-20,x=((a*1.3-y*.0011-E.c*.004*s)%1+1)%1*(E.VW+20)-10;m.globalAlpha=(.2+s*.1)*k;for(let j=0;j<4+s*2;j+=2)m.fillRect(Math.round(x-j*.22),Math.round(y+j),1,2)}
  for(let i=0;i<12;i++){const z=(E.t+i*7)%22,x=((i*71+Math.floor((E.t+i*7)/22)*53-E.c)%E.VW+E.VW)%E.VW;if(z<8){m.globalAlpha=(.6-z*.07)*k;m.fillRect(Math.round(x-z*.5),E.G+3+i%4*3-(z>>1),1,1);m.fillRect(Math.round(x+z*.5),E.G+3+i%4*3-(z>>1),1,1)}}m.globalAlpha=1};
 W.COL=COL;W.info=()=>({wind:COL.map(q=>q.a>.4)});return W})();
/* ================= 図書館：開いた本に乗るとページがめくれて跳ね上がる／はしごが走り出す ================= */
WORLDS.lib=(()=>{const OUT=1610,W={word:'図書館',rule:'開いた本に乗ると、跳ね上がる',end:1880,land:[[-900,2900]],water:[],cps:[],dayAt:1590,dayLen:60,amb:[132,98,104],wet:.55};
 const BK=[[398,0],[547,0],[612,-76]].map(([x,y])=>({x,y:y-5,w:44,on:1,f:0})),LD={x:930,y:-44,w:40,on:1,vx:0,lad:1,st:0},HS=[1062,1192,1316],CS=[['case_a',440,84,76],['case_a',570,84,76],['case_b',654,74,122],['case_c',1484,70,80]];
 W.init=()=>{BK.forEach(p=>p.f=0);Object.assign(LD,{x:930,vx:0,st:0});idle=0};W.back0=()=>{};let idle=0;const PS=[...BK,LD];W.plats=()=>PS;W.info=()=>({lad:LD.x,ladv:LD.vx});
 W.solids=()=>[...CS.map(([,x,w,h])=>({x0:x,x1:x+w,y0:-h,y1:0})),...HS.map(x=>({x0:x,x1:x+26,y0:-70,y1:-44})),{x0:OUT,x1:OUT+12,y0:-400,y1:-58}];
 W.step=(pl,E)=>{BK.forEach(p=>{if(p.f)p.f=p.f>24?0:p.f+1});const r=pl.ride===LD;if(r&&!LD.st&&LD.x<1430){LD.st=1;E.tone('triangle',180,240,.3,.04)}
  if(LD.st===1){LD.vx=Math.min(1.4,LD.vx+.03);if(LD.x>=1438){LD.x=1438;LD.vx=0;LD.st=2;E.tone('sine',120,70,.1,.06)}}
  idle=pl.on&&pl.y===0&&pl.x>728&&pl.x<1484?idle+1:0;if(LD.st&&idle>40){LD.st=3;LD.vx=-2.2}if(LD.st===3){if(r)LD.vx=0;else LD.vx=-2.2;if(LD.x<=930){LD.x=930;LD.vx=0;LD.st=0}}
  LD.x+=LD.vx;if(LD.vx&&E.t%9===0)E.tone('sine',90,70,.04,.014)};
 W.land_=(p,pl,E)=>{if(p.lad)return false;p.f=1;pl.vy=-7.2;pl.leap=1;E.tone('triangle',392,784,.22,.05);E.tone('sine',900,1500,.14,.02,.05);E.dust(p.x,p.y,7,'#fff6df');return true};
 W.back=E=>{E.sky('sky_d',1);E.city('d',1);E.wire(0);const m=E.m,x1=E.X(OUT+6);if(x1<=0)return;m.save();m.beginPath();m.rect(0,0,x1,E.VH);m.clip();m.fillStyle='#6e4f49';m.fillRect(0,0,E.VW,E.VH);E.tile(m,E.I.lib_wall,E.c*.4,E.G-252);m.fillStyle='rgba(44,22,40,.22)';m.fillRect(0,0,E.VW,E.VH);E.tile(m,E.I.lib_far,E.c*.66+30,E.G-90,256);m.restore()};
 W.floor=x=>x<OUT?'lib_floor':'ground';W.split=OUT;
 W.draw=E=>{for(let x=990;x<1420;x+=128)E.put('case_long',x,-122);E.put('desk',774,-44);E.put('desk',1524+36,-44);for(const[n,x,,h]of CS)E.put(n,x,-h);for(const x of HS)E.put('bigbook',x,-70);
  E.b.fillStyle='#8a6a4e';for(let x=470;x<OUT;x+=190){E.b.fillRect(E.X(x)+0,0,1,Math.max(0,E.G-176));E.put('globe',x-11,-176)}
  E.put('ladder',LD.x-17,-170);const x=E.X(OUT);E.b.fillStyle='#a27a62';E.b.fillRect(x,0,12,E.G-58);E.b.fillStyle='#c79c7d';E.b.fillRect(x,0,2,E.G-58);E.b.fillStyle='#6b4a3c';E.b.fillRect(x+10,0,2,E.G-58);E.b.fillRect(x-2,E.G-60,16,3);E.put('bush',1690,-26);E.put('bush',1900,-26)};
 W.platDraw=(E,p)=>{if(p.lad)E.put('step',p.x-20,p.y);else{const k=p.f?Math.min(4,1+Math.floor(p.f/6)):0;E.b.drawImage(E.I.book,k*48,0,48,40,E.X(p.x)-24,E.G+p.y-29,48,40)}};
 W.lights=(E,Li)=>{for(let k=Math.floor((E.c*.4-120)/120);k<(E.c*.4+E.VW)/120+1;k++)Li(E.LT.shaft,k*120+65-40+E.c*.6,-150,.9);for(let x=470;x<OUT;x+=190)Li(E.LT.globe,x-70,-236,.9);Li(E.LT.glow,797-75,-80,.9);Li(E.LT.glow,1583-75,-80,.9);for(const p of BK)Li(E.LT.glow,p.x-75,p.y-54,p.f?1:.75+.15*Math.sin(E.t*.06))};
 W.solidLight=()=>{};W.emit=(E,P)=>{for(let x=470;x<OUT;x+=190)P(x-6,-168,12,9,'#fff3d2',.9);for(let i=0;i<14;i++){const x=((i*83+E.t*.12*(1+i%3)-E.c*.8)%E.VW+E.VW)%E.VW+E.c,y=-20-((i*47+E.t*.1)%150);if(x<OUT)P(x,y,1,1,'#ffe9bd',.35+.3*Math.sin(E.t*.04+i))}};
 W.LD=LD;W.HS=HS;return W})();
