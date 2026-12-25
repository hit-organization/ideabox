/* アイデアのその後（2026-12-25 依頼者と決めた流れ：種 → 芽 → 試した → できた）
   ・段を進められるのは、部室にその紙を貼った本人だけ。1段ずつ、もどれない
   ・記録は「段の印 k（g1 芽／g2 試した／g3 できた）を付けた返信」として board の reps に足すだけ。保存の形も、ルールも変えない
   ・種のままの紙には何も出さない（情報を増やさない）。本人にだけ「やってみる」が1つ出る
   ・「できた」まで行った紙は、ホームの空に金色の大きい星として残る（sky.js が IBGrow.done を見る） */
(() => {
  if (!document.documentElement.classList.contains('sky')) return; // 昔の見た目では、ふつうの返信として見える
  const N = ['種', '芽', '試した', 'できた'], isG = r => /^g[123]$/.test(r.k || '') && !String(r.by).startsWith('c:');
  const of = p => (p.reps || []).filter(isG).reduce((m, r) => Math.max(m, +r.k[1]), 0), logs = p => (p.reps || []).filter(isG).sort((a, b) => a.t - b.t);
  const STEP = [
    { go: 'やってみる', q: ['この紙、', 'やってみますか？'], ph: 'まず、何をする？', none: 'やってみます', send: '芽にする', free: true },
    { go: '試したことを書く', q: ['試してみて、', 'どうでしたか？'], ph: 'うまくいかなかったことも、大事な記録です', send: '試した、と残す' },
    { go: 'できた、と報告する', q: ['何が、', 'できましたか？'], ph: 'だれが、どう使っていますか？', send: 'できた、と残す' }
  ], esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`), day = t => { const d = new Date(t); return `${d.getMonth() + 1}月${d.getDate()}日` };
  const C = () => IB.club, el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x) e.textContent = x; return e };
  const page = el('div', 'wdpg gwp'); page.hidden = true; page.setAttribute('role', 'dialog'); page.setAttribute('aria-modal', 'true'); page.setAttribute('aria-label', 'アイデアのその後'); document.body.append(page);
  let wait = ''; // 生まれる前の星（着くまで空に出さない）
  const hide = () => { wait = ''; page.hidden = true; page.replaceChildren() };
  addEventListener('keydown', e => { if (e.key === 'Escape' && !page.hidden) hide() }); addEventListener('hashchange', () => { if (!page.hidden) hide() });

  /* 紙を開いた画面：紙のすぐ下 */
  const html = (p, mine) => {
    const s = of(p), L = logs(p), b = mine && s < 3 ? `<button class="gwb" id="gwB">${STEP[s].go}</button>` : ''; if (!s) return b && `<div class="gww">${b}</div>`;
    return `<div class="gww" data-s="${s}"><ol class="gwt" aria-label="この紙は、いま「${N[s]}」">${N.map((n, i) => `<li${i === s ? ' class="on" aria-current="step"' : i < s ? ' class="ok"' : ''}>${n}</li>`).join('')}</ol>${L.map(r => `<div class="gwl"><small>${N[+r.k[1]]}<i>${day(r.t)}</i></small><p>${esc(r.text)}</p></div>`).join('')}${b}</div>`;
  };
  function ask(pid) {
    const p = C().board().find(x => x.id === pid); if (!p || !C().isMe(p.by)) return; const s = of(p), S = STEP[s]; if (!S) return;
    const x = el('button', 'wdx', '✕'), h = el('h2', 'svq'), t = el('textarea', 'wdt'), go = el('button', 'wdgo', S.send); x.setAttribute('aria-label', '閉じる'); x.onclick = hide;
    h.append(...S.q.map(v => el('span', '', v))); t.id = 'gwT'; t.maxLength = 140; t.placeholder = S.ph; t.setAttribute('aria-label', S.q.join('')); go.id = 'gwGo'; go.disabled = !S.free; t.oninput = () => { go.disabled = !S.free && !t.value.trim() };
    go.onclick = () => {
      const B = C().board(), q = B.find(v => v.id === pid); if (!q || of(q) !== s) { hide(); return C().open(pid) } go.disabled = true;
      q.reps.push({ by: C().me(), text: t.value.replace(/\s+/g, ' ').trim() || S.none, k: 'g' + (s + 1), t: Date.now() }); if (s === 2) wait = q.key || q.id; C().save(B); try { IB.tone('sine', 523, 1046, .5, .04) } catch (e) { }
      C().open(pid); if (s < 2) { hide(); document.querySelector('#tpage .tbody').scrollTo({ top: 0 }); const w = document.querySelector('.gwt .on'); if (w && !matchMedia('(prefers-reduced-motion:reduce)').matches) w.animate([{ opacity: 0, transform: 'translateY(8px)' }, { opacity: 1, transform: 'none' }], { duration: 700, easing: 'cubic-bezier(.2,.8,.2,1)' }); return }
      const e = el('h2', 'svq end'), b = el('button', 'wdgo', '空を見る'); b.id = 'gwSky'; e.append(el('span', '', 'できた。'), el('small', '', 'この紙は、星になって空に残ります。')); page.replaceChildren(e, b); b.focus({ preventScroll: true });
      b.onclick = () => { page.replaceChildren(); page.hidden = true; document.getElementById('tpage').classList.remove('on'); location.hash = ''; setTimeout(() => { const f = window.IBBox && IBBox.born; wait = ''; if (f && !location.hash) f({ ...q.idea, id: q.key || q.id }, ms => new Promise(r => setTimeout(r, ms))) }, 1500) };
    };
    page.replaceChildren(x, h, t, el('p', 'svs', '名前は出ません。部室の、この紙の下に残ります。'), el('div', 'wdsp'), go); page.hidden = false; page.scrollTop = 0; t.focus({ preventScroll: true });
  }
  document.getElementById('tin').addEventListener('click', e => { if (e.target.closest('#gwB')) { e.stopPropagation(); IB.click && IB.click(); ask(C().tid()) } }, true);
  window.IBGrow = { of, isG, html, name: s => N[s], done: () => { try { return C().board().filter(p => of(p) === 3).map(p => ({ ...p.idea, id: p.key || p.id })).filter(x => x.id !== wait) } catch (e) { return [] } } };
})();
