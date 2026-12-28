/* 知王伝の難しさの計算。games/chioden/nx.js の数字と、神ごとの引き方（HIKI）をそのまま読んで、正答率・答える速さごとの勝率を出す
   使い方：node tools/chio_balance.mjs   （数字やクセを変えたら必ず回す。ふつうの人は1問に約5秒：問題と選択肢で約47文字） */
import fs from 'fs';
const J=fs.readFileSync(new URL('../games/chioden/nx.js',import.meta.url),'utf8');
const HIKI=new Function(J.match(/\/\*HIKI-BEGIN[\s\S]*?\/\*HIKI-END\*\//)[0]+';return HIKI')();
const C={};for(const k of ['PULL','SPEEDP','HASTYP','D0','D1','D2','S1','QTIME','HASTET'])C[k]=+J.match(new RegExp('\\b'+k+'=([.\\d]+)'))[1];
const SLIP=[.09,.15,.22],ORDER=[1,8,5,11,3,7,10,9,6,2,4,0],R=Math.random,NM='ポセ スサ トー ラー アテ アマ アヌ ツク ロキ ハデ オー ゼウ'.split(' ');
const SLOW={3:1.2,7:.8,9:1,6:1,1:.6,0:.6,11:.4};      /* 妨害で読むのが遅れる秒数（見つもり） */
const gs=()=>Math.sqrt(-2*Math.log(1-R()))*Math.cos(6.2832*R());
function play(st,acc,rt,loop){
 let p=0,miss=0,sec=0,all=0,top=0;const g=ORDER[st];
 for(let turn=0;turn<150;turn++){
  const cur=loop?turn%2===1:turn%4===3,d=(C.D0+C.D1*st+C.D2*loop)*(cur?1.6:1),lim=cur&&g===4?C.HASTET:C.QTIME,mul=cur&&g===10?2:1,rr=R();
  let r=Math.max(.35,rt+gs()*rt*.25)+(cur&&rt>1.5?SLOW[g]||0:0);const late=r>lim;r=Math.min(r,lim);
  for(let t=0;t<r;t+=.05){p+=d*HIKI[g]({t,p,turn,all,r:rr})*.05;all+=.05;if(p>=1)return [0,sec+t,turn+1,top]}
  sec+=r;top=Math.max(top,p);
  if(!late&&R()<acc){p-=(r<1?C.HASTYP:C.PULL+C.SPEEDP*(1-r/lim))*mul;miss=0;sec+=.65}
  else{p+=SLIP[Math.min(miss++,2)]*(1+C.S1*st)*(r<1?2:1)*(cur&&g===2?1.6:1)*mul;sec+=2}
  if(p<=-1)return [1,sec,turn+1,top];if(p>=1)return [0,sec,turn+1,top]}
 return [0,sec,150,top]}
const N=600;console.log(C);console.log('　　　　　　　　　　'+NM.join('　'));
for(const [rt,a,l] of [[3,.6,0],[3,.8,0],[5,.6,0],[5,.7,0],[5,.8,0],[5,.9,0],[7,.7,0],[7,.8,0],[7,.9,0],[5,.7,1],[5,.8,1],[.4,.25,0],[1.2,.25,0],[5,.4,0]]){
 const o=ORDER.map((_,s)=>{let w=0,t=0;for(let i=0;i<N;i++){const x=play(s,a,rt,l);w+=x[0];t+=x[1]}return [w/N*100,t/N]});
 console.log(`${l+1}周目 ${rt}秒 正解${a*100}%：`+o.map(x=>x[0].toFixed(0).padStart(4)).join(' ')+`｜${Math.min(...o.map(x=>x[1])).toFixed(0)}〜${Math.max(...o.map(x=>x[1])).toFixed(0)}秒`)}
