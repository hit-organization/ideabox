let cbs=[];const U={uid:(window.__UID||'testuid')};
export const getAuth=()=>({});
export const onAuthStateChanged=(a,cb)=>{cbs.push(cb);return()=>{cbs=cbs.filter(x=>x!==cb)}};
export const signInAnonymously=async()=>{setTimeout(()=>cbs.slice().forEach(f=>f(U)),30);return {user:U}};
export const signOut=async()=>{window.__OUT=(window.__OUT||0)+1};
