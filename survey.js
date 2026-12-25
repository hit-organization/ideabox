/* アプリの感想（2026-12-25 依頼者と決めた形：選ぶ＋書きたい人だけ一言）
   ・管理画面（#kanri）で「はじめる」を押すと、左上のメニューに「感想を聞かせて」が出る。1回答えたら消える
   ・1画面に1問だけ。えらぶと次へ進む。最後の一言は、書かなくても送れる
   ・だれの答えかは残さない：答えの紙（ask）には番号も時刻も付けない。「答えた印」（askdone）は別の場所に置き、答えとはつながらない
   ・読めるのは管理者だけ。ルールは firestore.rules の ask / askdone */
(() => {
  const Q = [
    ['IDEA BOX、|どうですか？', ['すごくいい', 'まあまあ', 'いまいち']],
    ['いちばん|使うのは？', ['紙を入れる', '紙を引く', '部室', '工房', 'ゲーム']],
    ['いちばん|直してほしいのは？', ['使い方が分かりにくい', '字や画面が見にくい', '動きが遅い', 'もっと遊びたい', 'とくにない']]
  ], MAX = 200, K = 'ideabox.asked';
  window.IBQ = Q.map(([t, o]) => ({ t: t.replace('|', ''), o }));
  const B = window.IBBox; if (!B || !B.on() || !window.IB) return;
  const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt) e.textContent = txt; return e };
  const now = () => { const s = window.IBS && IBS.on && IBS.adm && IBS.adm.survey; return s && s.on && s.id || '' };
  const done = () => { try { return localStorage.getItem(K) || '' } catch (e) { return '' } }, mark = id => { try { localStorage.setItem(K, id) } catch (e) { } };

  const row = document.getElementById('bxAsk'), page = el('div', 'wdpg svp'); page.setAttribute('role', 'dialog'); page.setAttribute('aria-label', '感想を聞かせて'); page.hidden = true; document.body.append(page);
  const hide = () => { page.hidden = true; page.replaceChildren() };
  addEventListener('keydown', e => { if (e.key === 'Escape' && !page.hidden) hide() }); addEventListener('hashchange', hide);

  let asked = '';
  const menu = () => { const id = now(), v = !!id && done() !== id; if (row.hidden === v) { row.hidden = !v; try { dispatchEvent(new Event('ib-menu')) } catch (e) { } }
    if (v && asked !== id) { asked = id; IBS.surveyDone(id).then(d => { if (d) { mark(id); menu() } }).catch(() => { }) } };
  ['ib-admin', 'ib-ready'].forEach(e => addEventListener(e, menu)); menu();

  let A, text;
  function step(i, back) {
    const last = i === Q.length, x = el('button', 'wdx', '✕'); x.setAttribute('aria-label', '閉じる'); x.onclick = hide;
    const h = el('h2', 'svq'), T = last ? ['ひとこと、', 'あれば'] : Q[i][0].split('|'); T.forEach(t => h.append(el('span', '', t))); h.tabIndex = -1;
    const n = el('p', 'svn', `${i + 1} / ${Q.length + 1}`), body = [], foot = el('div', 'wdr');
    if (last) {
      const t = el('textarea', 'wdt'); t.id = 'svT'; t.maxLength = MAX; t.value = text; t.placeholder = '書かなくても送れます'; t.setAttribute('aria-label', 'ひとこと（書かなくても送れます）'); t.oninput = () => { text = t.value };
      const go = el('button', 'wdgo', '送る'); go.id = 'svGo'; go.onclick = () => send(go);
      body.push(t, el('p', 'svs', '名前は付きません。読むのは運営だけです。'), el('div', 'wdsp'), go);
    } else {
      const k = el('div', 'wdk'); let hit = 0;
      Q[i][1].forEach(o => { const b = el('button', '', o); b.setAttribute('aria-pressed', A[i] === o); b.onclick = () => { if (hit) return; hit = 1; A[i] = o; k.querySelectorAll('button').forEach(c => c.setAttribute('aria-pressed', c === b)); IB.click && IB.click(); setTimeout(() => page.hidden || step(i + 1), 240) }; k.append(b) });
      body.push(k, el('div', 'wdsp'));
    }
    if (i) { const b = el('button', '', '前にもどる'); b.id = 'svB'; b.onclick = () => step(i - 1, 1); foot.append(b) }
    page.replaceChildren(x, n, h, ...body, foot); page.hidden = false; page.scrollTop = 0; h.focus({ preventScroll: true });
    if (!matchMedia('(prefers-reduced-motion:reduce)').matches) [h, body[0]].forEach(e => e.animate([{ opacity: 0, transform: `translateX(${back ? -24 : 24}px)` }, { opacity: 1, transform: 'none' }], { duration: 320, easing: 'cubic-bezier(.2,.9,.3,1)' }));
  }
  async function send(go) {
    const id = now(); if (!id) { hide(); return toast('アンケートは終わりました') }
    go.disabled = true; go.textContent = '送っています';
    try { await IBS.surveySend(id, A.slice(), text.replace(/\s+/g, ' ').trim().slice(0, MAX)) }
    catch (e) { console.warn('[IDEA BOX] survey', e); if (!await IBS.surveyDone(id).catch(() => false)) { go.disabled = false; go.textContent = '送る'; return toast('送れませんでした。もう一度ためしてください') } }
    mark(id); menu(); const x = el('button', 'wdgo', 'もどる'); x.id = 'svEnd'; x.onclick = hide;
    const h = el('h2', 'svq end'); h.append(el('span', '', 'ありがとう'), el('small', '', '次に直すところを、ここから決めます。')); page.replaceChildren(h, x); x.focus({ preventScroll: true }); try { IB.tone && IB.tone('sine', 523, 1046, .5, .04) } catch (e) { }
  }
  row.addEventListener('click', () => { A = []; text = ''; step(0) });
})();
