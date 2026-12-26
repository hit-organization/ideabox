/* みんなで使う端末（部のPCなど。2026-12-27 依頼者と決めた）
   ・1台＝1人なので、同じ端末を続けて使うと前の人のままになる。合言葉の画面で「みんなで使う端末」を選ぶと ib.shared=1
   ・ホームの右上とメニューに「使い終わる」。押すと sync.js の IBS.leave が、あずけ先に届いたのを確かめてから、この端末の記録だけを消す。箱に入れた紙や、つないだスマホの記録は消えない
   ・30分さわっていないまま開いたら、続きか、別の人かを聞く
   ・あとから切りかえるときは「端末をつなぐ」のいちばん下 */
(() => {
  const K = 'ib.shared', T = 'ib.act', G = 30 * 6e4, X = document.getElementById('bxh'); if (!X || !window.ask) return;
  const get = k => { try { return localStorage.getItem(k) } catch (e) { return null } }, put = (k, v) => { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, v) } catch (e) { } };
  const on = () => get(K) === '1' && get('ib.member') === '1', B = window.IBS, say = m => window.toast && toast(m);
  const mk = (id, t) => { const b = document.createElement('button'); b.type = 'button'; b.id = id; b.textContent = t; b.hidden = true; b.onclick = () => { X.classList.remove('open'); end() }; return b };
  const top = mk('shEnd', '使い終わる'), row = mk('shRow', '使い終わる'); X.append(top); X.querySelector('.bside [data-go="#xfh"]').after(row);
  const sw = document.createElement('button'); sw.type = 'button'; sw.id = 'shSw'; document.querySelector('#xf .xp[data-p="link"]').append(sw);
  const paint = () => { const v = on(); top.hidden = row.hidden = !v; sw.textContent = get(K) === '1' ? '自分だけの端末にもどす' : 'みんなで使う端末にする' };
  sw.onclick = () => { const v = get(K) !== '1'; put(K, v ? '1' : null); put(T, Date.now()); paint(); say(v ? '使い終わったら、ホームの「使い終わる」を押してね' : '自分だけの端末にもどしました') };
  let busy = 0;
  async function end() {
    const S = window.IBS || {}; if (busy) return;
    if (!S.on || !S.leave || !S.pvReady || navigator.onLine === false) return say('電波のよい所で、もう一度押してね');
    if (window.IBNet && Object.keys(IBNet.list()).length) return say('まだ箱に届いていない紙があります。少し待ってね');
    const link = S.linked > 1 || S.pid !== S.uid;
    if (!await ask('使い終わりますか？', link ? '保管庫とメダルは、つないだ端末に残ります。この端末からは消えます。' : 'スマホとつないでいないので、保管庫の紙とメダルは消えて、戻せません。箱に入れた紙は残ります。残したいときは、先に「端末をつなぐ」へ。', link ? '使い終わる' : '消して終わる', !link)) return;
    busy = 1; say('片づけています…');
    try { await S.leave(); location.replace(location.pathname) } catch (e) { console.warn(e); busy = 0; if (get('ib.member') !== '1') return location.replace(location.pathname); say('うまくいきませんでした。もう一度押してね') }
  }
  // しばらくさわっていないとき
  let asking = 0, last = 0; const act = () => { if (asking || Date.now() - last < 2e4) return; last = Date.now(); if (on()) put(T, last) };
  const check = async () => {
    if (document.hidden || asking || !on() || !(window.IBS && IBS.on)) return; const t = +get(T) || 0; if (!t) return act(); if (Date.now() - t < G) return;
    asking = 1; const N = document.getElementById('askN'), old = N.textContent; N.textContent = '続ける'; const v = await ask('前の人のまま開いています', '別の人が使うときは「別の人が使う」を押してね。', '別の人が使う'); N.textContent = old; asking = 0; last = 0; act(); if (v) end();
  };
  addEventListener('pointerdown', () => { check(); act() }, true); document.addEventListener('visibilitychange', check);
  addEventListener('ib-ready', () => { paint(); setTimeout(check, 600) }); addEventListener('storage', e => { if (e.key === 'ib.member' && e.newValue === null) location.reload(); else if (e.key === K) paint() });
  paint(); if (B && B.on) check();
})();
