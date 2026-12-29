/* 町おこし大冒険：世界と、毎回組みかわるコース。
   x は1ドット、y は地面が0で上がマイナス。コース C＝{land,gap,plats,springs,pads,wires,boxes,hits,orbs,swings,winds,deco,poles,train,end}
   世界を足すとき：WORLDS に見た目（back/amb/water/色/置き物）と、その世界だけの見せ場 sig を1つ書く。game.js の POW と、曲（tools/bouken_music.js）も。 */
const GR=.32,JV=5.7,upV=h=>-Math.sqrt(2*GR*h);
/* 置き物：[絵, 地面からの高さ, 明かり(世界の x, y からのずれ), 明るい面] */
const DECO={
 store:[104,(L,x,a)=>a(L.store,x-48,-92,1),[[7,-66,190,60],[86,-95,34,19]]],vend:[52,(L,x,a)=>a(L.vend,x-34,-76,.8),[[3,-48,19,25]]],lamp:[118,(L,x,a)=>a(L.lamp,x-30,-108,1),[]],
 yatai0:[76,(L,x,a)=>a(L.stall,x-84,-146,1),[[7,-54,78,28]]],yatai1:[76,(L,x,a)=>a(L.stall,x-84,-146,1),[[7,-54,78,28]]],yatai2:[76,(L,x,a)=>a(L.stall,x-84,-146,1),[[7,-54,78,28]]],
 yane:[132,(L,x,a)=>a(L.store,x-40,-116,.9),[[52,-113,110,3]]],globe:[176,(L,x,a)=>a(L.globe,x-59,-240,1),[]],
 school:[134,(L,x,a)=>[[44,-82],[116,-82],[196,-82],[256,-48]].forEach(([p,q])=>a(L.glow,x+p-75,q-50,.55)),[[86,0],[8,1],[86,1],[8,2],[60,2],[86,2],[188,0],[266,0],[214,1],[188,2],[240,2],[130,0],[154,0],[130,1],[154,1]].map(([x,r])=>[x,-90+r*34,x===130||x===154?15:19,19])],
 cho_a:[153,(L,x,a)=>a(L.globe,x-59,-215,.55)],cho_b:[153,(L,x,a)=>a(L.globe,x-59,-215,.55)],suiso:[96,(L,x,a)=>a(L.aqua,x-30,-130,1),[[4,-90,94,66],[102,-90,94,66]]],enchu:[124,(L,x,a)=>a(L.aqua,x-107,-150,.7),[[3,-116,40,92]]],isu:[22],bush:[26],bins:[24],tree:[126],torii:[124,(L,x,a)=>a(L.globe,x-10,-150,.7)],desk:[44,(L,x,a)=>a(L.glow,x-30,-80,.8)],case_a:[76],case_b:[122],case_c:[80],case_long:[122],pillar:[100],goal:[56]};
/* 屋根の上を走れる置き物：[左, 幅, 高さ] */
const ROOF={store:[2,200,98],yatai0:[4,84,74],yatai1:[4,84,74],yatai2:[4,84,74],yane:[8,204,130],school:[4,292,104],case_long:[0,128,122],suiso:[0,200,96],case_a:[0,84,76],r_yuki:[2,182,90],r_sakura:[12,186,95],r_umi:[0,200,89],r_momiji:[6,188,99],r_yuen:[2,190,103]};
Object.assign(DECO,{r_yuki:[92,(L,x,a)=>a(L.store,x-56,-80,.8),[[27,-43,26,20],[67,-43,26,20],[133,-43,26,20],[109,-40,10,10]]],r_sakura:[96,0,[]],r_umi:[90,0,[]],r_momiji:[100,(L,x,a)=>a(L.store,x-50,-80,.5),[[23,-47,28,22],[65,-47,28,22],[149,-47,28,22],[109,-47,24,20]]],r_yuen:[104,(L,x,a)=>a(L.store,x-52,-96,1),[[2,-104,190,38],[10,-66,174,54]]]});
/* 障害物の当たり判定：絵の形に合わせた四角 [左, 右, 高さ]（絵の左下から）。丸い物は r（中心の高さ c） */
const HIT={bins:[[2,42,21]],tobi:[[3,41,16],[9,35,32]],bigbook:[[1,25,25]],shingo:[[1,17,27]],fuda:[[1,21,9],[5,17,26]],kurage:{r:9,c:21},dama:{r:12,c:13},taru:[[1,23,27]],kani:[[4,28,15]],kiri:[[4,24,20]],saku:[[2,30,20]]};
/* ---------- 自分で建てる建物（8つ × 3段階）。建てると、走る道にも出てくる ----------
   MACHI.list＝建てた順の名前、lv＝段、bag＝つぎに道へ出す順（建てたばかりの物が先）。game.js が端末の記録から入れる。
   足すとき：TATE に名前と一言、道に出る部品なら YARU、絵は tools/bouken_tate.py。名前（キー）は端末に残るので変えない */
const TATE={inu:['犬の家',['犬がついてくる','犬が2ひきになる','犬が3びきになる']],chari:['自転車屋',['道で自転車に乗れる','もっと長く乗れる','いちばん長く乗れる']],fusen:['風船屋',['風船で空を渡れる','風船がふえる','風船がもっとふえる']],
 hanabi:['花火屋',['花火で打ち上がる','花火が2連発になる','花火が3連発になる']],shashin:['写真館',['自分の分身が出る','分身が2人になる','分身が3人になる']],suberi:['すべり台',['空からすべりおりる','もっと高くなる','いちばん高くなる']],
 eki:['駅',['道に電車が来る','電車が遠くへ行く','電車がもっと遠くへ行く']],aqua:['水族館',['水の中を泳げる','水そうが長くなる','水そうがもっと長くなる']]};
const MACHI={oki:[],jin:0,list:[],lv:{},bag:[],day:null},LOT=590,LOTW=130;
/* 毎日の道のテーマ（建てていなくても、その日は2段目で遊べる） */
const HI={chari:'自転車',fusen:'風船',hanabi:'花火',shashin:'分身',suberi:'すべり台',eki:'電車'};
const YARU={
 chari(B,s){B.flat(50);B.ride(B.x,'chari');const a=B.x,L=300+s*110;B.flat(L);for(let x=a+90,i=0;x<a+L-60;x+=74,i++)i%3===2?B.hitAt(x):B.box(x,1+i%2,1+(i+1)%2);for(let i=0;i<L/26-3;i++)B.orb(a+50+i*26,-14-(i%7>4?22:0));B.flat(50)},
 fusen(B,s){const n=2+s*2;B.flat(80);const a=B.x;for(let i=0;i<n;i++){const y=-46-Math.round(26*Math.sin(i/(n-1)*3.14));B.C.fus.push({x:a+50+i*92,y,c:i%4,g:0});if(i)for(const k of[-14,14])B.orb(a+4+i*92+k,y-44)}B.gap(n*92+30);B.flat(100)},
 hanabi(B,s){B.flat(40);for(let i=0;i<s;i++){const x=B.x+30;B.C.springs.push({x,y:0,h:150,vx:3,f:0,n:'tutu'});for(let k=0;k<10;k++){const a=k/10*6.283,r=k%2?16:32;B.orb(x+96+Math.cos(a)*r,-158+Math.sin(a)*r)}B.flat(230)}B.flat(40)},
 shashin(B,s){B.flat(50);B.ride(B.x,'kamera');const a=B.x;B.flat(380+s*60);for(let i=0;i<(330+s*60)/24;i++){const x=a+46+i*24;B.orb(x,-14);for(let k=1;k<=s;k++)if((i+k)%2)B.orb(x,-14-k*32)}},
 suberi(B,s){const h=112+s*20,L=230+s*50;B.spring(B.x+44,0,h+14,2.5);B.flat(84);const a=B.x;B.wire(a+8,-h,a+L,-14);const w=B.C.wires[B.C.wires.length-1];w.sl=1;w.s=Math.round(h*.24);for(let i=0;i<8;i++){const x=a+50+i*(L-70)/8;B.orb(x,B.wy(w,x)-16)}B.arc(a+L+10,150,56,8,-34);B.gap(L+70);B.flat(150)},
 eki(B,s){densha(B,560+s*140,1+s)}};
const densha=(B,L,n)=>{B.flat(90);B.spring(B.x-26,0,74,2.4);const a=B.x;B.C.train={x0:a+8,a,b:a+L,v:0,go:0};for(let i=0;i<n;i++)B.hitAt(a+L-570+i*190,-44,1);for(let i=0;i<L/70-7;i++)B.orb(a+470+i*70,-44-22-(i%3===1?0:14));B.zone(L,'track');B.flat(80)};
const WORLDS={};
/* ---------- 真夜中のコンビニ：走るそばから、光の道がともる ---------- */
WORLDS.conv={word:'真夜中のコンビニ',amb:[62,68,122],wet:1,spr:'sp_bag',plat:['tray_a',38],hit:['bins',44,24],roof:['store'],deco:['lamp','vend','bush','lamp'],splash:'#bcd4ff',
 back(E){E.sky('sky_n',1);E.stars();E.city('n',1);E.wire(1)},under(E,a,e){E.tile(E.b,E.I.far_bank,E.c,E.G-18);E.tile(E.b,E.I.rail,E.c,E.G-18)},
 sig(B){B.flat(70);const n=16,a=B.x;for(let i=0;i<n;i++){const y=-10-Math.round(16*Math.sin(i/n*6.283*1.5+.2)+16);B.plat(a+22+i*40,y,{lit:1,i});if(i%2)B.orb(a+22+i*40,y-20)}B.gap(n*40+8);B.flat(60)}};
/* ---------- 雨の日の校門：上がる風で、傘ごと舞い上がる ---------- */
WORLDS.rain={word:'雨の日の校門',amb:[156,170,196],wet:1.4,spr:'sp_kasa',plat:['dai',52],hit:['tobi',44,34],roof:['school'],deco:['tree','bush','tree','bush'],splash:'#dbe8f7',day:'d',
 back(E){E.sky('sky_r',1);E.city('d',1);E.wire(0);const m=E.m;m.globalCompositeOperation='multiply';m.fillStyle='#8b9ab4';m.fillRect(0,0,E.VW,E.G+30);m.globalCompositeOperation='source-over'},under(E){E.tile(E.b,E.I.far_bank,E.c,E.G-10)},
 sig(B){B.flat(60);const a=B.x;for(let i=0;i<4;i++){B.wind(a+34+i*170);for(let k=0;k<6;k++)B.orb(a+80+i*170+k*20,-118-Math.round(24*Math.sin(k/5*3.14)))}B.gap(4*170-20);B.flat(90)}};
/* ---------- 図書館：ページの海を、開いた本で跳ねていく ---------- */
WORLDS.lib={word:'図書館',amb:[150,112,114],wet:.5,spr:'book',plat:['step',40],hit:['bigbook',26,26],roof:['case_long','case_a'],deco:['case_a','desk','globe','case_c','globe'],splash:'#fff6df',floor:'lib_floor',paper:1,
 back(E){const m=E.m;m.fillStyle='#6e4f49';m.fillRect(0,0,E.VW,E.VH);E.tile(m,E.I.lib_wall,E.c*.4,E.G-252);m.fillStyle='rgba(44,22,40,.22)';m.fillRect(0,0,E.VW,E.VH);E.tile(m,E.I.lib_far,E.c*.66+30,E.G-90,256)},under(E){E.tile(E.b,E.I.lib_far,E.c*.9,E.G-70,256)},
 sig(B){B.flat(60);const a=B.x,H=[52,70,96,70,110];H.forEach((h,i)=>{B.spring(a+36+i*112,-6,h,2.7);for(let k=-1;k<2;k++)B.orb(a+92+i*112+k*17,-h-14+Math.abs(k)*7)});B.gap(5*112+10);B.flat(80)}};
/* ---------- お祭りの夜：ちょうちんからちょうちんへ飛ぶ ---------- */
WORLDS.fest={word:'お祭りの夜',amb:[102,80,128],wet:.8,spr:'sp_taiko',plat:['ita',44],hit:['bins',44,24],roof:['yatai0','yatai1','yatai2'],deco:['yatai1','torii','yatai2','bush'],splash:'#ffd9a8',
 back(E){E.sky('sky_f',1);E.stars();const m=E.m;for(const p of E.fw){m.globalAlpha=Math.min(1,p.l/36);m.fillStyle=p.c;m.fillRect(Math.round(p.x),Math.round(p.y),2,2);m.globalAlpha*=.4;m.fillRect(Math.round(p.x-p.vx*3),Math.round(p.y-p.vy*3),1,1)}m.globalAlpha=1;E.tile(m,E.I.yama,E.c*.22,E.G-112)},under(E){E.tile(E.b,E.I.far_bank,E.c,E.G-10)},
 sig(B){B.flat(60);const a=B.x;B.pole(a-6);for(let i=0;i<3;i++){B.swing(a+48+i*132,i);if(i)B.orb(a-18+i*132,-92),B.orb(a+0+i*132,-84)}B.gap(3*132+30);B.pole(B.x+4);B.rope(a-2,B.x+8);B.flat(80)}};
/* ---------- 始発の駅：走る電車の屋根を、もっと走る ---------- */
WORLDS.eki={word:'始発の駅',amb:[160,148,194],wet:.5,spr:'sp_seat',plat:['dai',52],hit:['shingo',18,28],roof:['yane'],deco:['yane','bush','lamp'],splash:'#cbbfa8',floor:'home',kasen:1,
 back(E){E.sky('sky_e',1);E.city('n',1);const m=E.m;m.globalCompositeOperation='screen';m.fillStyle='#4a3448';m.fillRect(0,0,E.VW,E.G+20);m.globalCompositeOperation='source-over'},under(E){E.tile(E.b,E.I.far_bank,E.c,E.G-10)},
 sig(B){densha(B,1130,3)}};
/* ---------- 水族館：大水そうに飛びこんで泳ぐ（押すたびに、ひとかき）。町に水族館を建てると開く ---------- */
WORLDS.aqua={word:'水族館',amb:[140,172,206],wet:1.2,spr:'sp_isu',plat:['ita',44],hit:['fuda',22,28],roof:['suiso'],deco:['enchu','isu','enchu'],splash:'#bfeef6',floor:'aq_floor',
 back(E){E.sky('sky_a',1);const m=E.m,t=E.t;E.tile(m,E.I.aq_far,E.c*.2,E.G-96);m.fillStyle='#d9fbff';for(let i=0;i<4;i++){const x=((i*83-E.c*.12)%(E.VW+120)+E.VW+120)%(E.VW+120)-40;m.globalAlpha=.07+.03*Math.sin(t*.02+i);for(let y=0;y<E.G;y+=2)m.fillRect(Math.round(x-y*.28),y,16+(y>>4),2)}m.globalAlpha=1;
  m.drawImage(E.I.jinbei,Math.round(((t*.45-E.c*.3+90)%900+900)%900-170),E.G-206+Math.round(Math.sin(t*.012)*8));
  for(let g=0;g<3;g++)for(let i=0;i<7;i++){const u=((t*(.7+g*.2)-E.c*.35+g*150)%(E.VW+170)+E.VW+170)%(E.VW+170)-110,x=u+(i*17)%62+Math.sin(t*.03+i)*3,y=E.G-[74,150,118][g]+(i*13)%34+Math.sin(t*.04+i*2)*3;m.drawImage(E.I.sakana,(g*2+(t+i*5>>3&1))*14,0,14,9,Math.round(x),Math.round(y),14,9)}
  for(let i=-((E.c*.7)%230);i<E.VW;i+=230)m.drawImage(E.I.aq_waku,Math.round(i),E.G-318)},under(E){E.tile(E.b,E.I.far_bank,E.c,E.G-10)},
 sig(B){B.flat(70);B.pad(B.x-40);const a=B.x,L=440+180*(MACHI.day?1:MACHI.lv.aqua||1),n=L/26-2;B.flat(L);B.C.tanks.push([a,a+L]);for(let i=0;i<n;i++)B.orb(a+40+i*26,-70-Math.round(44*Math.sin(i*.42)));for(let i=0;i<L/124-1;i++)B.C.hits.push({x:a+150+i*124,y:i%2?-96:-30,y0:i%2?-96:-30,n:'kurage',w:26,h:30,mv:i*1.7,sig:0,hit:0});B.flat(120)}};
/* ================= 町をすすめると開くステージ（m＝その町へ行けるようになったら出る） ================= */
const soko=n=>E=>{E.tile(E.b,E.I[n?'far_bank_'+n:'far_bank'],E.c,E.G-10)},keshiki=(E,s,n,k=.16)=>{E.sky(s,1);E.tile(E.m,E.I[n],E.c*k,E.G-E.I[n].height)};
const furu=(E,cs,v=1)=>{const m=E.m;m.globalAlpha=1;for(let i=0;i<34;i++){const u=((i*.618)%1+E.t*.0024*v*(1+i%3*.5))%1,x=(((i*.377)%1+Math.sin(E.t*.01+i)*.03-E.c*.0012*(1+i%2)-u*.2)%1+1)%1*E.VW;m.fillStyle=cs[i%cs.length];m.fillRect(x|0,u*E.G|0,i%3?2:3,2)}};
/* ---------- 雪山：大きなジャンプ台をすべって、谷をとびこえる。雪玉がころがってくる ---------- */
WORLDS.yuki={m:1,word:'雪山',amb:[196,206,236],wet:.12,bank:'yuki',spr:'sp_yuki',plat:['p_yuki',50],hit:['dama',26,26],roof:['r_yuki'],deco:['m_momi','m_yuki','m_momi','lamp'],splash:'#ffffff',floor:'fl_yuki',
 back(E){keshiki(E,'sky_y','b_yuki');furu(E,['#ffffff'],.8)},under:soko('yuki'),
 sig(B){B.flat(50);B.spring(B.x+30,0,158,2.5);B.flat(70);const a=B.x;B.wire(a+8,-142,a+340,-30);const w=B.C.wires[B.C.wires.length-1];w.sl=w.sn=1;w.s=46;for(let i=0;i<9;i++){const x=a+50+i*31;B.orb(x,B.wy(w,x)-16)}B.arc(a+352,250,96,12,-46);B.gap(560);B.flat(170);for(let i=0;i<3;i++){B.hitAt(B.x+60+i*150);B.C.hits[B.C.hits.length-1].rv=1.1;B.arc(B.x+20+i*150,80,44,5,-18)}B.flat(480)}};
/* ---------- 桜の川：乗ると進む舟を、とびうつる ---------- */
WORLDS.sakura={m:2,word:'桜の川',amb:[250,232,236],wet:.3,day:1,spr:'sp_mochi',plat:['p_fune',62],hit:['taru',24,28],roof:['r_sakura'],deco:['m_sakura','m_toro','m_sakura','bush'],splash:'#ffd0e0',floor:'fl_sakura',
 back(E){keshiki(E,'sky_s','b_sakura');furu(E,['#ffc4d6','#ff9dbb','#ffffff'])},under:soko(),
 sig(B){B.flat(60);const a=B.x;for(let i=0;i<5;i++){const x=a+52+i*150;B.plat(x,-12,{mv:i*1.4,y0:-12,su:1});for(let k=0;k<4;k++)B.orb(x-20+k*20,-34);B.arc(x+74,66,34,4,-58)}B.gap(5*150+40);B.flat(90)}};
/* ---------- 南の海：イルカの背中で、大きく跳ねる ---------- */
WORLDS.umi={m:3,word:'南の海',amb:[250,250,244],wet:.12,bank:'umi',day:1,spr:'sp_para',plat:['p_sap',58],hit:['kani',32,20],roof:['r_umi'],deco:['m_yashi','m_para','m_yashi','bush'],splash:'#e8fcff',floor:'fl_umi',
 back(E){keshiki(E,'sky_u','b_umi',.1)},under(){},
 sig(B){B.flat(60);const a=B.x,H=[80,120,150,110,160];H.forEach((h,i)=>{const x=a+40+i*138;B.C.springs.push({x,y:-6,h,vx:2.9,f:0,k:1});for(let k=-2;k<3;k++)B.orb(x+70+k*16,-h-10+k*k*5)});B.gap(5*138+16);B.flat(90)}};
/* ---------- 紅葉の谷：ふむと落ちる、つり橋を走りぬける ---------- */
WORLDS.momiji={m:4,word:'紅葉の谷',amb:[244,212,190],wet:.1,bank:'momiji',day:1,spr:'sp_ochi',plat:['ita',44],hit:['kiri',28,22],roof:['r_momiji'],deco:['m_momiji','m_wara','m_momiji','m_kaki'],splash:'#ffd9b0',floor:'fl_momiji',
 back(E){keshiki(E,'sky_m','b_momiji');furu(E,['#e8602c','#ffc84a','#c83a2c'])},under:soko('momiji'),
 sig(B){B.flat(70);B.pad(B.x-34);const a=B.x,n=27,L=n*27;B.pole(a-6);for(let i=0;i<n;i++){if(i===9||i===10||i===18||i===19){B.orb(a+14+i*27,-66);continue}B.plat(a+14+i*27,-4+Math.round(12*Math.sin((i+.5)/n*3.1416)),{fal:1,n:'p_ita',w:26});if(i%2)B.orb(a+14+i*27,-22)}B.gap(L);B.pole(B.x+6);B.rope(a-4,B.x+6);B.flat(90)}};
/* ---------- 夜の遊園地：ジェットコースターに乗って、上がって落ちる ---------- */
WORLDS.yuen={m:5,word:'夜の遊園地',amb:[132,104,164],wet:.6,bank:'yuen',spr:'sp_ball',plat:['p_cup',48],hit:['saku',32,26],roof:['r_yuen'],deco:['m_ilumi','m_neon','m_ilumi','lamp'],splash:'#ffc0e8',floor:'fl_yuen',
 back(E){keshiki(E,'sky_p','b_yuen');E.stars()},under:soko('yuen'),
 sig(B){B.flat(50);B.spring(B.x+30,0,112,2.3);B.flat(70);const a=B.x,Q=[[6,-66],[120,-150],[260,-24],[380,-128],[510,-16],[600,-92],[730,-20]];let z=null;for(let i=0;i<6;i++){B.wire(a+Q[i][0],Q[i][1],a+Q[i+1][0],Q[i+1][1]);const w=B.C.wires[B.C.wires.length-1];w.co=1;if(z)z.nx=w;z=w;for(let k=0;k<5;k++){const x=w.x0+(k+.5)*(w.x1-w.x0)/5;B.orb(x,B.wy(w,x)-18)}}B.arc(a+745,170,70,8,-40);B.gap(860);B.flat(150)}};
/* ================= 2つ目の見せ場 ================= */
/* コンビニ：光る棚をかけのぼって、とびおりる */
WORLDS.conv.sig2=B=>{B.flat(60);const a=B.x;for(let i=0;i<11;i++){const y=i<6?-10-i*16:-90+(i-5)*16;B.plat(a+30+i*52,y,{lit:1,i});B.orb(a+22+i*52,y-20);B.orb(a+38+i*52,y-20)}B.gap(11*52+10);B.flat(80)};
/* 校門：風で上がって、空の台をわたる */
WORLDS.rain.sig2=B=>{B.flat(60);const a=B.x;for(let i=0;i<3;i++){const x=a+34+i*224;B.wind(x);B.plat(x+92,-92);B.plat(x+144,-92);for(let k=0;k<5;k++)B.orb(x+74+k*20,-112)}B.gap(3*224-20);B.flat(90)};
/* 図書館：積んだ本を、だんだん高く跳ねる */
WORLDS.lib.sig2=B=>{B.flat(60);const a=B.x;B.spring(a-16,0,66,2.6);[-6,-30,-54,-78].forEach((y,i)=>{B.spring(a+78+i*104,y,i<3?80:62,2.6);B.arc(a+(i?i*104-14:-6),76,24,3,y-(i?72:50))});B.arc(a+404,150,30,7,-124);B.gap(4*104+150);B.flat(90)};
/* お祭り：屋台の屋根から屋根へ。さいごは花火で打ち上がる */
WORLDS.fest.sig2=B=>{B.flat(40);B.spring(B.x+20,0,96,1.9);B.flat(50);const a=B.x;for(let i=0;i<4;i++){const n='yatai'+i%3,x=a+i*136;B.C.deco.push({n,x,r:1});B.C.plats.push({x:x+46,y:-74,w:84,n:0,on:1,b:0});for(let k=0;k<3;k++)B.orb(x+26+k*20,-88);if(i)B.arc(x-48,52,24,3,-96)}B.flat(4*136+30);const x=B.x+20;B.C.springs.push({x,y:0,h:150,vx:3,f:0,n:'tutu'});for(let k=0;k<12;k++){const q=k/12*6.283,z=k%2?17:34;B.orb(x+96+Math.cos(q)*z,-158+Math.sin(q)*z)}B.flat(290)};
/* 駅：荷物の山をつきぬけて、信号をとびこえる */
WORLDS.eki.sig2=B=>{B.flat(40);B.pad(B.x);B.flat(50);for(let i=0;i<4;i++)B.box(B.x+i*66,2,2+i%3);B.flat(320);for(let i=0;i<3;i++){B.spring(B.x+20,0,84,2.6);B.hitAt(B.x+76,0,1);B.arc(B.x+34,110,34,5,-62);B.flat(168)}B.flat(40)};
/* 雪山：短い坂を2つ、つづけてとぶ。下は雪の地面 */
WORLDS.yuki.sig2=B=>{B.flat(50);B.spring(B.x+30,0,136,2.5);B.flat(70);const a=B.x;for(let j=0;j<2;j++){const x=a+8+j*400;B.wire(x,-122+j*8,x+210,-34);const w=B.C.wires[B.C.wires.length-1];w.sl=w.sn=1;w.s=30;for(let i=0;i<6;i++){const q=x+34+i*30;B.orb(q,B.wy(w,q)-16)}B.arc(x+222,170,80,8,-52)}B.flat(840);B.hitAt(B.x+40);B.C.hits[B.C.hits.length-1].rv=1.1;B.flat(160)};
/* 桜の川：速い舟に乗ったまま、たるをとびこえる */
WORLDS.sakura.sig2=B=>{B.flat(70);const a=B.x;B.plat(a+36,-6,{mv:0,y0:-6,su:1,fast:700});for(let i=0;i<4;i++){const x=a+210+i*146;B.hitAt(x-12,-1);B.arc(x-52,104,40,5,-26)}B.gap(700+110);B.flat(90)};
/* 南の海：大きな波に乗る */
WORLDS.umi.sig2=B=>{B.flat(70);const a=B.x,L=840;B.plat(a+34,-8,{mv:0,y0:-8,su:1,fast:L,nami:1});for(let x=40;x<L;x+=21){const u=Math.floor(x/210)%2;B.orb(a+42+x,-8-38*(1-Math.cos(x*.02243))-(u?20:66))}B.gap(L+110);B.flat(90)};
/* 紅葉の谷：落ちる板をかけのぼって、落ち葉の山へとびこむ */
WORLDS.momiji.sig2=B=>{B.flat(60);const a=B.x;for(let i=0;i<13;i++){const y=-7-Math.min(i,9)*9;B.plat(a+20+i*34,y,{fal:1,n:'p_ita',w:26});if(i%2)B.orb(a+20+i*34,y-20)}B.gap(13*34+6);B.spring(B.x+76,0,120,2.8);B.arc(B.x+90,190,60,9,-84);B.flat(330)};
/* 遊園地：回るコーヒーカップを、とびうつる */
WORLDS.yuen.sig2=B=>{B.flat(60);const a=B.x;for(let i=0;i<6;i++){const x=a+60+i*98;B.plat(x,-34,{cup:i*1.05,x0:x,y0:-34});B.orb(x-10,-78);B.orb(x+10,-78)}B.gap(6*98+34);B.spring(B.x+40,0,120,2.6);B.arc(B.x+54,170,60,8,-84);B.flat(290)};
/* ---------- 夜の町：色が全部もどると走れる。集めた光の数だけ、空に星がふえていく ---------- */
const NIGHT={word:'',amb:[74,82,136],wet:1,spr:'sp_bag',plat:['ita',44],hit:['bins',44,24],roof:['yatai0'],deco:['lamp','tree','bush'],splash:'#bcd4ff',back(E){E.sky('sky_n',1);E.sora();E.city('n',1);E.night();E.wire(1)}};
/* ---------- 朝の町：色がもどって、箱まで一気に走る ---------- */
/* いまの町に置いた物を、走る道にならべる（MACHI.oki＝絵の名前。game.js の machi() が入れる）。x から end まで、地面のある所だけ */
const naraberu=(C,x,end)=>{const T=[];for(const n of MACHI.oki){const w=DECO[n][3];for(const[a,e]of C.land){const q=Math.max(x,a+8);if(q+w<=Math.min(e-8,end)){T.push({n,x:q,w});x=q+w+6;break}}}return T};
/* ================= コースを組む ================= */
/* 見せ場は世界ごとに2つ（sig・sig2）。前とちがうほうが出る。今日の道はその日の乱数で決まる。SIG.f＝確認用の固定 */
const SIG={f:0};
function build(W,x0,lv,kind,rnd){const R=rnd||Math.random,C={land:[[x0-900,x0]],gaps:[],plats:[],springs:[],pads:[],wires:[],boxes:[],hits:[],orbs:[],swings:[],winds:[],tanks:[],rides:[],fus:[],deco:[],poles:[],ropes:[],train:null,end:0};let di=Math.floor(R()*4);
 const pick=a=>a[Math.floor(R()*a.length)],B={C,x:x0,
  flat(n,deco=0){const L=C.land[C.land.length-1];if(L[1]===B.x)L[1]+=n;else C.land.push([B.x,B.x+n]);if(deco)B.dec(B.x+n/2);B.x+=n},
  gap(n){C.gaps.push([B.x,B.x+n,'water']);B.x+=n},zone(n,t){C.gaps.push([B.x,B.x+n,t]);B.x+=n},
  dec(x,n){n=n||W.deco[di++%W.deco.length];C.deco.push({n,x:Math.round(x)})},
  plat(x,y,o={}){C.plats.push({x,y,w:W.plat[1],n:W.plat[0],on:1,b:0,...o})},orb(x,y){C.orbs.push({x,y,g:0})},arc(x,w,h,n=6,y=-16){for(let i=0;i<n;i++)B.orb(x+w*(i+.5)/n,y-h*Math.sin((i+.5)/n*3.1416))},
  spring(x,y,h,vx=0){C.springs.push({x,y,h,vx,f:0})},pad(x){C.pads.push({x,f:0})},wind(x){C.winds.push({x,w:46})},ride(x,n){C.rides.push({x,n,g:0})},wy:(w,x)=>wy(w,x),swing(x,i){C.swings.push({x,i,th:0,om:0,cd:0,hit:0})},pole(x){C.poles.push(x)},rope(a,e){C.ropes.push([a,e])},
  box(x,n,m){for(let i=0;i<n;i++)for(let j=0;j<m-(i%2&&m>1?1:0);j++)C.boxes.push({x:x+i*22,y:-j*20,hit:0})},hitAt(x,y=0,sig=0){C.hits.push({x,y,n:sig?'shingo':W.hit[0],w:sig?18:W.hit[1],h:sig?28:W.hit[2],sig,hit:0})},
  wire(x,y,x1,y1){C.wires.push({x0:x,y0:y,x1,y1,s:Math.round((x1-x)*.07)})}};
 const wy=(w,x)=>{const u=(x-w.x0)/(w.x1-w.x0);if(w.co)return w.y0+(w.y1-w.y0)*(1-Math.cos(u*3.1416))/2;return w.y0+(w.y1-w.y0)*u+w.s*4*u*(1-u)};
 const P={
  dash(){B.flat(40);B.pad(B.x+16);const a=B.x;B.flat(260,1);B.box(a+150,2+Math.floor(R()*3),1+Math.floor(R()*3));for(let i=0;i<5;i++)B.orb(a+50+i*17,-14)},
  hop(){for(let i=0;i<2+(lv>2);i++){B.flat(70+R()*40);const g=62+R()*26+lv*3;B.arc(B.x,g,40);B.gap(Math.round(g))}B.flat(80,1)},
  roof(){const n=pick(W.roof),[l,w,hh]=ROOF[n],a=B.x+66;B.spring(B.x+40,0,hh+26,1.9);C.deco.push({n,x:a,r:1});C.plats.push({x:a+l+w/2,y:-hh,w,n:0,on:1,b:0});for(let i=0;i<w/24;i++)B.orb(a+l+12+i*24,-hh-14);if(w>150)C.pads.push({x:a+l+40,y:-hh,f:0});B.flat(80+w+60);B.hitAt(a+w*.55)},
  wire(){B.spring(B.x+44,0,118,2.6);B.flat(80);const a=B.x,L=300+Math.round(R()*90);B.pole(a+18);B.pole(a+L-6);B.wire(a+20,-104,a+L-4,-44);const w=C.wires[C.wires.length-1];for(let i=0;i<9;i++){const x=a+56+i*(L-90)/9;B.orb(x,wy(w,x)-16)}B.gap(L-20);B.flat(100,1)},
  steps(){B.flat(60);const a=B.x,n=3+Math.floor(R()*2);let y=-14;for(let i=0;i<n;i++){y=i?Math.max(-62,Math.min(-12,y+(R()<.6?-20:20))):y;B.plat(a+58+i*84,y);B.orb(a+50+i*84,y-18);B.orb(a+66+i*84,y-18)}B.gap(n*84+34);B.flat(80,1)},
  hurd(){B.flat(50);for(let i=0;i<3;i++){B.arc(B.x+20,80,44,5,-18);B.hitAt(B.x+60-W.hit[1]/2);B.flat(118,i===1)}},
  smash(){B.flat(30);B.pad(B.x);B.flat(60);const a=B.x;for(let i=0;i<4;i++)B.box(a+i*78,1+i%2,2+i%2);B.flat(340,1)}};
 if(kind==="town"){C.deco.push({n:'goal',x:100},{n:'lamp',x:186});B.flat(330);for(let i=0;i<7;i++)B.orb(x0+130+i*18,-14);B.pad(x0+150);B.flat(190);}
 else if(kind==='asa'){B.flat(150);P.dash();P.wire();P.dash();B.pad(B.x);B.flat(300);C.deco.push({n:'goal',x:B.x,goal:1});C.goal=B.x+36;B.flat(700);for(let i=0;i<30;i++)B.orb(C.goal-700+i*18,-16-Math.abs(Math.sin(i*.42))*34);
  /* 箱までの道に、自分の町がならぶ */const T=naraberu(C,x0+10,C.goal-190);C.deco=[...C.deco.filter(o=>o.goal||!T.some(q=>o.x<q.x+q.w&&o.x+74>q.x)),...T]}
 else if(kind==='miseru'){B.flat(110);W.sig(B);B.flat(700)}
 else{B.flat(150);const all=['dash','hop','roof','wire','steps','hurd','smash'];for(let i=6;i>0;i--){const j=Math.floor(R()*(i+1));[all[i],all[j]]=[all[j],all[i]]}const L=all.slice(0,2);L.splice(1,0,'sig');
  /* 建てた物を、道に1つ（たくさん建てたら、ときどき2つ）まぜる */
  const D=MACHI.day;if(D){if((lv===2||lv===4)&&!(D==='eki'&&kind==='eki'))L[2]='+'+D}
  const own=D?[]:MACHI.list.filter(k=>YARU[k]&&!(k==='eki'&&kind==='eki'));if(own.length)for(let j=own.length>3&&R()<.5?2:1;j--;){let k=MACHI.bag.find(k=>own.includes(k)&&!L.includes('+'+k));if(!k){MACHI.bag=own.slice().sort(()=>R()-.5);k=MACHI.bag.find(k=>!L.includes('+'+k))}if(!k)break;MACHI.bag=MACHI.bag.filter(q=>q!==k);L[j===2?0:2]='+'+k}
  const mise2=()=>{if(!W.sig2)return W.sig;const v=SIG.f?SIG.f-1:rnd?+(R()<.5):W.zen===undefined?+(R()<.5):1-W.zen;if(!rnd&&!SIG.f)W.zen=v;return v?W.sig2:W.sig};
  L.forEach(k=>k==='sig'?mise2()(B):k[0]==='+'?YARU[k.slice(1)](B,D?2:MACHI.lv[k.slice(1)]):P[k]());C.kinds=L;B.flat(230)}
 C.end=kind==='asa'?C.goal-86:B.x-60;const L=C.land[C.land.length-1];if(L[1]===B.x)L[1]+=kind==='town'?2400:700;else C.land.push([B.x,B.x+700]);if(kind==='town'){const T=naraberu(C,x0+226,x0+1500),e=T.length?T[T.length-1].x+T[T.length-1].w:x0+226;C.deco.push(...T);for(let x=e+10,i=0;x<x0+1500;x+=74+i%3*22,i++)C.deco.push({n:W.deco[i%W.deco.length],x})}C.wy=wy;return C}
