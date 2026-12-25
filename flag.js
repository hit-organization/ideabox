/* 困った紙を知らせる（2026-12-25 依頼者と決めた形）
   ・入口は2つ：引いた紙の「…」と、部室の紙のいちばん下。理由を1つえらぶだけ
   ・知らせた紙は、知らせた人の画面から消える（引いた紙はごみ箱へ。返信のことで知らせたときは消さない）
   ・だれが知らせたか・いつかは残さない：知らせ（flag）には紙の番号と理由だけ。1人1回の印（flagdone）は本人しか読めない別の場所
   ・読めるのは管理者だけ。#kanri のいちばん上に並ぶ。ルールは firestore.rules の flag / flagdone */
(() => {
  if (!window.IB || !IB.club) return;
  const W = { bad: '悪口・いやがらせ', name: '名前や個人のこと', rep: '返信に困っている', etc: 'そのほか' }, K = 'ideabox.flagged';
  const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x) e.textContent = x; return e }, esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
  const got = () => { try { return JSON.parse(localStorage.getItem(K) || '{}') || {} } catch (e) { return {} } }, on = () => !!(window.IBS && IBS.on && IBS.flagSend);
  const mark = (c, k, w) => { const o = got(); o[c + '_' + k] = w; localStorage.setItem(K, JSON.stringify(Object.fromEntries(Object.entries(o).slice(-500)))) };
  const page = el('div', 'wdpg svp fgp'); page.hidden = true; page.setAttribute('role', 'dialog'); page.setAttribute('aria-modal', 'true'); page.setAttribute('aria-label', '困った紙を知らせる'); document.body.append(page);
  const hide = () => { page.hidden = true; page.replaceChildren() };
  addEventListener('keydown', e => { if (e.key === 'Escape' && !page.hidden) hide() }); addEventListener('hashchange', hide);

  function open(c, k, reps, after) {
    if (!on() || navigator.onLine === false) return toast('いまは送れません。電波のよい所でためしてください');
    if (got()[c + '_' + k]) return toast('この紙は、もう知らせてあります');
    let w = ''; const x = el('button', 'wdx', '✕'), h = el('h2', 'svq'), L = el('div', 'wdk'), go = el('button', 'wdgo', '知らせる'); x.setAttribute('aria-label', '閉じる'); x.onclick = hide;
    h.append(el('span', '', 'どこが、'), el('span', '', '困りますか？')); go.id = 'fgGo'; go.disabled = true;
    Object.entries(W).filter(([i]) => i !== 'rep' || reps).forEach(([i, t]) => { const b = el('button', '', t); b.dataset.w = i; b.setAttribute('aria-pressed', 'false'); b.onclick = () => { w = i; go.disabled = false; L.querySelectorAll('button').forEach(z => z.setAttribute('aria-pressed', z === b)); IB.click && IB.click() }; L.append(b) });
    go.onclick = async () => {
      go.disabled = true; go.textContent = '送っています';
      let late = false; try { late = await Promise.race([IBS.flagSend(c, k, w).then(() => false), new Promise(r => setTimeout(() => r(true), 8000))]) } catch (e) { console.warn('[IDEA BOX] flag', e); if (!await IBS.flagDone(c, k).catch(() => false)) { if (!go.isConnected) return; go.disabled = false; go.textContent = '知らせる'; return toast('送れませんでした。もう一度ためしてください') } }
      mark(c, k, w); const gone = w !== 'rep'; if (gone) after(); if (page.hidden) return;
      const e = el('h2', 'svq end'), b = el('button', 'wdgo', 'もどる'); b.id = 'fgEnd'; b.onclick = hide; e.append(el('span', '', '知らせました'), el('small', '', late ? '電波が戻ったら、運営に届きます。' : gone ? 'この紙は、あなたの画面ではもう出ません。' : '運営が読んで、確かめます。')); page.replaceChildren(e, b); b.focus({ preventScroll: true });
    };
    page.replaceChildren(x, h, L, el('p', 'svs', '名前は付きません。読むのは運営だけです。'), el('div', 'wdsp'), go); page.hidden = false; page.scrollTop = 0;
  }
  // 引いた紙：自分の「引いた紙」からも、ごみ箱へ移す
  const drawn = i => { const o = i && !i.sample && IB.ownOf(i); return o && o.kind === 'drawn' ? o : null };
  const box = i => { const o = drawn(i); if (o) open('i', o.from || i.id, false, () => { IB.upd(o.id, y => { y.deleted = true; y.delAt = Date.now() }); document.getElementById('rClose').click() }) };
  document.getElementById('tin').addEventListener('click', e => { if (!e.target.closest('#tFlag')) return; e.stopPropagation(); const C = IB.club, id = C.tid(), p = C.board().find(x => x.id === id); if (p) open('b', id, p.reps.some(r => !C.isMe(r.by)), () => document.getElementById('tClose').click()) }, true);

  /* 管理画面：知らせのあった紙 */
  let L = [], busy = 0; const paint = () => { try { dispatchEvent(new Event('ib-admin')) } catch (e) { } };
  const load = async () => { try { L = await IBS.flagRead() } catch (e) { console.warn('[IDEA BOX] flag', e) } row(); paint() };
  const row = () => { const b = document.getElementById('bxFlag'); if (!b) return; b.hidden = !L.length; b.querySelector('i').textContent = L.length + '枚'; try { dispatchEvent(new Event('ib-menu')) } catch (e) { } };
  addEventListener('ib-flags', load); if (window.IBS && IBS.flags && IBS.flags.length) load();
  const adm = () => `<section class="fga"><h3>知らせのあった紙</h3>${!IBS.flagOK ? '<small>新しいルールを貼ると使えます。貼ったあと、この画面を開き直してください。</small>' : !L.length ? '<small>いまはありません。</small>' : L.map((f, i) => { const d = f.idea || {}, t = [d.title, d.q, d.text].filter(Boolean).join('\n');
    return `<div class="fgi" data-i="${i}"><small>${f.c === 'b' ? '部室の紙' : '箱の紙'}・${Object.entries(f.w).map(([w, n]) => esc(W[w] || W.etc) + (n > 1 ? ` ${n}人` : '')).join('、')}</small>${d.mode === 'hand' ? '<div class="fgh"></div>' : `<p>${esc(t || '（字はありません）')}</p>`}${f.reps.length ? `<div class="fgr">${f.reps.map((r, j) => `<div><p>${esc(r.text)}</p><button class="adb red" data-f="rep" data-j="${j}">返信を消す</button></div>`).join('')}</div>` : ''}<div class="adrow"><button class="adb red" data-f="del">紙を消す</button><button class="adb gray" data-f="ok">このまま残す</button></div></div>` }).join('')}</section>`;
  const admOn = R => {
    R.querySelectorAll('.fgi .fgh').forEach(b => { const a = el('article'); b.append(a); IB.renderIdea(a, L[+b.closest('.fgi').dataset.i].idea); a.querySelectorAll('.back,.ft,.odtag').forEach(x => x.remove()) });
    const s = R.querySelector('.fga'); if (s) s.onclick = async e => {
      const b = e.target.closest('[data-f]'); if (!b || busy) return; const f = L[+b.closest('.fgi').dataset.i], a = b.dataset.f, r = a === 'rep' ? f.reps[+b.dataset.j] : null;
      if (a !== 'ok' && !await ask(a === 'del' ? 'この紙を消しますか？' : 'この返信を消しますか？', '全員の画面から消えます。戻せません。', '消す', true)) return;
      busy = 1; b.disabled = true; try { await IBS.flagDo(f, a, r); toast(a === 'ok' ? '残しました。知らせは片づけました' : '消しました') } catch (x) { console.warn(x); toast('できませんでした（ルールを確認）') } busy = 0; load() }
  };
  window.IBFlag = { box, can: i => on() && !!drawn(i), hid: (c, k) => { const w = got()[c + '_' + k]; return !!w && w !== 'rep' }, adm, admOn };
})();
