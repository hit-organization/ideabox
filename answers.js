/* みんなの答え（2026-12-25 依頼者と決めた流れ）
   お題に答えた紙が1か所に集まる → 1枚ずつ大きく見る → 困りごとを書いた本人だけが「これ、やってみたい」を1枚えらぶ → えらばれた人のホームに知らせ
   ・答え＝「今週のお題で書く」で箱に入った紙（theme がお題と同じ）。名前は出さない／選んだ印は elec/odpick_{週} に紙の番号だけ（1回きり。ルールは今のまま）
   ・答えがまだ無い週は、ホームのお題を押すと今までどおり書く画面へ／先週のお題も、答えがあれば下から見られる */
(() => {
  const B = window.IBBox; if (!B || !B.on() || !window.IB) return;
  const H = document.getElementById('bxh'), note = H.querySelector('.bnote'), K = 'ideabox.odans', calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const get = () => { try { return JSON.parse(localStorage.getItem(K) || '{}') || {} } catch (e) { return {} } }, put = f => { const o = get(); f(o); try { localStorage.setItem(K, JSON.stringify(o)) } catch (e) { } };
  const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt) e.textContent = txt; return e };
  const now = () => weekKey(), prev = () => { const d = new Date(); d.setDate(d.getDate() - 7); return weekKey(d) };
  /* その週のお題と答え。まだ分からない・お題が決まっていない週は null */
  const data = w => { const r = window.IBS && IBS.on && IBS.answers && IBS.answers(w, odQ(w).replace(/\|/g, '')); return r ? { ...r, raw: r.t || odQ(w) } : null };
  const others = d => d.list.filter(a => !a.me).length;

  const page = el('div', 'wdpg anp'); page.setAttribute('role', 'dialog'); page.setAttribute('aria-label', 'みんなの答え'); page.hidden = true; document.body.append(page);
  let week = '', sig = '';
  const hide = () => { page.hidden = true; page.replaceChildren(); week = sig = ''; home() };
  addEventListener('keydown', e => { if (e.key === 'Escape' && !page.hidden && !document.querySelector('.ask.on')) hide() });
  addEventListener('hashchange', () => { if (!page.hidden) hide() });

  function open(w = now()) {
    const d = data(w); if (!d || !d.list.length) return false;
    IB.click && IB.click(); document.getElementById('toast').style.opacity = 0; week = w; sig = ''; page.hidden = false; draw(true); return true;
  }
  function draw(first) {
    const d = data(week); if (!d || !d.list.length) return hide();
    const s = JSON.stringify([week, d.raw, d.mine, d.pick, d.list.map(a => a.id)]); if (s === sig) return; sig = s;
    const old = page.querySelector('.anc'), at = !first && old ? old.children[cur(old)]?.dataset.id : '';
    const cc = week === now(), L = d.list.slice().sort((a, b) => (b.id === d.pick) - (a.id === d.pick) || b.t - a.t);
    const x = el('button', 'wdx', '✕'); x.setAttribute('aria-label', '閉じる'); x.onclick = hide;
    const q = el('h2', 'anq'), T = odLines(d.raw); T.forEach(t => q.append(el('span', '', t))); q.style.setProperty('--n', Math.max(3, ...T.map(t => t.length)));
    const car = el('div', 'anc'); car.tabIndex = 0;
    L.forEach(a => { const c = el('div', 'ani wdp'), p = el('article'); c.dataset.id = a.id; if (a.id === d.pick) c.classList.add('pk'); c.append(p); IB.renderIdea(p, a.x); p.querySelectorAll('.back,.sample,.odtag,.ft,.fai,.fsrc,.fnext,.fdate').forEach(e => e.remove());
      const m = a.id === d.pick ? '「やってみたい」に選ばれました' : a.me ? 'あなたの答え' : ''; if (m) p.append(el('p', 'anm', m)); car.append(c) });
    const n = el('p', 'ann'), go = el('button', 'wdgo'), row = el('div', 'wdr anr');
    const link = (t, f, id) => { const b = el('button', '', t); b.id = id; b.onclick = f; row.append(b) };
    const write = () => { hide(); IB.openOd() }, choose = d.mine && !d.pick && others(d) > 0;
    const paint = () => { const i = cur(car), a = L[i]; n.textContent = L.length > 1 ? `${i + 1} / ${L.length}` : ''; if (choose) go.disabled = !a || a.me };
    if (choose) { go.id = 'anPick'; go.textContent = 'これ、やってみたい'; go.onclick = () => pick(L[cur(car)]); if (cc) link('答えを書く', write, 'anWrite') }
    else if (cc) { go.id = 'anWrite'; go.textContent = '答えを書く'; go.onclick = write } else { go.id = 'anBack'; go.textContent = 'もどる'; go.onclick = hide }
    if (cc) { const o = data(prev()); if (o && o.list.length) link('先週のお題', () => open(prev()), 'anPrev') } else link('今週のお題', () => { if (!open(now())) hide() }, 'anNow');
    let f = 0; car.onscroll = () => { cancelAnimationFrame(f); f = requestAnimationFrame(paint) };
    page.replaceChildren(x, el('p', 'anl', d.mine ? 'あなたの困りごと' : cc ? '今週のお題' : '先週のお題'), q, car, n, el('div', 'wdsp'), go, row); row.hidden = !row.children.length;
    if (at) { const c = [...car.children].find(e => e.dataset.id === at); if (c) car.scrollLeft = c.offsetLeft - (car.clientWidth - c.offsetWidth) / 2 }
    paint(); if (first) { page.scrollTop = 0; if (!calm) car.animate([{ transform: 'translateY(34px)', opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 420, easing: 'cubic-bezier(.2,.9,.3,1)' }) }
    put(o => { (o.seen = o.seen || {})[week] = L.length; if (d.mine) (o.told = o.told || {})[week] = others(d); Object.keys(o.seen).sort().slice(0, -6).forEach(k => delete o.seen[k]) });
  }
  const cur = c => { const m = c.scrollLeft + c.clientWidth / 2; let b = 0, bd = 1e9;[...c.children].forEach((e, i) => { const d = Math.abs(e.offsetLeft + e.offsetWidth / 2 - m); if (d < bd) { bd = d; b = i } }); return b };
  async function pick(a) {
    const w = week; if (!a || a.me || !await ask('この答えを選びますか？', '書いた人に「やってみたい」と届きます。選べるのは1枚だけで、あとから変えられません。', '選ぶ')) return;
    try { await IBS.odaiPick(w, a.id); toast('書いた人に届きます') } catch (e) { console.warn('[IDEA BOX] odpick', e); toast('選べませんでした。もう一度ためしてください。') }
  }

  /* ホーム：お題の下に「答え 3枚」。まだ見ていない答えがあるときは金の点 */
  const cnt = el('em', 'anh'); cnt.hidden = true; note.append(cnt);
  function home() {
    const d = data(now()), n = d ? d.list.length : 0; cnt.hidden = !n; cnt.textContent = n ? `みんなの答え ${n}枚` : ''; cnt.classList.toggle('new', n > ((get().seen || {})[now()] || 0));
    note.setAttribute('aria-label', '今週のお題「' + THEME + '」' + (n ? `みんなの答え ${n}枚` : 'に答える'));
  }
  /* 知らせ：困りごとの人に「答えが届いた」、答えた人に「選ばれた」。ホームにいるときだけ、1つずつ */
  function tell() {
    if (document.hidden || location.hash.length > 1 || !page.hidden || document.querySelector('.stc.on,.ask.on,#pad.on,#reader.on,.gate,.wdpg:not([hidden]),.shop2')) return;
    for (const w of [now(), prev()]) { const d = data(w); if (!d) continue; const o = get(), me = d.list.find(a => a.id === d.pick && a.me);
      if (me && !(o.won || {})[w]) { put(o => { (o.won = o.won || {})[w] = 1 }); toast('あなたの答えが「やってみたい」に選ばれました'); return }
      const n = others(d); if (d.mine && !d.pick && n > ((o.told || {})[w] || 0)) { put(o => { (o.told = o.told || {})[w] = n }); toast(`あなたの困りごとに、答えが${n}枚届いています`); return } }
  }
  const sync = () => { home(); if (!page.hidden) draw() };
  ['ib-odaidb', 'ib-odai', 'ib-ready'].forEach(k => addEventListener(k, sync)); setTimeout(sync, 1500); setInterval(tell, 7000);
  IB.answers = open;
})();
