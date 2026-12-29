// ルールが思った通りに止める・通すかを確かめる（ふだんのテストには入れない）。npm の firebase と @firebase/rules-unit-testing、Firestoreエミュレータ（127.0.0.1:8099）が要る
import {initializeTestEnvironment as I,assertFails as F,assertSucceeds as K} from '@firebase/rules-unit-testing';
import {doc,setDoc,getDoc,getDocs,collection,writeBatch,updateDoc,deleteDoc,query,where,arrayUnion,increment,runTransaction} from 'firebase/firestore';import fs from 'fs';
const e=await I({projectId:'t',firestore:{host:'127.0.0.1',port:8099,rules:fs.readFileSync(process.argv[2]||'firestore.rules','utf8')}});let ok=0,ng=0;
const c=async(n,p)=>{try{await p;ok++;console.log('OK',n)}catch(x){ng++;console.log('NG',n,String(x).slice(0,160))}};
await e.withSecurityRulesDisabled(async x=>{const d=x.firestore();for(const u of['a','b','adm'])await setDoc(doc(d,'members',u),{t:1});await setDoc(doc(d,'admins','adm'),{t:1});await setDoc(doc(d,'meta/admin'),{survey:{on:true,id:'s1'}});
 await setDoc(doc(d,'board/p1'),{by:'u:a',ij:'{}',rx:{},reps:[{by:'u:b',text:'x',t:1}],aiSeen:{}});await setDoc(doc(d,'ideas/i1'),{by:'a',ij:'{}',t:1})});
const [a,b,ad,z]=['a','b','adm','zz'].map(u=>e.authenticatedContext(u).firestore());
const send=(d,u,id,x={},r='s1',m=true)=>{const w=writeBatch(d);w.set(doc(d,'ask',id),{r,a:['すごくいい','部室','とくにない'],x:'',...x});if(m)w.set(doc(d,'askdone',r+'_'+u),{r});return w.commit()};
await c('印なしは送れない',F(send(a,'a','q0',{},'s1',false)));await c('番号付きは送れない',F(send(a,'a','q0',{by:'a'})));await c('長すぎは送れない',F(send(a,'a','q0',{x:'あ'.repeat(201)})));await c('ちがう回は送れない',F(send(a,'a','q0',{},'s2')));
await c('ほかの人の印では送れない',F(send(a,'b','q0')));await c('まだの人の印は無いと読める',K(getDoc(doc(a,'askdone/s1_a')).then(s=>{if(s.exists())throw 1})));
await c('アプリと同じ送り方',K(runTransaction(a,async t=>{t.set(doc(a,'ask','q1'),{r:'s1',a:['まあまあ','工房','とくにない'],x:'よい'});t.set(doc(a,'askdone','s1_a'),{r:'s1'})})));await c('2回目は送れない',F(send(a,'a','q2')));await c('bも送れる',K(send(b,'b','q3')));
// ゲームの感想：asks に並んだ回だけ送れる。アプリの回を止めても、ゲームの回は送れる。3つは別々に1回ずつ
await e.withSecurityRulesDisabled(x=>setDoc(doc(x.firestore(),'meta/admin'),{asks:['c1','b1']},{merge:true}));
await c('知王伝の回に送れる',K(send(a,'a','g1',{},'c1')));await c('知王伝の2回目',F(send(a,'a','g2',{},'c1')));await c('町おこしの回に送れる',K(send(a,'a','g3',{},'b1')));await c('並んでいない回',F(send(a,'a','g4',{},'b0')));
await e.withSecurityRulesDisabled(async x=>{const d=x.firestore(),o=(await getDoc(doc(d,'meta/admin'))).data();await setDoc(doc(d,'meta/admin'),{asks:['b1']});});
await c('アプリの回が無くてもゲームは送れる',K(send(b,'b','g5',{},'b1')));await c('アプリの回が無ければアプリは送れない',F(send(b,'b','g6',{},'s1')));await c('終わった知王伝',F(send(b,'b','g7',{},'c1')));
await e.withSecurityRulesDisabled(async x=>{const d=x.firestore();await setDoc(doc(d,'meta/admin'),{survey:{on:true,id:'s1'}})});
await c('部員は読めない',F(getDocs(query(collection(a,'ask'),where('r','==','s1')))));await c('ほかの人の印は読めない',F(getDoc(doc(a,'askdone/s1_b'))));await c('管理者は読める',K(getDocs(query(collection(ad,'ask'),where('r','==','s1'))).then(s=>{if(s.size!==2)throw 1})));await c('部外者は送れない',F(send(z,'zz','q4')));
await c('反応を足せる',K(updateDoc(doc(b,'board/p1'),{'rx.like':increment(1)})));await c('返信を足せる',K(updateDoc(doc(a,'board/p1'),{reps:arrayUnion({by:'u:a',text:'y',t:2})})));await c('返信は消せない',F(updateDoc(doc(a,'board/p1'),{reps:[]})));await c('返信は書きかえられない',F(updateDoc(doc(a,'board/p1'),{reps:[{by:'u:b',text:'うそ',t:1},{by:'u:a',text:'y',t:2}]})));
await c('前の形のままでは書き直せない（新しい形は rules_anon.mjs）',F(setDoc(doc(a,'ideas/i1'),{by:'a',ij:'{"text":"n"}',genre:'other',t:1})));await c('ほかの人の紙は書き直せない',F(setDoc(doc(b,'ideas/i1'),{by:'b',ij:'{}',t:1})));
const n=new Date(Date.now()+9*36e5),M=n.getUTCFullYear()+'-'+(n.getUTCMonth()+1),open=n.getUTCDate()<25||(n.getUTCDate()===25&&n.getUTCHours()<12);console.log('今',n.toISOString(),'投票中',open);
const v=m=>setDoc(doc(a,'votes',m+'_a'),{m,pid:'p1',by:'a',t:1});await c('今月の票',open?K(v(M)):F(v(M)));await c('リセット後の月の票',open?K(v(M+'-rabc')):F(v(M+'-rabc')));await c('先月の票は不可',F(v('2026-1')));
console.log(ok,ng);await e.cleanup();process.exit(ng?1:0)
