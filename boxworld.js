/* 「箱の中には、小さな世界がある」（2026-12-24 依頼者と決めたテーマ）。
   投函口から出入りする動きと、箱の中の光だけ（紙の山と床の紙は、字に重なって読みにくいので外した）。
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
  const COL = { news: '#efece4', trend: '#fbdfe4', trouble: '#fbe293', ideal: '#fffdf8', other: '#ecdabb' };
  const WHO = ['gear', 'memo', 'radio'], who = () => WHO[new Date().getDate() % 3];
  const papers = () => { try { const S = IB.SAMPLES || [], P = window.IBS && IBS.on ? IBS.pool() : IB.store.get().filter(x => x.kind !== 'drawn' && !x.deleted); return P.concat(S) } catch (e) { return [] } };
  /* 季節の飾り（部品屋で買ってつけた人だけ）：天井の、投函口の左右に切り紙をつるす。字とボタンのある所には出さない */
  const season = () => { try { return window.decoNow ? decoNow() : '' } catch (e) { return '' } };
  B.garland = (v, W) => {
    const pc = W > 700, sw = pc ? 112 : W * .18, c = W / 2, n = pc ? 4 : 2, z = pc ? 44 : 34; let l = '', o = '';
    for (const s of [-1, 1]) {
      const a = c + s * (sw + 10), b = pc ? c + s * (sw + 330) : c + s * (W / 2 - 4), y = pc ? 60 : 56;
      l += `<path d="M${a} ${y}Q${(a + b) / 2} ${y + 20} ${b} ${y - 2}"/>`;
      for (let i = 0; i < n; i++) { const t = (i + .5) / n; o += `<img src="${gp()}d_${v}${(i + (s > 0 ? 1 : 0)) % 3}.webp" alt="" style="width:${z}px;left:${(a + (b - a) * t - z / 2).toFixed(1)}px;top:${(y + 40 * t * (1 - t) - 3).toFixed(1)}px;rotate:${(i % 2 ? 6 : -7) * s}deg">` }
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
    let s = R.querySelector('.inbox');
    if (!s) { s = document.createElement('div'); s.className = 'inbox'; s.setAttribute('aria-hidden', 'true'); R.prepend(s); R.classList.add('inside', 'craft') }
    hang(R, s, W);
  }
  /* 前に来たときより増えたぶん（多くて3枚）、投函口から紙が降ってくる */
  async function fall(id) {
    if (calm || document.querySelector('#vout .empty')) return; const L = papers(); let was = 0; try { was = +localStorage.getItem('ideabox.inbox') || 0; localStorage.setItem('ideabox.inbox', L.length) } catch (e) { }
    const W = innerWidth, n = Math.min(3, Math.max(0, L.length - was)); await still(650); if (document.querySelector('#vout .empty')) return;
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

  /* 紙が開いた瞬間：同じ色の紙きれが、紙のうしろからはじける */
  B.burst = (g, cat) => {
    const R = document.getElementById('reader'), P = document.getElementById('sheet'); if (calm || !R || !P) return;
    P.animate([{ scale: '.93' }, { scale: '1.03', offset: .55 }, { scale: '1' }], { duration: 380, easing: 'ease-out' });
    const b = P.getBoundingClientRect(), c = { trouble: '#ffd23e', trend: '#ff9fb8', news: '#b9d6ec', other: '#e3bd8b', ideal: '#fff' }[g] || '#fff', C = cat >= 3 ? ['#ffd23e', '#ffe48a', '#fff'] : [c, c, '#fff', '#d8402f'], D = document.createElement('div');
    D.className = 'bxbits'; D.setAttribute('aria-hidden', 'true'); R.prepend(D); let last;
    for (let i = 0, n = cat >= 2 ? 44 : 28; i < n; i++) {
      const e = document.createElement('i'), a = Math.random() * 6.283, w = 9 + Math.random() * 13, x = b.left + b.width / 2 + Math.cos(a) * b.width * .38, y = b.top + b.height / 2 + Math.sin(a) * b.height * .38, d = 90 + Math.random() * 150, t = Math.random() * 720 - 360;
      e.style.cssText = `width:${w}px;height:${w * (.5 + Math.random() * .5)}px;background:${C[i % C.length]}`; D.append(e);
      last = e.animate([{ transform: `translate(${x}px,${y}px) rotate(0)`, opacity: 1, easing: 'cubic-bezier(.1,.8,.4,1)' }, { transform: `translate(${x + Math.cos(a) * d}px,${y + Math.sin(a) * d - 30}px) rotate(${t * .7}deg)`, opacity: 1, offset: .4, easing: 'ease-in' }, { transform: `translate(${x + Math.cos(a) * d * 1.25}px,${y + Math.sin(a) * d + innerHeight * .4}px) rotate(${t}deg)`, opacity: 0 }], { duration: 1100 + Math.random() * 500, fill: 'both' });
    }
    setTimeout(() => D.remove(), 1700);
  };

  /* 部屋の大きい絵は、ホームにいるあいだに先に読んでおく（開いた瞬間に絵が無い、を防ぐ） */
  // 星空の会場では、部屋で本当に出る絵だけを先に読む（前は使わない段ボールの絵を650KB読んでいた）
  const early = () => IBLook.sky ? ['stage', 'seats', 'm/lab', 'm/lev_up', 'm/needle', 'm/lab_btn', 'm/capsule', 'm/ui_shelf', 'm/merchant', 'm/bell', 'm/shop_shelf', 'm/shop_tag'].forEach(n => { new Image().src = `img/sky/${n}.webp` }) : ['cab', 'lab', 'lev_up', 'needle', 'capsule', 'lab_btn', 'pap_s', 'ui_shelf', 'mroom_' + ((h => h >= 23 || h < 6)(new Date().getHours()) ? 'night' : 'day'), 'merchant', 'bell', 'shop_shelf', 'shop_tag', 'disc', 'ai_gear', 'ai_memo', 'ai_radio', 'tc_rec'].forEach(n => { new Image().src = `img/craft/${n}.webp` });
  const soon = () => setTimeout(early, 1500); document.readyState === 'complete' ? soon() : addEventListener('load', soon);
})();
