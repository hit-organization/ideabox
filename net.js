/* 電波がないとき（2026-12-26 依頼者と決めた）
   ・入れた紙は、箱に届いたと分かるまで番号を覚えておき（ideabox.unsent）、届いていなければ次につながったときに入れる。値 1＝入れる、2＝書き直し
   ・届くまではホームに「電波待ちの紙 1枚」。届いたら一度だけ知らせる
   ・つながらずに開いたときは、部室の返信など「手元だけになって消えてしまう」操作を止める。書いた字は消さない
   ・電波が戻ったら、ホームで何もしていないときに読み直してつなぐ */
(() => {
  if (!window.IB || !(window.IB_FB && IB_FB.apiKey)) return;
  const K = 'ideabox.unsent', on = () => !!(window.IBS && IBS.on), say = m => window.toast && toast(m), told = new Set();
  const get = () => { try { return JSON.parse(localStorage.getItem(K) || '{}') || {} } catch (e) { return {} } };
  const put = o => { try { localStorage.setItem(K, JSON.stringify(o)) } catch (e) { } paint() };
  Object.keys(get()).forEach(k => told.add(k));
  const sign = document.createElement('p'); sign.id = 'netS'; sign.setAttribute('role', 'status'); sign.hidden = true; (document.getElementById('bxh') || document.body).append(sign);
  const paint = () => { const o = get(), n = Object.keys(o).filter(k => told.has(k)).length; sign.hidden = !n; sign.textContent = n ? `電波待ちの紙 ${n}枚` : '' };
  let t = 0, ok = 0, ng = 0;
  const news = () => { clearTimeout(t); t = setTimeout(() => { say(ng ? `${ng}枚、箱に入れられませんでした。紙は保管庫に残っています` : `電波が戻って、紙が${ok > 1 ? ok + '枚' : ''}箱に届きました`); ok = ng = 0 }, 900) };
  const off = (id, bad) => { const o = get(); if (!(id in o)) return; delete o[id]; const w = told.delete(id); put(o); if (bad) { ng++; news() } else if (w) { ok++; news() } };
  window.IBNet = {
    add: (id, k = 1) => { const o = get(); o[id] = o[id] === 1 ? 1 : k; put(o) }, list: get,
    drop: id => { told.delete(id); off(id) }, done: id => off(id), fail: id => off(id, true),
    // 入れ終わったのに、まだ届いていなければ知らせる
    tell: id => { if (!(id in get())) return false; told.add(id); paint(); say('電波が戻ったら、箱に届きます'); return true }
  };
  const down = () => navigator.onLine === false || !!(window.IBS && IBS.failed);
  const STOP = '#rgo,#tin [data-s],#tDel,#posts [data-qs],#posts [data-pdel],#posts .qin .key,#rShare,#sShare,#fS,#cE [data-v],#mspost';
  addEventListener('click', e => { if (on() || !e.target.closest || !e.target.closest(STOP)) return; e.preventDefault(); e.stopImmediatePropagation(); say(down() ? '電波がないので、いまはできません。戻ったら、もう一度ためしてください' : 'つないでいます。少しだけ待ってください') }, true);

  // つながらずに開いたとき：電波が戻ったら、じゃまにならない時に読み直す（だめなときに繰り返さないよう、3回まで）
  const idle = () => !location.hash && !document.hidden && !document.querySelector('#pad.on,#skip.on,.stc.on,.ask.on,#pview.on,#tpage.on,#reader.on,#gview.on,.modal.on,.gsheet.on,.mdp,.wdpg:not([hidden]),.bxh.open');
  let busy = 0; const back = async () => {
    if (busy || on() || !(window.IBS && IBS.failed) || navigator.onLine === false || !idle()) return; let n = 0; try { n = +sessionStorage.getItem('ib.net') || 0 } catch (e) { } if (n >= 3) return;
    busy = 1; try { await fetch(IBS.probe, { cache: 'no-store', mode: 'no-cors' }); if (idle()) { sessionStorage.setItem('ib.net', n + 1); return location.reload() } } catch (e) { } busy = 0 };
  addEventListener('online', () => setTimeout(back, 800)); document.addEventListener('visibilitychange', back); setInterval(back, 15000);
  addEventListener('ib-ready', () => { if (on()) try { sessionStorage.removeItem('ib.net') } catch (e) { } });
  paint();
})();
