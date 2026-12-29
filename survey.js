/* アプリの感想（2026-12-25 依頼者と決めた形：選ぶ＋書きたい人だけ一言）
   ・管理画面（#kanri）で「はじめる」を押すと、左上のメニューに「感想を聞かせて」が出る。1回答えたら消える
   ・1画面に1問だけ。えらぶと次へ進む。最後の一言は、書かなくても送れる
   ・だれの答えかは残さない：答えの紙（ask）には番号も時刻も付けない。「答えた印」（askdone）は別の場所に置き、答えとはつながらない
   ・読めるのは管理者だけ。ルールは firestore.rules の ask / askdone
   ・知王伝と町おこし大冒険は、別々の回（2026-12-29）。3つとも別々に始める・終わる・見る */
(() => {
  /* 質問は、使う人が思い出しやすい順：また使いたいか → 具体的にどれか → 困ったこと。最後の一言だけ自由。1つの答えは30字まで（ルール） */
  const ALL = {
    app: { n: 'IDEA BOX', q: [
      ['また、|開きたいですか？', ['毎日でも', 'ときどき', 'もういいかな']],
      ['いちばん|楽しいのは？', ['紙を入れる', '紙を引く', '部室で話す', '工房で作る', 'ゲーム', 'まだない']],
      ['紙を入れるとき、|困ることは？', ['何を書くか思いつかない', '書くのがめんどう', 'だれかに分かりそうで心配', '反応がなくてさみしい', 'とくにない']]
    ], w: '直してほしい所、ほしい物など' },
    chio: { n: '知王伝', q: [
      ['知王伝、|おもしろかった？', ['すごく', 'まあまあ', 'あまり']],
      ['問題の|むずかしさは？', ['むずかしすぎる', 'ちょうどいい', 'かんたんすぎる']],
      ['いちばん|直してほしいのは？', ['連打がつかれる', '字が読みにくい', 'ルールが分かりにくい', '1回が長い', 'とくにない']]
    ], w: '問題のまちがい、ほしい物など' },
    bouken: { n: '町おこし大冒険', q: [
      ['町おこし大冒険、|おもしろかった？', ['すごく', 'まあまあ', 'あまり']],
      ['もっと|ほしいのは？', ['走るコース', '町に置く物', '新しい町', 'みんなと比べる', '今のままでいい']],
      ['いちばん|直してほしいのは？', ['ボタンが押しにくい', '速すぎる', '何をするのか分からない', 'お金がたまりにくい', 'とくにない']]
    ], w: '直してほしい所、ほしい物など' }
  }, MAX = 200, KEY = { app: 'ideabox.asked', chio: 'ideabox.asked.chio', bouken: 'ideabox.asked.bouken' };
  window.IBQ = Object.fromEntries(Object.entries(ALL).map(([k, v]) => [k, { n: v.n, q: v.q.map(([t, o]) => ({ t: t.replace('|', ''), o })) }]));
  const B = window.IBBox; if (!B || !B.on() || !window.IB) return;
  const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt) e.textContent = txt; return e };
  /* いま集めている回の番号。アプリは adm.survey、ゲームは adm.gs.{chio|bouken}（ルールは adm.asks に並んだ番号だけ受け取る） */
  const now = k => { const a = window.IBS && IBS.on && IBS.adm || {}, s = k === 'app' ? a.survey : (a.gs || {})[k]; return s && s.on && s.id || '' };
  const done = k => { try { return localStorage.getItem(KEY[k]) || '' } catch (e) { return '' } }, mark = (k, id) => { try { localStorage.setItem(KEY[k], id) } catch (e) { } };

  const row = document.getElementById('bxAsk'), page = el('div', 'wdpg svp'); page.setAttribute('role', 'dialog'); page.setAttribute('aria-label', '感想を聞かせて'); page.hidden = true; document.body.append(page);
  const hide = () => { page.hidden = true; page.replaceChildren() };
  addEventListener('keydown', e => { if (e.key === 'Escape' && !page.hidden) hide() }); addEventListener('hashchange', hide);

  const asked = {}, PLAY = { chio: 'chiouden.nx.v1', bouken: 'ideabox.bouken' };
  /* まだ答えていない回か。はじめて見た回は、ほかの端末で答えていないかも確かめる */
  const live = k => { const id = now(k), v = !!id && done(k) !== id; if (v && asked[k] !== id) { asked[k] = id; IBS.surveyDone(id).then(d => { if (d) { mark(k, id); menu() } }).catch(() => { }) } return v };
  const menu = () => { const v = live('app'); if (row.hidden === v) { row.hidden = !v; try { dispatchEvent(new Event('ib-menu')) } catch (e) { } } try { dispatchEvent(new Event('ib-ask')) } catch (e) { } };
  /* ゲームの感想は、遊んだことのある人にだけ、ゲーム広場の説明の場所に出す */
  window.IBAsk = { game: k => { let p = 0; try { p = !!localStorage.getItem(PLAY[k]) } catch (e) { } return !!(PLAY[k] && p) && live(k) }, open: k => { kind = k; A = []; text = ''; step(0) } };
  let A, text, kind = 'app';
  function step(i, back) {
    const Q = ALL[kind].q;
    const last = i === Q.length, x = el('button', 'wdx', '✕'); x.setAttribute('aria-label', '閉じる'); x.onclick = hide;
    const h = el('h2', 'svq'), T = last ? [(kind === 'app' ? 'アプリ' : ALL[kind].n) + 'を', '良くするために'] : Q[i][0].split('|'); T.forEach(t => h.append(el('span', '', t))); h.tabIndex = -1;
    const n = el('p', 'svn', `${i + 1} / ${Q.length + 1}`), body = [], foot = el('div', 'wdr');
    if (last) {
      const t = el('textarea', 'wdt'); t.id = 'svT'; t.maxLength = MAX; t.value = text; t.placeholder = ALL[kind].w; t.setAttribute('aria-label', '自由に書く（書かなくても送れます）'); t.oninput = () => { text = t.value };
      const go = el('button', 'wdgo', '送る'); go.id = 'svGo'; go.onclick = () => send(go);
      body.push(t, el('p', 'svs', '書かなくても送れます。名前は付きません。'), el('div', 'wdsp'), go);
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
    const k = kind, id = now(k); if (!id) { hide(); return toast('アンケートは終わりました') }
    go.disabled = true; go.textContent = '送っています';
    try { await IBS.surveySend(id, A.slice(), text.replace(/\s+/g, ' ').trim().slice(0, MAX)) }
    catch (e) { console.warn('[IDEA BOX] survey', e); if (!await IBS.surveyDone(id).catch(() => false)) { go.disabled = false; go.textContent = '送る'; return toast('送れませんでした。もう一度ためしてください') } }
    mark(k, id); menu(); const x = el('button', 'wdgo', 'もどる'); x.id = 'svEnd'; x.onclick = hide;
    const h = el('h2', 'svq end'); h.append(el('span', '', 'ありがとう'), el('small', '', '次に直すところを、ここから決めます。')); page.replaceChildren(h, x); x.focus({ preventScroll: true }); IB.snd && IB.snd('press')
  }
  row.addEventListener('click', () => IBAsk.open('app'));
  ['ib-admin', 'ib-ready'].forEach(e => addEventListener(e, menu)); menu();
})();
