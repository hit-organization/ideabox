/* 「箱の中には、小さな世界がある」（2026-12-24 依頼者と決めたテーマ）。
   足すのは3つだけ：投函口から出入りする動き／箱の中の光／みんなの紙が積もる山。紙の山は保管庫だけ。ほかの部屋は床に数枚（詰め込みすぎない）。
   boxhome.css の箱ホームのときだけ動く。部屋の中身やしくみは index.html のまま。 */
(() => {
  const B = window.IBBox; if (!B || !B.on()) return;
  const H = document.getElementById('bxh'), box = H.querySelector('.bbox'), INSIDE = ['vault', 'club', 'lab', 'arcade'];
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const veil = document.createElement('div'); veil.className = 'bxveil'; document.body.appendChild(veil);
  const still = m => new Promise(z => setTimeout(z, m));
  let seq = 0, runs = [];
  const an = (e, k, o) => { const a = e.animate(k, { fill: 'both', ...o }); runs.push(a); return a.finished.catch(() => { }) };
  const clear = () => { runs.forEach(a => a.cancel()); runs = []; box.classList.remove('dive') };

  /* 投函口のまん中を中心に、箱ごと大きくする */
  const zoom = (from, to, o) => {
    const b = box.getBoundingClientRect(), s = B.slot().getBoundingClientRect();
    box.style.transformOrigin = `${s.left + s.width / 2 - b.left}px ${s.top + s.height / 2 - b.top}px`;
    box.classList.add('dive');
    const dx = innerWidth / 2 - (s.left + s.width / 2), dy = innerHeight * .45 - (s.top + s.height / 2);
    const big = `translate(${dx}px,${dy}px) scale(${Math.max(innerWidth / s.width, innerHeight / s.height) * 1.15})`;
    return an(box, [{ transform: from ? big : 'none' }, { transform: to ? big : 'none' }], o);
  };
  /* 部屋の出入り。swap は画面を入れかえる元の処理（かならず1回よぶ） */
  B.travel = async (r, was, swap) => {
    const n = ++seq; clear();
    if (calm) { swap(); return }
    if (r && !was) {
      const fade = an(veil, [{ opacity: 0 }, { opacity: 0, offset: .55 }, { opacity: 1 }], { duration: 520 });
      zoom(false, true, { duration: 540, easing: 'cubic-bezier(.6,0,.85,.35)' }); await fade;
      if (n !== seq) return;
      swap(); clear();
      const sc = document.querySelector(`#${r} .inbox`); if (sc) an(sc, [{ transform: 'scale(1.18)' }, { transform: 'none' }], { duration: 620, easing: 'cubic-bezier(.15,.7,.3,1)' });
      await an(veil, [{ opacity: 1 }, { opacity: 0 }], { duration: 420, easing: 'ease-out' });
    } else {
      await an(veil, [{ opacity: 0 }, { opacity: 1 }], { duration: 170 }); if (n !== seq) return;
      swap(); clear();
      if (!r) zoom(true, false, { duration: 520, easing: 'cubic-bezier(.15,.65,.3,1)' });
      await an(veil, [{ opacity: 1 }, { opacity: 0 }], { duration: 360 });
      if (!r) await still(170);
    }
    if (n === seq) clear();
  };

  /* ---- 箱の中 ---- */
  const COL = { news: '#efece4', trend: '#fbdfe4', trouble: '#fbe293', ideal: '#fffdf8', other: '#ecdabb' }, INK = '#25211c';
  const WHO = ['gear', 'memo', 'radio'], who = () => WHO[new Date().getDate() % 3];
  const rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
  const papers = () => { try { const S = IB.SAMPLES || [], P = window.IBS && IBS.on ? IBS.pool() : IB.store.get().filter(x => x.kind !== 'drawn' && !x.deleted); return P.concat(S) } catch (e) { return [] } };
  const P = (...a) => a.map(p => p.map(v => v.toFixed(1)).join(',')).join(' ');

  /* 部屋ごとの色：奥の壁・天井・横の壁・床・光の強さ。ゲーム広場は箱の奥なので少し暗い */
  const TONE = { std: ['#dcc5a2', '#bd9f76', '#cdb087', '#d3b78e', .42], arcade: ['#bfa27a', '#9d8059', '#ac8e66', '#b3966d', .2] };
  function room(W, Hh, id) { const [wall, ceil, side, floor, lit] = TONE[id] || TONE.std; /* 壁・床・天井・投函口・光（色の面と細い線だけ） */
    const pc = W > 700, x0 = Math.min(34, W * .03), x1 = W - x0, top = 104, bot = Hh - (!pc && id === 'club' ? 72 : !pc && id === 'lab' ? 34 : Math.min(120, Hh * .15)) /* 床の線が文字を横切らない高さ */, c = W / 2, sw = pc ? 130 : 78, line = `stroke="${INK}" stroke-width="1.6" stroke-linejoin="round"`;
    return `<svg width="${W}" height="${Hh}" viewBox="0 0 ${W} ${Hh}">
     <rect width="${W}" height="${Hh}" fill="${wall}"/>
     <polygon points="${P([0, 0], [W, 0], [x1, top], [x0, top])}" fill="${ceil}"/>
     <polygon points="${P([0, 0], [x0, top], [x0, bot], [0, Hh])}" fill="${side}"/><polygon points="${P([W, 0], [x1, top], [x1, bot], [W, Hh])}" fill="${side}"/>
     <polygon points="${P([0, Hh], [x0, bot], [x1, bot], [W, Hh])}" fill="${floor}"/>
     <polygon points="${P([c - sw * .92, 88], [c + sw * .92, 88], [Math.min(x1, c + W * .4), bot + 34], [Math.max(x0, c - W * .4), bot + 34])}" fill="#fff8e6" opacity="${lit}"/>
     <path d="M0 0L${x0} ${top}V${bot}L0 ${Hh}M${W} 0L${x1} ${top}V${bot}L${W} ${Hh}M${x0} ${top}H${x1}M${x0} ${bot}H${x1}" fill="none" ${line}/>
     <polygon points="${P([c - sw, 66], [c + sw, 66], [c + sw * .92, 88], [c - sw * .92, 88])}" fill="#fffdf4" ${line}/></svg>`;
  }
  function heap(W, L) { /* 紙1枚＝みんなの投稿1枚（見せるのは多くて140枚） */
    const n = Math.min(140, L.length), r = rnd(77), pc = W > 700, cap = Math.max(5, Math.min(Math.floor(W / 34), Math.ceil(n / 2.4))), rows = Math.ceil(n / cap), step = Math.min(15, 78 / Math.max(1, rows)), h = 46 + rows * step; let o = '';
    for (let i = n - 1; i >= 0; i--) {
      const row = Math.floor(i / cap), k = i % cap, squeeze = 1 - row * (pc ? .1 : .055), g = L[(i * 7 + 3) % L.length], span = Math.min(W, cap * 44), x = W / 2 + ((k + .5 + (r() - .5) * .7) / cap - .5) * span * Math.max(.3, squeeze) * 1.04, y = h - 12 - row * step - r() * 7, w = 40 + r() * 12, q = 28 + r() * 8, a = (r() - .5) * 46;
      o += `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${a.toFixed(1)})"><rect x="${(-w / 2).toFixed(1)}" y="${(-q / 2).toFixed(1)}" width="${w.toFixed(1)}" height="${q.toFixed(1)}" rx="2" fill="${COL[(g || {}).genre] || '#fffdf8'}" stroke="${INK}" stroke-width="1.5"/><path d="M${(-w / 2 + 7).toFixed(1)} -5H${(w / 2 - 9).toFixed(1)}M${(-w / 2 + 7).toFixed(1)} 3H${(w / 2 - 18).toFixed(1)}" stroke="${INK}" stroke-width="1.3" opacity=".45"/></g>`;
    }
    return { h, svg: `<svg width="${W}" height="${h}" viewBox="0 0 ${W} ${h}">${o}</svg>` };
  }
  function few(W, L) { /* 床のすみに落ちている数枚（まん中は文字があるので置かない） */
    const r = rnd(31), at = W > 700 ? [[4, 34], [34, 48], [W - 40, 46], [W - 5, 30]] : [[0, 30], [9, 50], [W - 2, 36]]; let o = '';
    at.slice(0, L.length).forEach(([x, y], i) => { o += `<g transform="translate(${x} ${y}) rotate(${((r() - .5) * 50).toFixed(1)}) skewX(-14)"><rect x="-19" y="-11" width="38" height="22" rx="2" fill="${COL[(L[(i * 7 + 3) % L.length] || {}).genre] || '#fffdf8'}" stroke="${INK}" stroke-width="1.5"/><path d="M-13 -3H12M-13 4H4" stroke="${INK}" stroke-width="1.2" opacity=".45"/></g>` });
    return { h: 64, svg: `<svg width="${W}" height="64" viewBox="0 0 ${W} 64">${o}</svg>` };
  }
  /* 段ボール工作の部屋（img/craft。本物の箱の写真から tools/craft.py で作る）。4部屋とも */
  const CRAFT = INSIDE, IMG = {}, load = n => IMG[n] || (IMG[n] = new Promise(z => { const i = new Image(); i.onload = () => z(i); i.onerror = () => z(null); i.src = `img/craft/${n}.webp` }));
  function heapCraft(W, L, el) {
    const n = Math.min(140, L.length), r = rnd(77), pc = W > 700, cap = Math.max(5, Math.min(Math.floor(W / 40), Math.ceil(n / 2.4))), rows = Math.ceil(n / cap), step = Math.min(15, 78 / Math.max(1, rows)), h = 62 + rows * step, D = Math.min(3, devicePixelRatio || 1), P = [];
    for (let i = n - 1; i >= 0; i--) {
      const row = Math.floor(i / cap), k = i % cap, g = (L[(i * 7 + 3) % L.length] || {}).genre, span = Math.min(W, cap * 56);
      P.push([`p_${COL[g] ? g : 'ideal'}${i % 2}`, W / 2 + ((k + .5 + (r() - .5) * .8) / cap - .5) * span * Math.max(.3, 1 - row * (pc ? .1 : .055)) * 1.06, h - 16 - row * step - r() * 8, 60 + r() * 16, (r() - .5) * .95]);
    }
    const c = document.createElement('canvas'); c.width = W * D; c.height = h * D; c.style.cssText = `width:${W}px;height:${h}px;display:block;position:relative`; el.append(c);
    Promise.all(P.map(p => load(p[0]))).then(I => { const x = c.getContext('2d'); P.forEach((p, i) => { if (!I[i]) return; const w = p[3] * 176 / 140, q = w * 132 / 176; x.setTransform(D, 0, 0, D, p[1] * D, p[2] * D); x.rotate(p[4]); x.drawImage(I[i], -w / 2, -q / 2, w, q) }) });
    return h;
  }
  function fewCraft(W, L, el) { /* 床のすみの数枚 */
    const r = rnd(31), at = W > 700 ? [[6, 26], [44, 50], [W - 48, 48], [W - 8, 24]] : [[-2, 26], [10, 52], [W + 1, 34]];
    at.slice(0, L.length).forEach(([x, y], i) => { const g = (L[(i * 7 + 3) % L.length] || {}).genre; el.insertAdjacentHTML('beforeend', `<img src="img/craft/p_${COL[g] ? g : 'ideal'}${i % 2}.webp" alt="" style="position:absolute;width:66px;left:${x - 33}px;top:${y - 25}px;transform:rotate(${((r() - .5) * 50).toFixed(1)}deg)">`) });
    el.style.height = '70px'; return 70;
  }
  /* 季節の飾り（部品屋で買ってつけた人だけ）：天井の、投函口の左右に切り紙をつるす。字とボタンのある所には出さない */
  const season = () => { try { return window.decoNow ? decoNow() : '' } catch (e) { return '' } };
  B.garland = (v, W) => {
    const pc = W > 700, sw = pc ? 112 : W * .18, c = W / 2, n = pc ? 4 : 2, z = pc ? 44 : 34; let l = '', o = '';
    for (const s of [-1, 1]) {
      const a = c + s * (sw + 10), b = pc ? c + s * (sw + 330) : c + s * (W / 2 - 4), y = pc ? 60 : 56;
      l += `<path d="M${a} ${y}Q${(a + b) / 2} ${y + 20} ${b} ${y - 2}"/>`;
      for (let i = 0; i < n; i++) { const t = (i + .5) / n; o += `<img src="img/craft/d_${v}${(i + (s > 0 ? 1 : 0)) % 3}.webp" alt="" style="width:${z}px;left:${(a + (b - a) * t - z / 2).toFixed(1)}px;top:${(y + 40 * t * (1 - t) - 3).toFixed(1)}px;rotate:${(i % 2 ? 6 : -7) * s}deg">` }
    }
    return `<svg width="${W}" height="110" fill="none" stroke="#fffdf8" stroke-width="2">${l}</svg>${o}`;
  };
  function hang(R, s, W) {
    const v = season(), k = v + W; let g = R.querySelector(':scope>.gar'); if ((g ? g.dataset.k : '' + W) === k) return;
    if (g) g.remove(); if (!v) return; g = document.createElement('div'); g.className = 'gar'; g.setAttribute('aria-hidden', 'true'); g.dataset.k = k; g.innerHTML = B.garland(v, W); g.style.opacity = 0; s.after(g);
    Promise.all([...g.querySelectorAll('img')].map(i => i.decode().catch(() => { }))).then(() => { g.style.opacity = 1 }); /* ひもだけ先に見えないように */
  }
  function build(id) {
    const R = document.getElementById(id); if (!R) return; const W = R.clientWidth, Hh = R.clientHeight; if (!W || !Hh) return;
    let s = R.querySelector('.inbox'), f = R.querySelector('.inheap');
    if (!s) { s = document.createElement('div'); s.className = 'inbox'; s.setAttribute('aria-hidden', 'true'); R.prepend(s); f = document.createElement('div'); f.className = 'inheap'; f.setAttribute('aria-hidden', 'true'); R.append(f); R.classList.add('inside') }
    hang(R, s, W);
    const L = papers(), key = [W, Hh, L.length].join(); if (s.dataset.k === key) return; s.dataset.k = key;
    if (CRAFT.includes(id)) {
      R.classList.add('craft'); s.classList.toggle('wide', W > 700); s.innerHTML = ''; if (id !== 'vault') { f.innerHTML = ''; R.style.setProperty('--heap', fewCraft(W, L, f) + 'px'); return }
      f.innerHTML = `<i class="bxai"><img src="img/craft/ai_${who()}.webp" alt=""></i>`;
      const q = heapCraft(W, L, f); f.firstChild.style.bottom = Math.round(q - 40) + 'px'; R.style.setProperty('--heap', q + 'px'); R.style.setProperty('--ai', `url(${new URL(`img/craft/ai_${who()}.webp`, location.href)})`); return;
    }
    s.innerHTML = room(W, Hh, id); const h = id === 'vault' ? heap(W, L) : few(W, L); f.innerHTML = (id === 'vault' ? `<i class="bxmem" style="background-image:url(img/spr_${who()}.webp);bottom:${Math.round(h.h - 34)}px"></i>` : '') + h.svg; R.style.setProperty('--heap', h.h + 'px');
  }
  /* 前に来たときより増えたぶん（多くて3枚）、投函口から紙が降ってくる */
  async function fall(id) {
    const f = document.querySelector(`#${id} .inheap`); if (!f || calm) return; const L = papers(); let was = 0; try { was = +localStorage.getItem('ideabox.inbox') || 0; localStorage.setItem('ideabox.inbox', L.length) } catch (e) { }
    const W = innerWidth, n = Math.min(3, Math.max(0, L.length - was)); await still(650);
    for (let i = 0; i < n; i++) {
      const e = document.createElement('i'); e.className = 'bxfall'; { const g = (L[i] || {}).genre; e.style.backgroundImage = `url(img/craft/p_${COL[g] ? g : 'ideal'}0.webp)` } document.getElementById(id).append(e);
      const x = W / 2 + (i - 1) * 46, y1 = innerHeight - 70, d = [0, 26, -22, 18, 0];
      e.animate(d.map((v, k) => ({ transform: `translate(${x - 24 + v * (k ? 1 : 0)}px,${70 + (y1 - 70) * k / 4}px) rotate(${[-4, 16, -18, 12, -7][k]}deg)`, opacity: k ? 1 : .2, easing: 'ease-in-out' })), { duration: 1500, fill: 'both' }).finished.then(() => { e.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 300, fill: 'both' }).finished.then(() => e.remove()) }).catch(() => e.remove());
      await still(330);
    }
  }
  const inside = () => { const id = location.hash.slice(1); return INSIDE.includes(id) ? id : null };
  B.enter = r => { if (INSIDE.includes(r)) { build(r); if (r === 'vault') fall(r) } };
  let t; const again = () => { clearTimeout(t); t = setTimeout(() => { const r = inside(); if (r) build(r) }, 200) };
  addEventListener('resize', again); addEventListener('ib-store', again); setInterval(again, 15000);
  if (inside()) setTimeout(() => B.enter(inside()), 300);

  /* 引く：AI部員が投函口から顔を出して、紙を押し上げる */
  B.push = () => {
    if (calm) return; const s = B.slot().getBoundingClientRect(), k = Math.min(1, s.width / 150), e = document.createElement('div'); e.className = 'bxpush';
    e.style.cssText = `left:${s.left + s.width / 2 - 40}px;top:${s.top + s.height * .72 - 92 * k}px;height:${92 * k}px`;
    e.innerHTML = `<i class="bxai"><img src="img/craft/ai_${who()}.webp" alt=""></i>`; H.append(e);
    e.firstChild.animate([{ transform: 'translateY(100%)' }, { transform: 'translateY(34%)', offset: .3, easing: 'ease-out' }, { transform: 'translateY(38%)', offset: .75 }, { transform: 'translateY(100%)' }], { duration: 1500, fill: 'both' }).finished.then(() => e.remove()).catch(() => e.remove());
  };
})();
