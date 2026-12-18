export class GoogleAIBackend{}
export const getAI=()=>({});
window.__aiCalls=0;
export const getGenerativeModel=(ai,o)=>({generateContent:async p=>{window.__aiCalls++;window.__aiLast=o;await new Promise(r=>setTimeout(r,600));
 if(o.model==='gemini-4-hydrogen')throw new Error('models/gemini-4-hydrogen is not found');
 return{response:{text:()=>'{"catch":"雨の日だけの秘密基地","pitch":"雨が降った日だけ開く、傘と交代シフトの交換所。濡れた靴のままふらっと寄れて、帰りには誰かのバイトを代わってあげてる、みたいな。梅雨の大学で絶対ウワサになるやつ。"}',candidates:[{}]}}}});
