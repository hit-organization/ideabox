/* 町おこし大冒険：町とお店のデータ。
   MONO＝置く物 { 名前(キー): { n:見せる名前, p:値段, m:買える町(0から), jin:住人, f:コマの数, d:1コマの長さ, lit:夜も明るい所[左,下から上へ,幅,高さ], t:1なら建物の札に出す } }
   建物8つ（TATE）は worlds.js。3回まで大きくできて、走る道にも出てくる。キーは端末に残るので変えない。絵は tools/bouken_oka.py と tools/bouken_mise.py（img/m_*.webp。bouken_mise.py の物は明るい所も atlas.json の mono に書く）
   MATI＝町。上から順に、村長の満足度がいっぱいになると次へ行ける */
const NE={inu:80,chari:100,fusen:100,hanabi:120,shashin:120,suberi:150,eki:180,aqua:200},NB=[1,1.5,2.2];
const MONO={
 hana:{n:'花だん',p:20},ki:{n:'木',p:30},bench:{n:'ベンチ',p:30},akari:{n:'街灯',p:40,lit:[[3,-43,10,10]],hi:-38},post:{n:'ポスト',p:40},
 vend:{n:'自動販売機',p:60,i:'vend',lit:[[3,-48,19,25]],hi:-30},chochin:{n:'ちょうちん',p:60,lit:[[4,-34,56,18]],hi:-26},
 ie1:{n:'赤い家',p:60,jin:1,t:1,lit:[[9,-20,13,11]],hi:-14},ie2:{n:'青い家',p:60,jin:1,t:1,lit:[[9,-20,13,11]],hi:-14},ie3:{n:'緑の家',p:60,jin:1,t:1,lit:[[9,-20,13,11]],hi:-14},
 neko:{n:'ねこ',p:40,f:2,d:46},basu:{n:'バス停',p:40},denwa:{n:'電話ボックス',p:80},buranko:{n:'ブランコ',p:90,f:4,d:16},
 pan:{n:'パン屋',p:140,t:1,jin:1},hanaya:{n:'花屋',p:140,t:1,jin:1},kissa:{n:'喫茶店',p:180,t:1,jin:1},sento:{n:'銭湯',p:240,t:1,jin:2},eiga:{n:'映画館',p:320,t:1,jin:2},tokei:{n:'時計台',p:300,t:1},
 yatai0:{n:'りんごあめ',p:120,t:1,i:'yatai0',lit:[[7,-54,78,28]],hi:-40},yatai1:{n:'金魚すくい',p:120,t:1,i:'yatai1',lit:[[7,-54,78,28]],hi:-40},torii:{n:'鳥居',p:150},funsui:{n:'ふん水',p:160,lit:[[12,-44,34,22]]},
 yuki:{n:'雪だるま',p:50,m:1},kamakura:{n:'かまくら',p:120,m:1,jin:1,t:1,lit:[[20,-28,21,28]],hi:-14},onsen:{n:'温泉',p:260,m:1,jin:2,t:1,lit:[[10,-24,7,9],[50,-24,7,9]],hi:-20},
 usagi:{n:'雪うさぎ',p:30,m:1},momi:{n:'もみの木',p:50,m:1},hyou:{n:'氷の白鳥',p:120,m:1},tree:{n:'大きなツリー',p:200,m:1,f:2,d:26},ramen:{n:'ラーメン屋',p:180,m:1,t:1,jin:1},lodge:{n:'ロッジ',p:240,m:1,t:1,jin:2},
 sakura:{n:'桜の木',p:60,m:2},toro:{n:'石どうろう',p:50,m:2,lit:[[8,-23,6,5]],hi:-20},tou:{n:'五重の塔',p:400,m:2,t:1,lit:[[35,-106,7,8],[35,-83,7,8],[35,-60,7,8],[35,-37,7,8],[35,-14,7,8]],hi:-60},
 hashi:{n:'赤い橋',p:120,m:2},koi:{n:'こいのぼり',p:140,m:2,f:3,d:12},dango:{n:'だんご屋',p:170,m:2,t:1,jin:1},shiro:{n:'お城',p:700,m:2,t:1,jin:3},
 yashi:{n:'ヤシの木',p:50,m:3},umi:{n:'海の家',p:220,m:3,jin:1,t:1,lit:[[13,-29,43,13]],hi:-20},toudai:{n:'灯台',p:400,m:3,t:1,lit:[[15,-117,18,16]],hi:-108},kame:{n:'ウミガメ',p:60,m:3,f:2,d:24},para:{n:'パラソル',p:60,m:3},hammock:{n:'ハンモック',p:80,m:3},yacht:{n:'ヨット',p:160,m:3},kori:{n:'かき氷屋',p:170,m:3,t:1,jin:1},hotel:{n:'海のホテル',p:480,m:3,t:1,jin:4},
 kakashi:{n:'かかし',p:40,m:4},wara:{n:'わらの山',p:40,m:4},momiji:{n:'もみじの木',p:60,m:4},kaki:{n:'柿の木',p:70,m:4},soba:{n:'そば屋',p:190,m:4,t:1,jin:1},kaya:{n:'かやぶきの家',p:280,m:4,t:1,jin:2},suisha:{n:'水車小屋',p:380,m:4,t:1,jin:1,f:4,d:9},
 taxi:{n:'タクシー',p:100,m:5},neon:{n:'ネオン',p:120,m:5,f:2,d:30},ilumi:{n:'光る木',p:120,m:5,f:2,d:24},bus:{n:'2階だてバス',p:180,m:5},biru:{n:'高いビル',p:320,m:5,t:1,jin:4},kanran:{n:'観覧車',p:900,m:5,t:1,jin:2,f:16,d:9},denpa:{n:'電波塔',p:1000,m:5,t:1,jin:1}};
/* 金の物：お店では買えない。「今日の道」を5日走るごとと、満足度MAXのあとのお祭りで、上から順に1つずつもらえる。絵は、もとの物を読みこんだあとに金色へぬりかえて作る（game.js） */
const KIN=[['neko','ねこ'],['ki','木'],['usagi','うさぎ'],['kame','カメ'],['torii','鳥居'],['funsui','ふん水'],['tokei','時計台'],['yacht','ヨット'],['tou','五重の塔'],['shiro','お城']].map(([k,n])=>{MONO['kin_'+k]={n:'金の'+n,p:150,kin:k,hi:-18,...(MONO[k].f?{f:MONO[k].f,d:MONO[k].d}:{})};return'kin_'+k}),KIN_HI=5,KIN_MATSURI=4;
/* sora＝空の色（上から下）、oka＝坂の色（奥から手前）、iro＝物にかける色（夜や夕方）、furu＝空からふる物、umi＝海の色、ki＝うしろの木、ie＝うしろの家の絵 */
const MATI=[
 {n:'坂の港町',max:300,yoru:1,yama:['#263059','#1f2850'],oka:['#27395e','#2a4164','#2d486a','#304f70'],ten:['#3a5c7c','#22335a'],iro:'#b4a8d8',umi:['#1d2a58','#18234c','#121b3e']},
 {n:'雪の町',max:450,yoru:1,yama:['#3a4a7c','#4d6296'],oka:['#8da2cf','#9fb3db','#b3c5e8','#c8d7f3'],ten:['#e6eefc','#7c91c2'],iro:'#bcc0ea',umi:['#3a5a92','#2c477c','#203666'],furu:'yuki'},
 {n:'桜の町',max:600,sora:['#5a4a9a','#b46aa8','#f29a94','#ffd2a0'],yama:['#8a5a94','#75508a'],oka:['#5c7a62','#66885f','#74985f','#82a662'],ten:['#a8c878','#4c6a54'],iro:'#ffe2dc',umi:['#e79a9a','#b87a9e','#7c5c94'],furu:'sakura',ki:'sakura'},
 {n:'南の島',max:800,sora:['#2f8ee0','#58b6f0','#96d8f6','#d4f2f4'],yama:['#5fb0c4','#4a9c9c'],oka:['#6cbc6c','#8acb6c','#e8d08e','#f2dfa6'],ten:['#fff2c4','#58a45e'],iro:'#ffffff',umi:['#58d0d8','#30acd0','#1c84bc'],ki:'yashi'},
 {n:'紅葉の里',max:900,sora:['#4a4486','#b0628a','#f49a5c','#ffd884'],yama:['#a8749a','#c06a5e'],oka:['#a86a44','#b47a48','#c08c50','#cc9e5c'],ten:['#f7a03c','#8a5436'],iro:'#ffe6cc',umi:['#d88a6a','#9a6a8a','#5c4a80'],furu:'momiji',ki:'momiji'},
 {n:'夜の都',max:1100,yoru:1,yama:['#2a2a62','#232556'],oka:['#2c2f5e','#323666','#383d70','#40467c'],ten:['#5a62a0','#262a54'],iro:'#c0b4e4',umi:['#2a2468','#1e1a50','#141238'],ie:'biru6'}];
