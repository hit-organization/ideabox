export class GoogleAIBackend{}
export const getAI=()=>({});
window.__aiCalls=0;
export const getGenerativeModel=(ai,o)=>({generateContent:async p=>{window.__aiCalls++;window.__aiLast=o;await new Promise(r=>setTimeout(r,600));
 if(o.model==='gemini-4-hydrogen')throw new Error('models/gemini-4-hydrogen is not found');
 return{response:{text:()=>'{"catch": "雨の日だけの秘密基地", "line": "雨の日だけ開く、傘とバイトのシフトを交換できる部室の窓口。", "think": {"who": "急な雨で帰れない学生と、シフトに入れず焦っている学生。どちらも『今日だけ誰か助けて』という気持ち。", "scene": "夕方5時、講義棟の出口で雨宿りしている人が、部室前のホワイトボードで傘を借り、代わりに明日のシフトを1コマ引き受ける。", "how": "傘を借りたら小さな手伝いを1つ返すルール。貸し借りが掲示板に残るので、自然に顔見知りが増える。", "twist": "お金ではなく『手伝い』で払う。雨が降った日だけ開くので、特別感とウワサが生まれる。", "risk": "傘が返ってこない。名前ではなく学籍番号の下4桁と返却期限をメモするだけにして、軽く回す。", "first": "今週の雨予報の日に、部室の前に傘5本とホワイトボードを置いて、何人が使うか数えてみる。"}}',candidates:[{}]}}}});
