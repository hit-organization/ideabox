/* はじめての案内（2026-12-25 依頼者と決めた形：3枚だけ、1枚に1つ、大きく）
   ・別の説明画面は作らず、ホームの舞台そのもので見せる。空に一言、箱の上に紙。終わるとそのままホームになる
   ・出るのは、合言葉を入れて新しく入った人に1回だけ（sync.js が ideabox.guide を want にする）。読み終わる・とばすと done
   ・もう一度見るとき：左上のメニュー「はじめての案内」
   ・案内のあいだは、出勤カードやお知らせを自動で開かない（html.guiding） */
(() => {
  const X = document.getElementById('bxh'), de = document.documentElement, row = document.getElementById('bxGd'), K = 'ideabox.guide';
  if (!X || !de.classList.contains('sky') || !window.IBBox || !IBBox.on()) return;
  const P = [
    [['思いついたら、', '箱に入れる。'], '名前は出ません。'],
    [['だれかの紙を、', '引いてみる。'], '何が出るかは、引くまでのお楽しみ。'],
    [['部室で、', '話してみる。'], '返事には、AI部員もまざっています。']
  ], calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x) e.textContent = x; return e };
  let G = null, at = 0, an = [], back = null;
  const get = () => { try { return localStorage.getItem(K) } catch (e) { return null } }, set = v => { try { localStorage.setItem(K, v) } catch (e) { } };
  const run = (e, f, o) => { const a = e.animate(f, { fill: 'both', easing: 'cubic-bezier(.3,.7,.3,1)', ...o }); an.push(a); return a };
  const sheet = t => { const p = el('div', 'gdp'); p.append(el('i', '', '例'), el('b', '', t)); return p };

  /* 箱の上の場面。air の下のふち＝箱の口。口より下は切り取るので、紙が箱に入って見える */
  function scene(i, air) {
    an.forEach(a => a.cancel()); an = []; air.replaceChildren(); air.classList.toggle('talk', i === 2);
    const p = sheet(i ? '雨の日だけ、開く店' : '学食の列が、外から見えたら'); air.append(p);
    if (i === 0 && !calm) run(p, [
      { transform: 'translateY(-14%) rotate(-3deg)', opacity: 0 }, { transform: 'none', opacity: 1, offset: .14 }, { transform: 'translateY(-3%) rotate(.6deg)', opacity: 1, offset: .52, easing: 'cubic-bezier(.6,0,.9,.6)' },
      { transform: 'translateY(190%)', opacity: 1, offset: .74 }, { transform: 'translateY(190%)', opacity: 1 }], { duration: 5200, iterations: Infinity });
    if (i === 1 && !calm) { run(p, [{ transform: 'translateY(190%)' }, { transform: 'none' }], { duration: 1300, delay: 350, easing: 'cubic-bezier(.2,.8,.2,1)' }) }
    if (i === 2) { const w = el('div', 'gdw'); air.append(w); ['わかる', 'いっしょに作ろう'].forEach((t, n) => { const r = el('span', 'gdr', t); w.append(r); if (!calm) run(r, [{ transform: 'translateY(16px)', opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 600, delay: 600 + n * 800 }) }) }
  }
  function show(i, dir) {
    at = i; const [T, s] = P[i], h = G.querySelector('.gdt'), last = i === P.length - 1;
    const p = el('p'); p.append(...s.split(/(?<=、)/).map(t => el('span', '', t))); h.replaceChildren(el('small', '', `${i + 1} / ${P.length}`), ...T.map(t => el('b', '', t)), p);
    if (!calm) h.animate([{ opacity: 0, transform: `translateX(${dir * 22}px)` }, { opacity: 1, transform: 'none' }], { duration: 420, easing: 'cubic-bezier(.2,.8,.2,1)' });
    scene(i, G.querySelector('.gda')); G.querySelector('.gdgo').textContent = last ? '最初の1枚を書く' : 'つぎへ'; G.querySelector('.gdl').style.visibility = last ? '' : 'hidden'; G.querySelector('.gdx').hidden = last;
  }
  function end(write) {
    if (!G) return; const g = G; G = null; set('done'); an.forEach(a => a.cancel()); an = [];
    removeEventListener('keydown', keys); de.classList.remove('guiding'); g.style.pointerEvents = 'none';
    const off = () => g.remove(); calm ? off() : g.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 350, fill: 'forwards' }).finished.then(off, off);
    if (write) document.getElementById('postBtn').click(); else if (back && back.isConnected) back.focus({ preventScroll: true });
  }
  const step = d => { const n = at + d; if (n < 0 || n >= P.length) return; IB.click && IB.click(); show(n, d) };
  const keys = e => { if (e.key === 'Escape') end(); else if (e.key === 'ArrowRight') step(1); else if (e.key === 'ArrowLeft') step(-1) };
  function open(from) {
    if (G) return; back = from || null; de.classList.add('guiding');
    G = el('div', 'gde'); G.tabIndex = -1; G.setAttribute('role', 'dialog'); G.setAttribute('aria-modal', 'true'); G.setAttribute('aria-label', 'はじめての案内');
    const x = el('button', 'gdx', 'とばす'), t = el('div', 'gdt'), a = el('div', 'gda'), go = el('button', 'gdgo'), l = el('button', 'gdl', 'あとで');
    t.setAttribute('aria-live', 'polite'); a.setAttribute('aria-hidden', 'true'); x.onclick = l.onclick = () => end();
    go.onclick = async () => {
      if (at < P.length - 1) return step(1);
      const need = () => window.IB_FB && IB_FB.apiKey && !(window.IBS && IBS.on);
      if (need()) { go.disabled = true; go.textContent = '準備しています'; for (let i = 0; i < 40 && need() && G; i++) await new Promise(r => setTimeout(r, 200)); go.disabled = false }
      if (G) end(true);
    };
    let sx = null, sy = 0; G.addEventListener('pointerdown', e => { sx = e.clientX; sy = e.clientY }); G.addEventListener('pointercancel', () => { sx = null });
    G.addEventListener('pointerup', e => { if (sx === null) return; const d = e.clientX - sx, v = e.clientY - sy; sx = null; if (Math.abs(d) > 50 && Math.abs(d) > Math.abs(v) * 1.5) step(d < 0 ? 1 : -1) });
    G.append(x, t, a, go, l); X.after(G); addEventListener('keydown', keys); show(0, 1); G.focus({ preventScroll: true });
  }
  row.hidden = false; row.addEventListener('click', () => { const m = document.querySelector('.bxh .betc'); setTimeout(() => open(m), 0) });
  const first = () => { if (get() === 'want' && !de.classList.contains('gating') && !location.hash) open() };
  addEventListener('ib-newbie', () => { if (get() !== 'want' || location.hash) return; de.classList.add('guiding'); setTimeout(() => { first(); if (!G) de.classList.remove('guiding') }, 80) }); addEventListener('ib-ready', first);
  window.IBGuide = { open };
})();
