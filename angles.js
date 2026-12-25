/* 角度カード（2026-12-25 依頼者と決めた流れ。同じ日「かなり良いから極めたい」で、カードを引く形と、書いた内容に合わせる問いを足した）
   紙の左上を押すと、問いのカードが1枚めくれる。カードを押すか横に払うと、次の1枚。
   ・何も書いていない「思いつかない」＝思いつくための問い（ジャンルごと。お題で書くときは切り口の問い）
   ・書きはじめた「もう一歩」＝書いた物を広げる・深める問い。書いた言葉が入る問いもある（端末の中だけで作る。AI は使わない）
   ・自分で押したときだけ出す（勝手に出さない）／問いは投稿に入らない・保存しない／文字で書くときだけ／1周するまで同じ問いは出ない／たまに神さまの金のカード */
(() => {
  const B = window.IBBox, pad = document.getElementById('pad'), paper = document.getElementById('paper'), t = document.getElementById('tarea'), od = document.getElementById('odai'); if (!B || !B.on() || !pad || !paper) return;
  const Q = {
    ideal: ['お金が0円なら？', '小学生が使うなら？', '逆にしたら？', '1日だけ開くなら？', '100人でやるなら？', '1人でやるなら？', '3分で終わるなら？', 'スマホなしでやるなら？', '雨の日だけなら？', '夜だけなら？', 'おばあちゃんが使うなら？', '部室の中だけなら？', 'ゲームにするなら？', '音だけでやるなら？', '10年後なら？', '100円で売るなら？', '何か1つなくすなら？', '面倒な所を遊びにしたら？', '好きな店と合体したら？', 'わざと、だめな案なら？'],
    trouble: ['今日いちばん待った時間は？', '毎週くり返す面倒は？', 'だれかが困っていたことは？', 'あきらめて慣れたことは？', 'お金を払って避けたいことは？', '最近、何を探した？', '朝いちばん嫌なことは？', '言いにくくて黙ったことは？', '2回やり直したことは？', '入学した日に困ったことは？', '雨の日だけ困ることは？', '1人だと困ることは？'],
    news: ['これで困る人は？', 'これで助かる人は？', '広島で起きたら？', '大学の中で起きたら？', '10年前にもあった？', '次に起きることは？', '自分なら、どうする？', '小学生に説明するなら？'],
    trend: ['なぜ、いまはやってる？', '次に来るのは？', '大学でやるなら？', '知らない人に届けるなら？', '逆がはやるなら？', '100円で作るなら？', '親の世代がやるなら？', '10年後も残るのは？'],
    more: ['だれがいちばん喜ぶ？', 'どうして、まだ無い？', 'いちばん小さく試すなら？', '明日やるなら、最初の1歩は？', 'お金を払うのは、だれ？', 'いやがる人は、だれ？', '1週間使ったら、何が変わる？', 'いちばん大事な所は、どこ？', '名前を付けるなら？', '友だちに、何と言ってすすめる？', '1つ足すなら、何を足す？', '1つ減らすなら、何を減らす？', 'いつ、どこで使う？', '今は、みんなどうしてる？', '失敗するとしたら、なぜ？'],
    pain: ['週に何回ある？', '今は、どうやってしのいでる？', '困っているのは、自分だけ？', 'いちばん困る瞬間は？', '解決したら、何ができる？', 'いつから困ってる？', 'ほかに困っている人は、だれ？', 'いくらなら、払ってでも直したい？', '前に試して、だめだったことは？'],
    word: ['「{k}」が無かったら？', '「{k}」が10倍になったら？', '「{k}」をほかの物に変えたら？', '「{k}」を知らない人に話すなら？', '「{k}」が毎日あったら？', '「{k}」を2人でやるなら？'],
    god: ['スサノオなら、何を壊す？', 'アマテラスなら、だれを照らす？', 'ツクヨミなら、夜に何をする？', '神さまが1つだけ手伝うなら？']
  };
  const deck = {}; let now = '', n = 0, busy = false, swiped = false;
  const take = k => { const D = deck[k] = deck[k] || []; if (!D.length) { const L = Q[k].slice(); for (let i = L.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1));[L[i], L[j]] = [L[j], L[i]] } if (L.length > 1 && L[L.length - 1] === now) L.unshift(L.pop()); D.push(...L) } return D.pop() };
  /* 書いた文から、問いに入れる言葉を1つ（漢字・カタカナのまとまり。長いほうを選ぶ） */
  const NG = /^(今日|明日|昨日|自分|部員|大学|時間|場所|問題|必要|可能|一番|最近|毎日|全部|何か|人|物|事|中|前|後|時|日|年|月|分|円)$/;
  const key = s => { const L = (s.match(/[一-龠々ァ-ヴー]{2,8}/g) || []).filter(w => !NG.test(w) && !/^ー/.test(w)); return L.sort((a, b) => Math.min(b.length, 5) - Math.min(a.length, 5))[0] || '' };
  const wrote = () => t.value.trim().length >= 5, genre = () => { const g = document.querySelector('#stk .st[aria-pressed=true]'); return g ? g.dataset.g : 'ideal' };
  function next() {
    n++; if (n > 4 && Math.random() < .07) return { q: take('god'), r: true };
    if (!wrote()) { const g = genre(); return { q: take(od.getAttribute('aria-pressed') === 'true' || !Q[g] ? 'ideal' : g) } }
    const k = key(t.value); if (k && n % 3 === 0) return { q: take('word').replace('{k}', k) };
    return { q: take(genre() === 'trouble' && od.getAttribute('aria-pressed') !== 'true' ? 'pain' : 'more') };
  }
  const b = document.createElement('button'), c = document.createElement('div'); b.type = 'button'; b.className = 'agb'; b.id = 'agB'; c.className = 'agc'; c.id = 'agC'; c.setAttribute('role', 'button'); c.setAttribute('aria-live', 'polite'); c.hidden = true; paper.append(b, c);
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, face = (x, cls) => { const e = document.createElement('div'); e.className = 'agi' + (cls ? ' ' + cls : ''); e.textContent = x; return e };
  const label = () => { b.textContent = wrote() ? 'もう一歩' : now ? 'ほかの問い' : '思いつかない' }, fit = () => { t.style.top = now ? 46 + c.offsetHeight + 8 + 'px' : '' };
  const clear = () => { now = ''; n = 0; busy = false; c.hidden = true; c.replaceChildren(); fit(); label() };
  async function flip(dir = -1) {
    if (busy) return; const old = c.querySelector('.agi'), x = next(), first = c.hidden; now = x.q; c.hidden = false; c.setAttribute('aria-label', x.q + '（押すと次の問い）'); label(); fit(); window.IB && IB.click && IB.click();
    const f = face(x.q, x.r ? 'r' : ''); if (calm) { c.replaceChildren(f); return }
    busy = true; const back = face('✦', 'b'); f.style.visibility = 'hidden'; c.prepend(f); c.prepend(back);
    if (first) c.animate([{ transform: 'translateY(-26px)', opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 200, easing: 'ease-out' });
    if (old) { old.style.zIndex = 4; old.animate([{ transform: old.style.transform || 'none', opacity: 1 }, { transform: `translateX(${dir * 115}%) rotate(${dir * 7}deg)`, opacity: 0 }], { duration: 190, easing: 'ease-in', fill: 'forwards' }) }
    const end = () => { c.replaceChildren(f); f.style.visibility = ''; busy = false };
    try {
      await back.animate([{ transform: 'rotateY(0)' }, { transform: 'rotateY(0)', offset: .35 }, { transform: 'rotateY(-90deg)' }], { duration: old ? 190 : 270, easing: 'ease-in', fill: 'forwards' }).finished;
      f.style.visibility = ''; back.remove(); if (x.r) try { IB.charin && IB.charin() } catch (e) { }
      await f.animate([{ transform: 'rotateY(90deg)' }, { transform: 'rotateY(-7deg)', offset: .75 }, { transform: 'none' }], { duration: 210, easing: 'ease-out' }).finished } catch (e) { }
    if (now === x.q) end();
  }
  b.onpointerdown = e => e.preventDefault(); // 文字を打っている途中でも、キーボードを閉じない
  b.onclick = () => { flip(); t.focus({ preventScroll: true }) };
  /* カードを押す・横に払う */
  let sx = null, sy = 0; c.addEventListener('pointerdown', e => { e.preventDefault(); sx = e.clientX; sy = e.clientY; swiped = false; try { c.setPointerCapture(e.pointerId) } catch (x) { } });
  c.addEventListener('mousedown', e => e.preventDefault());
  c.addEventListener('pointermove', e => { if (sx === null || busy) return; const d = e.clientX - sx, f = c.querySelector('.agi'); if (Math.abs(d) > 6) swiped = true; if (f && swiped) f.style.transform = `translateX(${d}px) rotate(${d / 22}deg)` });
  const up = e => { if (sx === null) return; const d = e.clientX - sx, f = c.querySelector('.agi'); sx = null; if (e.type === 'pointercancel' || (swiped && Math.abs(d) < 44)) { if (f) f.style.transform = ''; return } if (busy) return; flip(d > 0 && swiped ? 1 : -1); t.focus({ preventScroll: true }) };
  c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up);
  t.addEventListener('input', label);
  /* 紙をひらき直したら、カードはしまう（書きかけの続きのときは残す） */
  let on = false; new MutationObserver(() => { const v = pad.classList.contains('on'); if (v !== on) { on = v; if (v) { if (!t.value) clear(); else label() } } }).observe(pad, { attributes: true, attributeFilter: ['class'] });
  addEventListener('resize', () => { if (on) fit() }); clear();
})();
