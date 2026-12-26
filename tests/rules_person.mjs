// 1人ひとりの物が分かれているかの確かめ（準備は rules_check.mjs と同じ。ふだんのテストには入れない）
import {initializeTestEnvironment as I,assertFails as F,assertSucceeds as K} from '@firebase/rules-unit-testing';
import {doc,setDoc,getDoc,getDocs,collection,updateDoc,deleteDoc,arrayUnion} from 'firebase/firestore';import fs from 'fs';
const e=await I({projectId:'person',firestore:{host:'127.0.0.1',port:8099,rules:fs.readFileSync(process.argv[2]||'firestore.rules','utf8')}});let ok=0,ng=0;
const c=async(n,p)=>{try{await p;ok++}catch(x){ng++;console.log('NG',n,String(x).slice(0,300))}};
// a と a2 は同じ人（つないだ2台）、b は別の人、adm は管理者、z は合言葉を通っていない人
await e.withSecurityRulesDisabled(async x=>{const d=x.firestore(),s=(p,v)=>setDoc(doc(d,p),v);for(const u of['a','b','adm'])await s('members/'+u,{t:1});await s('members/a2',{t:1,pid:'a'});await s('people/a',{uids:['a','a2']});await s('admins/adm',{t:1});
 await s('pv/a/i/k1',{ij:'{}',u:1});await s('pv/a/i/_medal',{ij:'{}',u:1});await s('ideas/ia',{ij:'{}',genre:'other',t:1});await s('own/i_ia',{p:'a',c:'i',k:'ia'});await s('chars/ca',{name:'x',t:1});await s('own/c_ca',{p:'a',c:'c',k:'ca'});await s('board/ba',{by:'n:aaaaaaaaaaaa',ij:'{}',rx:{},reps:[],aiSeen:{},t:1});await s('own/b_ba_n:aaaaaaaaaaaa',{p:'a',c:'b',k:'ba',w:'n:aaaaaaaaaaaa'})});
const [a,a2,b,ad,z]=['a','a2','b','adm','z'].map(u=>e.authenticatedContext(u).firestore());
for(const [n,d] of[['本人',a],['本人の2台目',a2]]){await c(n+'：保管庫を読む',K(getDocs(collection(d,'pv/a/i'))));await c(n+'：保管庫に書く',K(setDoc(doc(d,'pv/a/i/n'),{ij:'{}',u:2})));await c(n+'：自分の印を読む',K(getDoc(doc(d,'own/i_ia'))))}
for(const [n,d] of[['別の人',b],['管理者',ad],['合言葉なし',z]]){await c(n+'：保管庫は読めない',F(getDocs(collection(d,'pv/a/i'))));await c(n+'：メダルは読めない',F(getDoc(doc(d,'pv/a/i/_medal'))));await c(n+'：保管庫に書けない',F(setDoc(doc(d,'pv/a/i/k1'),{ij:'{"x":1}',u:9})));await c(n+'：保管庫を消せない',F(deleteDoc(doc(d,'pv/a/i/k1'))));await c(n+'：だれの紙かは読めない',F(getDoc(doc(d,'own/i_ia'))));await c(n+'：人の一覧は読めない',F(getDoc(doc(d,'people/a'))));await c(n+'：入った記録は読めない',F(getDoc(doc(d,'members/a'))))}
await c('別の人：書き直せない',F(setDoc(doc(b,'ideas/ia'),{ij:'{"x":1}',genre:'other',t:1})));await c('別の人：紙を消せない',F(deleteDoc(doc(b,'ideas/ia'))));await c('別の人：キャラを消せない',F(deleteDoc(doc(b,'chars/ca'))));await c('別の人：掲示板から消せない',F(deleteDoc(doc(b,'board/ba'))));
await c('別の人：自分の端末だと言い張れない',F(updateDoc(doc(b,'people/a'),{uids:arrayUnion('b')})));await c('別の人：コードなしで同じ人になれない',F(updateDoc(doc(b,'members/b'),{pid:'a',lc:'NONE-0000'})));await c('別の人：前の端末だと言い張れない',F(updateDoc(doc(b,'members/b'),{prev:['a'],xc:'NONE-0000'})));
await c('本人の2台目：紙を消せる',K(deleteDoc(doc(a2,'ideas/ia'))));
console.log(ng?'NG あり '+ng:'通った '+ok);console.log(ok+' '+ng);await e.cleanup();process.exit(ng?1:0)
