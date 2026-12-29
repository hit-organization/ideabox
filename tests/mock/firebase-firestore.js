// テスト用のにせFirestore（同じページの中だけ）
const S=window.__MOCK=window.__MOCK||{docs:new Map(),ls:[],writes:0};
export const getFirestore=()=>({});
export const collection=(db,...segs)=>({col:segs.join('/')});
export const doc=(a,...segs)=>{if(a&&a.col!==undefined&&!a.id&&segs.length===1)return{col:a.col,id:segs[0],path:a.col+'/'+segs[0]};const col=segs.slice(0,-1).join('/'),id=segs[segs.length-1];return{col,id,path:col+'/'+id}};
export const where=(f,op,v)=>({k:'w',f,op,v});
export const orderBy=(f,d='asc')=>({k:'o',f,d});
export const limit=n=>({k:'l',n});
export const query=(c,...cons)=>({col:c.col,cons});
export const increment=n=>({__inc:n});
export const arrayUnion=(...a)=>({__union:a});
const snapDoc=r=>{const d=S.docs.get(r.path);return {id:r.id,exists:()=>!!d,data:()=>d&&JSON.parse(JSON.stringify(d))}};
const run=q=>{const V=(d,f)=>f.split('.').reduce((o,k)=>o==null?o:o[k],d);let L=[...S.docs.entries()].filter(([p])=>p.startsWith(q.col+'/')&&p.split('/').length===q.col.split('/').length+1).map(([p,d])=>({id:p.split('/').pop(),d}));
 for(const c of q.cons||[]){if(c.k==='w')L=L.filter(x=>{const v=V(x.d,c.f);return c.op==='<'?v<c.v:c.op==='>'?v>c.v:c.op==='>='?v>=c.v:v===c.v});if(c.k==='o')L.sort((a,b)=>((a.d[c.f]||0)-(b.d[c.f]||0))*(c.d==='desc'?-1:1));if(c.k==='l')L=L.slice(0,c.n)}
 const docs=L.map(x=>({id:x.id,data:()=>JSON.parse(JSON.stringify(x.d))}));return {docs,metadata:{fromCache:false},docChanges:()=>docs.map(d=>({type:'added',doc:d}))}};
const fire=()=>setTimeout(()=>S.ls.forEach(l=>{try{l.cb(l.r.id&&!l.r.cons?snapDoc(l.r):run(l.r))}catch(e){console.error(e)}}),5);
export const onSnapshot=(r,cb,er,e2)=>{if(typeof cb!=='function'){cb=er;er=e2}if(window.__OLDRULES&&r.col==='own'){setTimeout(()=>er&&er({code:'permission-denied'}),5);return()=>{}}const l={r,cb};S.ls.push(l);setTimeout(()=>cb(r.id&&!r.cons?snapDoc(r):run(r)),5);return()=>{S.ls=S.ls.filter(x=>x!==l)}};
export const getDoc=async r=>snapDoc(r);
// 本物と同じく、入れ子の配列だけを断る（文字列の中の [[ はよい）
const ireko=v=>Array.isArray(v)?v.some(x=>Array.isArray(x)||ireko(x)):!!v&&typeof v==='object'&&Object.values(v).some(ireko);
export const setDoc=async(r,d,o)=>{if(r.col==='members'&&d.code!==(window.__CODE||'test-aikotoba'))throw new Error('permission-denied');if(r.col==='admins'&&d.code!==(window.__KCODE||'kanri'))throw new Error('permission-denied');if(o&&o.merge&&S.docs.get(r.path))d=Object.assign({},S.docs.get(r.path),d);if(ireko(d))throw new Error('nested array');S.docs.set(r.path,JSON.parse(JSON.stringify(d)));S.writes++;fire()};
export const updateDoc=async(r,up)=>{const d=S.docs.get(r.path);if(!d)throw new Error('no doc');for(const [k,v] of Object.entries(up)){const ks=k.split('.');let o=d;for(let i=0;i<ks.length-1;i++){o[ks[i]]=o[ks[i]]||{};o=o[ks[i]]}const last=ks[ks.length-1];
 if(v&&v.__inc!==undefined)o[last]=(o[last]||0)+v.__inc;else if(v&&v.__union)o[last]=(o[last]||[]).concat(v.__union.filter(x=>!(o[last]||[]).some(y=>JSON.stringify(y)===JSON.stringify(x))));else o[last]=v}
 S.writes++;fire()};
export const deleteDoc=async r=>{S.docs.delete(r.path);S.writes++;fire()};
export const runTransaction=async(db,fn)=>fn({get:async r=>snapDoc(r),set:(r,d)=>{S.docs.set(r.path,JSON.parse(JSON.stringify(d)));S.writes++;fire()},update:(r,d)=>{updateDoc(r,d)},delete:r=>{S.docs.delete(r.path);S.writes++;fire()}});
export const writeBatch=()=>{const L=[];return{set:(r,d)=>L.push(()=>setDoc(r,d)),update:(r,d)=>L.push(()=>updateDoc(r,d)),delete:r=>L.push(()=>deleteDoc(r)),commit:async()=>{if(window.__OLDRULES)throw new Error('permission-denied');for(const f of L)await f()}}};

export const getDocs=async q=>{S.reads=(S.reads||0)+Math.max(1,run(q).docs.length);return run(q)};
// 端末に残す読み方（sync.js の live）。にせ物では、端末の物とサーバーの物はいつも同じ
export const persistentLocalCache=o=>o,persistentMultipleTabManager=()=>({}),initializeFirestore=()=>({});
export const waitForPendingWrites=async()=>{};export const terminate=async()=>{},clearIndexedDbPersistence=async()=>{};
export const getDocsFromCache=async q=>run(q);
export const getDocsFromServer=async q=>{if(window.__OLDRULES&&q.col==='own')throw{code:'permission-denied'};return getDocs(q)};
export const getCountFromServer=async q=>{if(window.__OLDRULES&&q.col==='own')throw{code:'permission-denied'};const n=run({...q,cons:q.cons||[]}).docs.length;return{data:()=>({count:n})}};
