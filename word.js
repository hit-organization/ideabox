/* 引いた紙に一言返す（2026-12-24 依頼者と決めた流れ）
   引く → 一言えらぶ・書く → 小さな紙が箱に入る → 書いた人のホームで投函口から紙が出る → 開くと一言が大きく出る
   ・読めるのは紙を書いた人だけ、だれが返したかは出さない／1枚に1人1回／届いた人はその場で消せる／届いたら返した人にメダル+3（1日5回まで。2026-12-26 依頼者と決めた）
   ・はじまりの紙（SAMPLES）は書いた人がいないので返せない
   届いた一言は、開いたときに自分の紙の words に写して残す（保管庫と、つないだ端末にもそろう）。箱ホームのときだけ動く。 */
(() => {
  const B = window.IBBox; if (!B || !B.on() || !window.IB) return;
  const H = document.getElementById('bxh'), top = H.querySelector('.bbox'), rd = document.getElementById('reader'), acts = rd.querySelector('.racts');
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, MAX = 40;
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const on = () => !!(window.IBS && IBS.on && IBS.words), own = id => IB.store.get().find(x => x.id === id && (x.kind || 'mine') !== 'drawn' && !x.deleted);
  const el = (tag, cls, html) => { const e = document.createElement(tag); e.className = cls; e.innerHTML = html || ''; return e };
  const paper = (idea, small) => { const s = el('div', 'wdp' + (small ? ' s' : '')), a = el('article', ''); s.append(a); IB.renderIdea(a, idea); a.querySelectorAll('.back,.sample,.odtag,.ft,.kx,.kxo').forEach(x => x.remove()); return s };
  const page = el('div', 'wdpg'); page.setAttribute('role', 'dialog'); page.hidden = true; document.body.append(page);
  const show = (label, ...kids) => { page.setAttribute('aria-label', label); page.replaceChildren(...kids); page.hidden = false; page.scrollTop = 0 };
  const hide = () => { page.hidden = true; page.replaceChildren() };
  const X = f => { const b = el('button', 'wdx', '✕'); b.setAttribute('aria-label', '閉じる'); b.onclick = f; return b };
  addEventListener('keydown', e => { if (e.key === 'Escape' && !page.hidden) hide() });
  addEventListener('hashchange', hide);

  /* ---- 1 引いた紙の下：大きいボタンは1つ。ほかは小さい字 ---- */
  const main = el('button', 'wdgo'); main.id = 'rSay';
  const more = el('button', 'tb2', '…'); more.id = 'rMore'; more.setAttribute('aria-label', 'そのほか');
  acts.prepend(main); acts.append(more); rd.classList.add('say');
  more.onclick = () => { const i = IB.current, F = window.IBFlag && IBFlag.can(i); IB.moreSheet('この紙のメニュー', [['s', '部室に貼る'], ...(F ? [['f', '困った紙を知らせる']] : [])], k => k === 'f' ? IBFlag.box(i) : document.getElementById('rShare').click()) };
  const can = idea => { const o = idea && IB.ownOf(idea); return on() && idea && !idea.sample && o && o.kind === 'drawn' && !o.said && IBS.canSay(o.from || idea.id) };
  const paint = () => { const c = can(IB.current); main.textContent = c ? '一言返す' : 'もう一枚'; rd.classList.toggle('nosay', !c) };
  main.onclick = () => can(IB.current) ? write(IB.current) : document.getElementById('rAgain').click();
  const was = IB.onReader; IB.onReader = i => { was && was(i); paint() };

  /* ---- 2 一言えらぶ・書く ---- */
  function write(idea) {
    IB.click && IB.click();
    const tm = document.getElementById('toast'); if (tm) tm.style.opacity = 0; // 引いた時の知らせが、この画面の紙にかぶらないように
    const pick = el('div', 'wdk', ['ほしい', 'わたしも困ってる', 'いっしょにやりたい'].map(t => `<button aria-pressed="false">${t}</button>`).join(''));
    const t = el('textarea', 'wdt'); t.id = 'wdT'; t.maxLength = MAX; t.placeholder = `自分の言葉で（${MAX}字まで）`; t.setAttribute('aria-label', t.placeholder);
    const go = el('button', 'wdgo', '箱に入れて届ける'); go.id = 'wdSend'; go.disabled = true;
    const val = () => (pick.querySelector('[aria-pressed=true]')?.textContent || t.value).replace(/\s+/g, ' ').trim().slice(0, MAX);
    const set = b => { pick.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b && b.getAttribute('aria-pressed') !== 'true')); go.disabled = !val() };
    pick.onclick = e => { const b = e.target.closest('button'); if (b) { t.value = ''; set(b) } };
    t.oninput = () => set(null);
    go.onclick = () => { const v = val(); if (v) send(idea, v) };
    show('一言返す', X(hide), paper(idea, true), pick, t, el('div', 'wdsp'), go);
  }

  /* ---- 3 箱に入って届く ---- */
  async function send(idea, v) {
    const o = IB.ownOf(idea), id = o && o.from || idea.id; if (!o || o.said) return hide();
    IB.upd(o.id, x => { x.said = 1 });
    let bad = false; let there = false; const job = IBS.say(id, v).then(() => { there = true }).catch(e => { bad = true; console.warn('[IDEA BOX] say', e); const L = IB.ownOf(idea); if (L) IB.upd(L.id, x => { delete x.said }) });
    hide(); document.getElementById('rClose').click();
    await drop(v); await Promise.race([job, new Promise(z => setTimeout(z, 1500))]);
    job.then(() => { if (!bad) try { IB.medal.add(3, 'word') } catch (e) { } });
    toast(bad ? '届けられませんでした。もう一度ためしてください。' : there ? 'コトン。書いた人に届きます。' : '電波が戻ったら、書いた人に届きます。');
  }
  /* 投函口のふちで切れる窓。中の紙を上下させると、箱に入る・出るように見える */
  function mouth() {
    const s = B.slot().getBoundingClientRect(), b = H.getBoundingClientRect(), w = Math.max(96, Math.min(s.width * .82, 170)), h = Math.max(72, w * .84);
    return { w, h, x: s.left + s.width / 2 - w / 2 - b.left, y: s.top + s.height * .6 - h - b.top };
  }
  const fit = (e, m) => Object.assign(e.style, { left: m.x + 'px', top: m.y + 'px', width: m.w + 'px', height: m.h + 'px', fontSize: Math.min(26, m.w / 5.6) + 'px' });
  async function drop(v) {
    if (calm) return; const m = mouth(), e = el('div', 'wdm go', `<i${v.length > 12 ? ' class="l"' : ''}><u>${esc(v)}</u></i>`); fit(e, m); H.append(e); slip.classList.add('dn');
    await e.firstChild.animate([{ transform: 'translateY(-70px) scale(1.25)', opacity: 0 }, { transform: 'translateY(-34px)', opacity: 1, offset: .42, easing: 'ease-out' }, { transform: 'translateY(-6px)', offset: .62 }, { transform: 'translateY(102%)' }], { duration: 1250, easing: 'ease-in', fill: 'both' }).finished.catch(() => { });
    e.remove(); slip.classList.remove('dn'); B.rattle(); try { IB.thud() } catch (x) { }
  }

  /* ---- 4 書いた人のホーム：投函口から紙が出ている ---- */
  const slip = el('button', 'wdm', '<i></i><b></b>'); slip.id = 'wdSlip'; slip.hidden = true; H.append(slip);
  const wait = () => on() ? IBS.words().filter(w => own(w.k)) : [];
  /* 部室に貼った自分の紙に、部員の返信が付いたら、同じ投函口から知らせる（AI部員の返信では出さない）。
     開いた時刻は端末の中だけに紙ごとに残す（ideabox.repseen）。はじめて動いた日より前の返信は知らせない */
  const RS = 'ideabox.repseen', seen = () => { let o; try { o = JSON.parse(localStorage.getItem(RS)) } catch (e) { } if (!o || !o.t0) { o = { t0: Date.now(), p: {} }; localStorage.setItem(RS, JSON.stringify(o)) } return o };
  const replied = () => { const C = IB.club, o = seen(); if (!C) return []; return C.board().filter(p => !p.sample && C.isMe(p.by)).map(p => ({ id: p.id, r: (p.reps || []).filter(r => !/^c:/.test(r.by) && !C.isMe(r.by) && (r.t || 0) > (o.p[p.id] || o.t0)) })).filter(x => x.r.length) };
  const opened = id => { const C = IB.club, p = C.board().find(x => x.id === id); if (!p || !C.isMe(p.by)) return; const o = seen(), t = Math.max(0, ...(p.reps || []).map(r => r.t || 0)); if (t <= (o.p[id] || o.t0)) return; o.p[id] = t; const live = new Set(C.board().map(x => x.id)); Object.keys(o.p).forEach(k => { if (!live.has(k)) delete o.p[k] }); localStorage.setItem(RS, JSON.stringify(o)); setTimeout(home, 0) };
  window.IBReply = { opened, list: replied };
  const lay = () => { if (!slip.hidden) fit(slip, mouth()) };
  function home() {
    const w = wait().length, rp = w ? [] : replied(), n = w || rp.reduce((k, x) => k + x.r.length, 0), first = slip.hidden && n; slip.hidden = !n; if (!n) return;
    const sky = document.documentElement.classList.contains('sky'); if (!w) { slip.firstChild.innerHTML = sky ? '' : '返信<br>届いた'; slip.lastChild.textContent = sky ? 'あなたの紙に返信' + (n > 1 ? `が${n}つ` : '') : '' } else { slip.firstChild.innerHTML = sky ? '' : n > 1 ? `一言<br>${n}つ届いた` : '一言<br>届いた'; slip.lastChild.textContent = sky ? n > 1 ? `一言が${n}つ届いた` : '一言が届いた' : '' } lay();
    if (first && !calm) slip.firstChild.animate([{ transform: 'translateY(102%)' }, { transform: 'translateY(-4%)', offset: .75, easing: 'ease-out' }, { transform: 'none' }], { duration: 900, easing: 'cubic-bezier(.2,.8,.3,1)' });
  }
  slip.onclick = () => { const w = wait()[0]; if (w) return read(w); const r = replied()[0]; if (r) { IB.click && IB.click(); IB.club.open(r.id, true) } };
  { const f = IB.refresh; IB.refresh = () => { f && f(); setTimeout(home, 60) } }
  ['ib-words', 'ib-store', 'ib-ready', 'ib-pv'].forEach(k => addEventListener(k, () => { home(); if (rd.classList.contains('on')) paint() }));
  addEventListener('resize', lay); addEventListener('hashchange', () => setTimeout(lay, 900)); addEventListener('load', () => setTimeout(home, 300)); setTimeout(home, 1200);

  /* ---- 5 開くと、一言が大きく ---- */
  const grow = x => x.mode === 'text' && !x.title && !x.parts;
  function read(w) {
    IB.click && IB.click();
    IB.upd(w.k, x => { x.words = (x.words || []).filter(y => y.id !== w.id).concat({ id: w.id, x: w.x, t: w.t }).slice(-50) });
    if (w.to) IBS.wordDone(w);
    look(w.k, w.id);
  }
  function look(k, id) {
    const x = own(k), w = x && (x.words || []).find(y => y.id === id); if (!w) return hide();
    const say = el('div', 'wdw', '<b></b>'); say.firstChild.textContent = w.x; say.dataset.s = w.x.length <= 14 ? 1 : 2;
    const go = el('button', 'wdgo', grow(x) ? 'この紙を育てる' : '閉じる'); go.id = 'wdGrow'; go.onclick = () => { hide(); if (grow(x)) raise(k, w.x) };
    const row = el('div', 'wdr'), next = wait().filter(y => y.id !== id)[0];
    const add = (t, f, i) => { const b = el('button', '', t); b.id = i; b.onclick = f; row.append(b) };
    if (next) add('次の一言', () => read(next), 'wdNext'); else if (grow(x)) add('閉じる', hide, 'wdClose');
    let arm = 0; add('消す', e => { if (!arm) { arm = 1; e.target.textContent = 'もう一度押すと消えます'; return } IB.upd(k, y => { y.words = (y.words || []).filter(z => z.id !== id) }); hide(); toast('一言を消しました'); if (document.getElementById('pview').classList.contains('on')) IB.openScrap(k) }, 'wdDel');
    show('届いた一言', X(hide), el('p', 'wdl', 'あなたの紙'), paper(x, true), el('p', 'wdl', 'だれかの一言'), say, el('div', 'wdsp'), go, row);
    if (!calm) say.animate([{ transform: 'translateY(40px) scale(.9)', opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 420, easing: 'cubic-bezier(.2,.9,.3,1.2)' });
  }
  /* 育てる：届いた一言を見ながら、自分の紙を書き直す */
  function raise(k, v) { IB.openScrap(k, null, true); const p = document.querySelector('#pvbody .pvwrap'); if (p) { const n = el('p', 'wdn', '<small>だれかの一言</small><b></b>'); n.lastChild.textContent = v; p.prepend(n) } }

  /* 保管庫で自分の紙を開くと、届いた一言が下にならぶ。押すと大きく出る */
  new MutationObserver(() => {
    const p = document.querySelector('#pvbody .pvwrap'), sh = p && p.querySelector('#vsheet'), memo = p && p.querySelector('#memo'); if (!sh || !memo || p.querySelector('.wdlist')) return;
    const x = IB.scrapId && own(IB.scrapId()); if (!x || !(x.words || []).length) return;
    const l = el('div', 'wdlist'); x.words.slice().reverse().forEach(w => { const b = el('button', 'wdi'); b.textContent = w.x; b.onclick = () => look(x.id, w.id); l.append(b) }); sh.after(l);
  }).observe(document.getElementById('pvbody'), { childList: true });
})();
