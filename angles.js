/* 角度カード（2026-12-25 依頼者と決めた流れ）
   書くことが浮かばないとき、紙の左上の「思いつかない」を押すと、問いが1つだけ紙に出る。もう一度押すと、ほかの問い。
   ・自分で押したときだけ出す（勝手に出さない）／問いは紙に書かれない・保存しない／文字で書くときだけ／問いはジャンルごと。1周するまで同じ問いは出ない */
(() => {
  const B = window.IBBox, pad = document.getElementById('pad'), paper = document.getElementById('paper'), t = document.getElementById('tarea'); if (!B || !B.on() || !pad || !paper) return;
  const Q = {
    ideal: ['お金が0円なら？', '小学生が使うなら？', '逆にしたら？', '1日だけ開くなら？', '100人でやるなら？', '1人でやるなら？', '3分で終わるなら？', 'スマホなしでやるなら？', '雨の日だけなら？', '夜だけなら？', 'おばあちゃんが使うなら？', '部室の中だけなら？', 'ゲームにするなら？', '音だけでやるなら？', '10年後なら？', '100円で売るなら？', '何か1つなくすなら？', '面倒な所を遊びにしたら？', '好きな店と合体したら？', 'わざと、だめな案なら？'],
    trouble: ['今日いちばん待った時間は？', '毎週くり返す面倒は？', 'だれかが困っていたことは？', 'あきらめて慣れたことは？', 'お金を払って避けたいことは？', '最近、何を探した？', '朝いちばん嫌なことは？', '言いにくくて黙ったことは？', '2回やり直したことは？', '入学した日に困ったことは？', '雨の日だけ困ることは？', '1人だと困ることは？'],
    news: ['これで困る人は？', 'これで助かる人は？', '広島で起きたら？', '大学の中で起きたら？', '10年前にもあった？', '次に起きることは？', '自分なら、どうする？', '小学生に説明するなら？'],
    trend: ['なぜ、いまはやってる？', '次に来るのは？', '大学でやるなら？', '知らない人に届けるなら？', '逆がはやるなら？', '100円で作るなら？', '親の世代がやるなら？', '10年後も残るのは？']
  };
  const deck = {}, draw = g => { const k = Q[g] ? g : 'ideal', D = deck[k] = deck[k] || []; if (!D.length) { const L = Q[k].slice(), was = q.textContent; for (let i = L.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1));[L[i], L[j]] = [L[j], L[i]] } if (L[L.length - 1] === was) L.unshift(L.pop()); D.push(...L) } return D.pop() };
  const b = document.createElement('button'), q = document.createElement('p'); b.type = 'button'; b.className = 'agb'; b.id = 'agB'; q.className = 'agq'; q.setAttribute('aria-live', 'polite'); paper.append(b, q);
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const set = x => { q.textContent = x; q.hidden = !x; b.textContent = x ? 'ほかの問い' : '思いつかない'; t.style.top = x ? 44 + q.offsetHeight + 'px' : '' };
  b.onpointerdown = e => e.preventDefault(); // 文字を打っている途中でも、キーボードを閉じない
  b.onclick = () => { const g = document.querySelector('#stk .st[aria-pressed=true]'); window.IB && IB.click && IB.click(); set(draw(g ? g.dataset.g : 'ideal')); if (!calm) q.animate([{ transform: 'translateY(-10px)', opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 320, easing: 'cubic-bezier(.2,.9,.3,1)' }); t.focus({ preventScroll: true }) };
  /* 紙をひらき直したら、問いは消す（書きかけの続きのときは残す） */
  let on = false; new MutationObserver(() => { const v = pad.classList.contains('on'); if (v !== on) { on = v; if (v && !t.value) set('') } }).observe(pad, { attributes: true, attributeFilter: ['class'] });
  addEventListener('resize', () => { if (on && !q.hidden) set(q.textContent) }); set('');
})();
