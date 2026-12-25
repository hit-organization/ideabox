/* 出勤カード（星空の見た目）：連続の日数を1つ大きく、7日分は北斗七星の7つの星（本当の星空）。くわしい記録は「これまでの記録」の中
   日数・ごほうび・休み券の計算は index.html の「出勤タイムカード」のまま。ここは見せ方だけ */
(() => {
  const C = document.getElementById('stc'); if (!C || !document.documentElement.classList.contains('sky')) return;
  /* 北斗七星のあたりの本当の空（img/sky/stars.json：赤経・赤緯・等級・色）。位置・明るさ・色はデータのまま。
     まだ来ていない日の星は、うす雲ごしのように暗い。来ると、その星が本当の明るさになる。印の輪や線は描かない */
  const DIP = [[206.89, 49.31], [200.98, 54.93], [193.51, 55.96], [183.86, 57.03], [178.46, 53.69], [165.46, 56.38], [165.93, 61.75]]; // 柄の先から、1日目〜7日目
  const RD = Math.PI / 180, still = matchMedia('(prefers-reduced-motion:reduce)').matches, cv = document.createElement('canvas'), g = cv.getContext('2d'), back = document.createElement('canvas'); cv.className = 'ngv'; C.append(cv);
  let stars = null, big = [], lit = 0, from = 7, t0 = 0, raf = 0, W = 0, H = 0, D = 1, k = 1;
  const RA0 = 186 * RD, DE0 = 55.6 * RD, COS = Math.cos(.44), SIN = Math.sin(.44); // 7つとも地平線の上に入る傾き
  const proj = (ra, de) => { const a = ra * RD - RA0, d = de * RD, q = Math.sin(DE0) * Math.sin(d) + Math.cos(DE0) * Math.cos(d) * Math.cos(a); if (q < .2) return null; const x = -Math.cos(d) * Math.sin(a) / q, y = -(Math.cos(DE0) * Math.sin(d) - Math.sin(DE0) * Math.cos(d) * Math.cos(a)) / q; return [x * COS - y * SIN, x * SIN + y * COS] };
  const tint = b => { const u = Math.max(0, Math.min(1, (b + .2) / 1.8)); return [Math.round(188 + 67 * Math.min(1, u * 1.7)), Math.round(208 + 22 * Math.min(1, u * 2) - 34 * Math.max(0, u - .5)), Math.round(255 - 105 * Math.max(0, u - .16))] };
  // 星1つ：芯は小さく鋭く、光は外へ急に弱くなる（目とレンズでにじむ形）。e＝明るさ 0〜1
  const dot = (q, x, y, m, col, e) => {
    const f = Math.pow(10, -.4 * (m - 2)) * e, c = col.join(), z = Math.min(1.35, H / 760 + .15), core = Math.min(2, .2 + 1.3 * Math.pow(f, .3)) * z, al = Math.min(1, 1.5 * Math.pow(f, .4)) * Math.min(1, .25 + e);
    if (m < 4.3 && f > .03) { const R = (7 + 24 * Math.pow(f, .5)) * z, h = q.createRadialGradient(x, y, 0, x, y, R); [[0, .5], [.06, .26], [.14, .075], [.3, .02], [.6, .005], [1, 0]].forEach(([p, a]) => h.addColorStop(p, `rgba(${c},${a * Math.min(1, Math.pow(f, .55))})`)); q.fillStyle = h; q.beginPath(); q.arc(x, y, R, 0, 7); q.fill() }
    const h = q.createRadialGradient(x, y, 0, x, y, core * 1.7), w = m < 3.6 ? `255,255,255` : c; h.addColorStop(0, `rgba(${w},${al})`); h.addColorStop(.38, `rgba(${w},${al * .8})`); h.addColorStop(1, `rgba(${c},0)`); q.fillStyle = h; q.beginPath(); q.arc(x, y, core * 1.7, 0, 7); q.fill();
  };
  function lay() {
    const b = c.querySelector('.ngs').getBoundingClientRect(); W = innerWidth; H = innerHeight; D = Math.min(2.5, devicePixelRatio || 1); [cv, back].forEach(v => { v.width = W * D; v.height = H * D });
    const P = DIP.map(s => proj(...s)), x0 = Math.min(...P.map(p => p[0])), x1 = Math.max(...P.map(p => p[0])), y0 = Math.min(...P.map(p => p[1])), y1 = Math.max(...P.map(p => p[1])); k = Math.min(b.width / (x1 - x0), b.height / (y1 - y0));
    const at = (ra, de) => { const p = proj(ra, de); return p && [b.left + b.width / 2 + (p[0] - (x0 + x1) / 2) * k, b.top + b.height / 2 + (p[1] - (y0 + y1) / 2) * k] };
    const q = back.getContext('2d'); q.setTransform(D, 0, 0, D, 0, 0); q.globalCompositeOperation = 'source-over';
    const sky = q.createLinearGradient(0, 0, 0, H * .56); [[0, '#02030a'], [.42, '#060a1c'], [.76, '#101735'], [1, '#232548']].forEach(([p, v]) => sky.addColorStop(p, v)); q.fillStyle = sky; q.fillRect(0, 0, W, H);
    // 目に見えるかどうかの細かい星（奥行き）
    let sd = 11; const r = () => (sd = sd * 16807 % 2147483647) / 2147483647; q.globalCompositeOperation = 'lighter';
    for (let i = 0; i < W * H / 520; i++) { const x = r() * W, y = r() * H * .56, a = .04 + .22 * r() ** 4, u = r(); q.fillStyle = `rgba(${u < .3 ? '255,226,200' : '205,216,255'},${a})`; q.beginPath(); q.arc(x, y, .25 + .25 * r(), 0, 7); q.fill() }
    big = DIP.map(() => null); const txt = ['.ngl', '.ngn b', '.ngn span', '.ngr'].map(s => { const n = c.querySelector(s), z = document.createRange(); z.selectNodeContents(n); return z.getBoundingClientRect() }); // 字の後ろには星を置かない
    (stars || []).forEach(s => { const p = at(s[0], s[1]); if (!p || p[0] < -20 || p[0] > W + 20 || p[1] < -20 || p[1] > H * .58) return; const i = DIP.findIndex(d => Math.abs(d[0] - s[0]) < .012 && Math.abs(d[1] - s[1]) < .012); if (!(i >= 0 && s[2] < 3.6) && txt.some(b => p[0] > b.left - 5 && p[0] < b.right + 5 && p[1] > b.top - 2 && p[1] < b.bottom + 2)) return; const low = Math.max(0, 1 - Math.max(0, p[1] - H * .4) / (H * .2));
      if (i >= 0 && s[2] < 3.6) { if (!big[i]) big[i] = { p, m: Math.min(2.5, s[2]), c: tint(s[3]), h: i * 1.7 }; return } dot(q, p[0], p[1], s[2] + .35, tint(s[3]), low) });
  }
  function draw(t) {
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.drawImage(back, 0, 0); g.setTransform(D, 0, 0, D, 0, 0); g.globalCompositeOperation = 'lighter';
    big.forEach((s, i) => { if (!s) return; const u = still ? 1 : Math.max(0, Math.min(1, (t - t0 - 900 - (lit - from > 1 ? i * 190 : 0)) / 1500)), z = i < from ? 1 : i < lit ? u * u * (3 - 2 * u) : 0, pop = i >= from && i < lit ? .9 * Math.exp(-(((u - .55) / .2) ** 2)) : 0;
      // またたき：空気のゆらぎで、明るさだけがわずかに速く変わる
      const T = t / 1000, tw = still ? 1 : 1 + .09 * Math.sin(T * 5.1 + s.h * 9) * Math.sin(T * 2.3 + s.h) + .05 * Math.sin(T * 11.7 + s.h * 4), e = .08 + .92 * z; dot(g, s.p[0], s.p[1], s.m, s.c, (e + pop) * tw * (z ? 1.55 : 1)) });
  }
  let lt = 0; const loop = t => { raf = 0; if (!C.classList.contains('on') || !cv.isConnected) return; if (t - lt > 32) { lt = t; if (W !== innerWidth || H !== innerHeight) lay(); draw(t) } raf = requestAnimationFrame(loop) };
  const go = async (p, n) => { lit = p; from = n; if (!stars) { try { stars = await (await fetch('img/sky/stars.json')).json() } catch (e) { stars = DIP.map((d, i) => [...d, [1.9, 2.2, 1.8, 3.3, 2.4, 2.3, 1.8][i], i === 6 ? 1.1 : 0]) } } requestAnimationFrame(t => { lay(); t0 = t; draw(t); if (!raf) raf = requestAnimationFrame(loop) }) };
  const c = document.createElement('div'); c.className = 'ngc'; C.append(c); const $ = s => c.querySelector(s);
  c.innerHTML = '<button class="ngx" aria-label="閉じる">✕</button><p class="ngl">連続出勤</p><p class="ngn"><b></b><span>日</span></p><div class="ngs" role="img"></div><p class="ngr" role="status"></p><i class="ngf"></i><button class="ngg"></button><button class="ngm">これまでの記録</button><div class="ngk" hidden></div>';
  const old = id => document.getElementById(id);
  $('.ngx').onclick = () => { if (!$('.ngk').hidden) return rec(false); old('stClose').click() };
  $('.ngg').onclick = () => old('stToday').click();
  const rec = v => { $('.ngk').hidden = !v; c.classList.toggle('rec', v) };
  $('.ngm').onclick = () => { IB.click && IB.click(); rec(true) };
  const got = r => r.gold ? '金の1枚' : r.tk ? 'ガチャ券' : r.gf ? '部員の好物' : `メダル${r.m}枚`;
  window.IBCard = {
    star: () => $('.ngs'),
    paint: ({ o, st, p, fresh, rw, ymd }) => {
      rec(false); $('.ngn b').textContent = st;
$('.ngs').setAttribute('aria-label', `7日のうち${p}日`); $('.ngs').dataset.n = p; go(p, fresh ? p === 7 ? 0 : p - 1 : p);
      $('.ngr').textContent = fresh && rw ? `${got(rw)}をもらいました` : o.gold ? '次の1枚は、金の1枚です' : `あと${7 - p}日で、金の1枚`;
      const g = $('.ngg'), used = o.used === ymd(new Date()); g.disabled = used; g.textContent = used ? '今日の1枚は、また明日' : '今日の1枚を引く';
      const d = new Date(), y = d.getFullYear(), m = d.getMonth(), D = (n, k = '') => `<i class="${k}">${n}</i>`;
      $('.ngk').innerHTML = `<h3>${m + 1}月</h3><div class="ngc7">${[...'日月火水木金土'].map(w => D(w, 'w')).join('')}${D('').repeat(new Date(y, m, 1).getDay())}${Array.from({ length: new Date(y, m + 1, 0).getDate() }, (_, i) => { const k = ymd(new Date(y, m, i + 1)); return D(i + 1, o.days.includes(k) ? o.rest.includes(k) ? 'rs' : 'on' : '') }).join('')}</div><p>通算 <b>${o.days.length}</b>日</p><small>1日休んでも、週に1回だけは<br>連続がつながります${o.rest.length ? `（使った回数 ${o.rest.length}回）` : ''}</small>`;
    }
  };
})();
