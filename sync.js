// IDEA BOX：部員みんなで共有するための同期（Firebase）
// config.js に window.IB_FB（firebaseConfig）があるときだけ動く。無いとき・つながらないときは、その端末の中だけで動く。
// 共有するもの：投稿したアイデア（引く）、掲示板（紙・ステッカー・返信）、誕生キャラ、総選挙の候補と票
// 共有しないもの：保管庫、履歴、ゲームの記録（それぞれの端末に残る。機種変更のときは「引き継ぎコード」で移す）
const IBS = (window.IBS = { on: false, me: null, uid: null, pool: () => [] });
const CONF = window.IB_FB;
const V = '10.12.2', CDN = 'https://www.gstatic.com/firebasejs/' + V + '/';
const LS = {
  get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d } catch (e) { return d } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)) } catch (e) { if (/quota/i.test(e && e.name || '') && !window.__qw) { window.__qw = 1; setTimeout(() => { window.__qw = 0 }, 60000); try { window.toast && toast('この端末の保存場所がいっぱいです。保管庫の手描きの紙を少し整理してね') } catch (_) { } } } }
};
const refresh = () => { try { window.IB && IB.refresh && IB.refresh() } catch (e) { } };
const clone = o => JSON.parse(JSON.stringify(o));
/* ---------- ゲームの続き（町おこし大冒険の町5つ＋知王伝の進み具合 chio）を1つにまとめる・2台の町を合わせる ----------
   合わせ方：町ごとに進んでいる方を残し、お金・開いた町の数・星・走った日・金の物は多い方。どちらの端末で育てた分も減らさない */
const BKS = { tate: 'ideabox.bouken.tate', kyou: 'ideabox.bouken.kyou', hoshi: 'ideabox.bouken.hoshi', machi: 'ideabox.bouken.machi', best: 'ideabox.bouken', chio: 'chiouden.nx.v1' };
const machiGet = () => { const o = {}; for (const k in BKS) { let v = null; try { v = localStorage.getItem(BKS[k]) } catch (e) { } if (v !== null) o[k] = v } return Object.keys(o).length ? o : null };
const machiSet = o => { for (const k in BKS) if (typeof o[k] === 'string') try { localStorage.setItem(BKS[k], o[k]) } catch (e) { } };
const machiStr = o => JSON.stringify(Object.keys(BKS).map(k => typeof o[k] === 'string' ? o[k] : null));
const machiOk = o => { const v = dec(o && o.tate || 'null'); return !!v && Array.isArray(v.t) && v.t.length > 0 && v.t.every(t => t && typeof t === 'object') };
const machiMerge = (a, b) => {   // a＝この端末、b＝あずけ先
  const o = { ...b, ...a }, num = v => Math.max(0, +v || 0), obj = v => v && typeof v === 'object' && !Array.isArray(v) ? v : {}, A = machiOk(a) ? dec(a.tate) : null, B = machiOk(b) ? dec(b.tate) : null;
  if (A && B) {
    const its = t => Array.isArray(t && t.i) ? t.i.filter(Array.isArray) : [], ten = t => t ? (t.x ? 1e6 : 0) + (t.y ? 1e5 : 0) + num(t.g) * 20 + its(t).reduce((n, q) => n + 1 + num(q[3]), 0) + Object.values(obj(t.s)).reduce((n, v) => n + num(v), 0) : -1;
    const kin = T => { const c = {}; T.t.forEach(t => { its(t).forEach(q => { if (/^kin_/.test(q[0])) c[q[0]] = (c[q[0]] || 0) + 1 }); const s = obj(t && t.s); for (const k in s) if (/^kin_/.test(k)) c[k] = (c[k] || 0) + num(s[k]) }); return c };
    const T = { ...B, ...A, t: [] }; for (let i = 0; i < Math.max(A.t.length, B.t.length); i++) T.t.push(clone(ten(B.t[i]) > ten(A.t[i]) ? B.t[i] : A.t[i] || {}));
    ['h', 'n', 'k'].forEach(k => { T[k] = Math.max(num(A[k]), num(B[k])) }); T.f = num((num(B.k) > num(A.k) ? B : num(A.k) > num(B.k) ? A : num(B.f) > num(A.f) ? B : A).f);
    T.a = [A.a, B.a].map(v => typeof v === 'string' ? v : '').sort()[1]; T.u = { ...obj(B.u) }; for (const k in obj(A.u)) T.u[k] = Math.max(num(A.u[k]), num(T.u[k]));
    T.m = Math.min(num(A.m), Math.max(0, T.n - 1));
    const ka = kin(A), kb = kin(B), kt = kin(T), to = T.t[T.m]; if (to) for (const k in { ...ka, ...kb }) { const d = Math.max(ka[k] || 0, kb[k] || 0) - (kt[k] || 0); if (d > 0) { to.s = { ...obj(to.s) }; to.s[k] = num(to.s[k]) + d } }
    o.tate = JSON.stringify(T);
  } else if (B) o.tate = b.tate;   // こわれていて読めない方は使わない
  const x = dec(a.kyou || 'null'), y = dec(b.kyou || 'null'); if (x && y) { const z = String(x.d) !== String(y.d) ? (String(x.d) > String(y.d) ? x : y) : num(y.t) && (!num(x.t) || num(y.t) < num(x.t)) ? y : x; o.kyou = JSON.stringify({ ...z, n: Math.max(num(x.n), num(y.n)) }) }
  if (a.hoshi && b.hoshi) o.hoshi = String(Math.max(num(a.hoshi), num(b.hoshi)));
  if (num(a.best) && num(b.best)) o.best = num(b.best) < num(a.best) ? b.best : a.best;
  // 知王伝：先まで進んだ方。倒した神は両方あわせる
  const p = obj(dec(a.chio || 'null')), q = obj(dec(b.chio || 'null')); if (a.chio && b.chio) { const g = v => num(v.loop) * 12 + num(v.stage), w = g(q) > g(p) ? q : p, L = v => Array.isArray(v.beaten) ? v.beaten : []; o.chio = JSON.stringify({ ...w, beaten: [...new Set([...L(p), ...L(q)])], best: Math.max(num(p.best), num(q.best)) }) }
  return o;
};
const dec = s => { try { return JSON.parse(s) } catch (e) { return null } };
// ほかの部員から来たデータは、画面に出す前に「タグとして読まれる文字」を全角にして無害化する（悪意ある書き込み対策）
const SAFE_IMG = /^img\/[\w\-./]+$/;
const sane = (v, k, d = 0) => {
  if (d > 12) return null;
  if (typeof v === 'string') { if (k === 'img' || k === 'src') return SAFE_IMG.test(v) ? v : ''; return v.replace(/[<>"'`]/g, c => ({ '<': '＜', '>': '＞', '"': '”', "'": '’', '`': '｀' })[c]) }
  if (Array.isArray(v)) return v.map(x => sane(x, k, d + 1));
  if (v && typeof v === 'object') { const o = {}; for (const kk of Object.keys(v)) { if (kk === '__proto__' || kk === 'constructor') continue; o[kk] = sane(v[kk], kk, d + 1) } return o }
  return v;
};
const sdec = s => { const x = dec(s); return x == null ? x : sane(x) };

const ungate = () => { window.__ungateT = Date.now(); document.documentElement.classList.remove('gating'); setTimeout(() => window.dispatchEvent(new Event('resize')), 60) };
if (CONF && CONF.apiKey) {
  // つながらないまま待たせない（初めての端末で15秒たっても進まなければ、読み込み失敗の案内を出す）
  const slow = setTimeout(() => { if (document.documentElement.classList.contains('gating')) failGate() }, 15000);
  boot().then(() => clearTimeout(slow)).catch(e => { clearTimeout(slow); IBS.failed = true; try { window.dispatchEvent(new Event('ib-ready')) } catch (_) { } console.warn('[IDEA BOX] 共有につながりませんでした。', e); if (document.documentElement.classList.contains('gating')) failGate(); else ungate() });
}
function failGate() {
  gateCss(); document.querySelectorAll('.gate').forEach(e => e.remove());
  const g = document.createElement('div'); g.className = 'gate';
  g.innerHTML = '<div class="gbox" role="alert"><h2>つながりません</h2><p>電波のよい所で、<br>もう一度ためしてください。</p><button type="button">もう一度</button></div>';
  g.querySelector('button').onclick = () => location.reload();
  document.body.appendChild(g);
}

IBS.probe = CDN + 'firebase-app.js';
async function boot() {
  const [A, AU, F] = await Promise.all([import(CDN + 'firebase-app.js'), import(CDN + 'firebase-auth.js'), import(CDN + 'firebase-firestore.js')]);
  const app = A.initializeApp(CONF), auth = AU.getAuth(app);
  // 端末にデータを残す：開き直したときの読み込みが速く・少なくなり、電波が切れているあいだの書き込みも消えない
  let db, KEEP = false;
  try { if (F.initializeFirestore && F.persistentLocalCache) { db = F.initializeFirestore(app, { localCache: F.persistentLocalCache({ cacheSizeBytes: 100 * 1048576, tabManager: F.persistentMultipleTabManager() }) }); KEEP = true } else db = F.getFirestore(app) }
  catch (e) { db = F.getFirestore(app) }
  const user = await new Promise((res, rej) => {
    const un = AU.onAuthStateChanged(auth, u => { if (u) { un(); res(u) } });
    AU.signInAnonymously(auth).catch(rej);
  });
  const uid = user.uid, me = 'u:' + uid;
  const { collection, doc, setDoc, getDocs, updateDoc, deleteDoc, onSnapshot, query, orderBy, limit, where, increment, arrayUnion, runTransaction, writeBatch } = F;

  // ほかのタブが見張っている「無い物」（お知らせなど）を読むと、返事が来ないことがある（Firebaseの部品のくせ）。4秒来なければ、直接サーバーに聞く読み方でもう一度聞く
  const getDoc = r => new Promise((ok, ng) => { let end = 0; const T = setTimeout(() => { if (!end) runTransaction(db, tx => tx.get(r)).then(ok, () => { }) }, 4000); F.getDoc(r).then(ok, ng).finally(() => { end = 1; clearTimeout(T) }) });

  /* ---------- 部の合言葉（部員だけがデータを見られる） ---------- */
  // 合言葉の正解は Firestore のルールの中だけにあり、このコードには書かない。
  let member = false, mdata = {};
  try { const g = await getDoc(doc(db, 'members', uid)); member = g.exists(); mdata = member ? g.data() || {} : {} } catch (e) { if (/unavailable|offline/i.test(String(e && (e.code || e.message)))) throw e; member = false } // 電波がないだけなら、合言葉を聞かない
  if (!member) await askWord(async w => {
    try { await setDoc(doc(db, 'members', uid), { code: w, t: Date.now() }); return true } catch (e) { return false }
  });
  // 新しく入った人にだけ、はじめての案内を出す（前から使っている端末には出さない）
  if (!member) try { if (localStorage.getItem('ib.shared') !== '1' && !localStorage.getItem('ideabox.stamp') && !localStorage.getItem('ideabox.guide')) localStorage.setItem('ideabox.guide', 'want') } catch (e) { }
  try { localStorage.setItem('ib.member', '1') } catch (e) { }
  // ブラウザに「このサイトのデータは消さないで」と頼む（対応しているブラウザだけ）
  try { navigator.storage && navigator.storage.persist && navigator.storage.persist() } catch (e) { }
  if (!member) try { dispatchEvent(new Event('ib-newbie')) } catch (e) { } // 幕が消える前に知らせる（すき間に出勤カードが割り込まないように）
  ungate();

  // 自分の印：この端末のuidと、引き継ぎ前の端末のuid（引き継ぎコードで移ってきたとき）
  const ids = new Set([uid, ...((mdata.prev || []).filter(x => typeof x === 'string'))]);
  const isMe = b => b === 'me' || b === me || (typeof b === 'string' && (ids.has(b) || (b.startsWith('u:') && ids.has(b.slice(2)))));
  IBS.isMe = isMe;

  /* ---------- 読む量を減らす（2026-12-26。無料の枠は1日5万件） ---------- */
  // 前に読んだ物は端末に残っているので、それを出し、サーバーには「新しい物（t）・変わった物（opt.u の時刻）・枚数」だけを聞く。
  // 枚数が合わなければ（だれかが消したなど）、そのときだけ全部読み直す。端末に残せないブラウザでは、前と同じ読み方（plain）にもどる。
  // cb に渡す metadata.fromCache は「サーバーと同じだと確かめる前か」。端末の時計のずれを見こんで、1時間ぶん重ねて聞く
  const LAG = 36e5, WEEK = 7 * 864e5, checks = []; IBS.reads = { full: [], part: [], plain: [] };
  // 返事が来ないまま待ちつづけない
  const wait = (p, ms) => Promise.race([p, new Promise((_, ng) => setTimeout(() => ng(new Error('slow')), ms))]);
  const mark = (k, v) => { const o = LS.get('ideabox.sync', {}) || {}; o[k] = { ...o[k], ...v }; LS.set('ideabox.sync', o) };
  function live(name, base, q, opt, cb, er) {
    const fail = er || (() => { });
    if (!KEEP || !F.getCountFromServer || !F.getDocsFromServer) { IBS.reads.plain.push(name); onSnapshot(q, { includeMetadataChanges: true }, once(cb), fail); return }
    let last = null, fresh = false, busy = 0, dead = 0, off = [], fullT = 0, st = (LS.get('ideabox.sync', {}) || {})[name] || {}; const key = uid.slice(0, 8); if (st.k !== key) st = {};
    const emit = () => { if (last && !dead && (fresh || last.docs.length)) cb({ docs: last.docs, metadata: { fromCache: !fresh } }) };
    const plain = () => { if (dead) return; dead = 1; off.forEach(f => f()); IBS.reads.plain.push(name); onSnapshot(q, { includeMetadataChanges: true }, once(cb), fail) };
    const sure = () => { const first = !fresh; fresh = true; mark(name, { t: Date.now(), k: key }); if (first) emit() };
    const same = async () => {
      if (F.waitForPendingWrites) await F.waitForPendingWrites(db); const D = last ? last.docs : [], lo = opt.n && D.length >= opt.n ? D[D.length - 1].data().t || 0 : 0;
      const c = await F.getCountFromServer(lo ? query(base, where('t', '>', lo)) : base); return c.data().count === (lo ? D.filter(d => (d.data().t || 0) > lo).length : last ? last.docs.length : 0);
    };
    const full = async () => { fullT = Date.now(); IBS.reads.full.push(name); const s = await wait(F.getDocsFromServer(q), 3e4); mark(name, { f: Date.now(), k: key }); for (let i = 0; i < 20 && (!last || last.docs.length !== s.docs.length); i++) await new Promise(r => setTimeout(r, 100)); if (!last || last.docs.length !== s.docs.length) { if (!(await same())) return plain() } sure() };
    // 1枚消えただけで300枚読み直さないように、30枚ずつ枚数を聞いて、合わない所だけ読み直す
    const patch = async () => {
      const T = (last ? last.docs : []).map(d => d.data().t || 0).sort((a, b) => b - a); if (!opt.n || T.length < 60) return false; IBS.reads.part.push(name);
      const low = T[T.length - 1], cut = []; for (let i = 0; i < T.length; i += 30) cut.push(T[i]);
      await Promise.all(cut.map(async (hi, i) => { const lo = cut[i + 1], w = [...(i ? [where('t', '<=', hi)] : []), lo ? where('t', '>', lo) : where('t', '>=', low)], c = await F.getCountFromServer(query(base, ...w)); if (c.data().count !== T.filter(t => (!i || t <= hi) && (lo ? t > lo : t >= low)).length) await wait(F.getDocsFromServer(query(base, ...w)), 1e4).catch(() => { }) }));
      await new Promise(r => setTimeout(r, 400)); const n = last.docs.length; if (n < opt.n) { await wait(F.getDocsFromServer(query(base, where('t', '<', low), orderBy('t', 'desc'), limit(opt.n - n))), 1e4).catch(() => { }); await new Promise(r => setTimeout(r, 400)) }
      return same();
    };
    const check = async () => {
      if (busy || dead) return; busy = 1;
      try { if (await same()) sure(); else { await new Promise(r => setTimeout(r, 1500)); if (await same()) sure(); else if (await patch()) sure(); else if (Date.now() - fullT > 3e5) await full() } }
      catch (e) { if (/permission/.test(String(e && (e.code || e.message)))) { dead = 1; off.forEach(f => f()); fail(e) } else console.info('[IDEA BOX] sync', name, e && e.code) } finally { busy = 0 }
    };
    off.push(onSnapshot(q, { source: 'cache', includeMetadataChanges: false }, s => { last = s; emit() }, plain));
    const watch = from => { const L = [opt.t && 't', opt.u].filter(Boolean), ok = new Set(); if (!L.length) return check(); let done = 0; setTimeout(() => { if (!done) { done = 1; check() } }, 8000);
      L.forEach(f => off.push(onSnapshot(query(base, where(f, '>', from)), { includeMetadataChanges: true }, s => { if (s.metadata.fromCache) return; ok.add(f); if (ok.size === L.length && !done) { done = 1; check() } }, plain))) };
    if (st.t && Date.now() - (st.f || 0) < WEEK) watch(st.t - LAG);
    else { const go = () => { if (busy || dead) return; busy = 1; const t0 = Date.now(); full().then(() => { if (!dead) watch(t0 - LAG) }, e => { if (/permission/.test(String(e && (e.code || e.message)))) { dead = 1; off.forEach(f => f()); fail(e) } else { console.info('[IDEA BOX] sync', name, e && e.code); setTimeout(go, 15000) } }).finally(() => { busy = 0 }) }; go() }
    checks.push(check);
  }
  // 中身も確かめ具合も変わらない知らせは、くり返さない
  function once(cb) { let c = null; return s => { const f = !!s.metadata.fromCache; if (c === f && !s.docChanges().length) return; c = f; cb(s) } }
  // 開いたままの画面でも、消された紙に気づけるように：10分ごとと、画面にもどったとき（前から5分たっていれば）に枚数を聞く
  let ckT = Date.now(); const recheck = gap => { if (document.hidden || Date.now() - ckT < gap) return; ckT = Date.now(); checks.forEach(f => f()) };
  setInterval(() => recheck(595e3), 6e4); document.addEventListener('visibilitychange', () => recheck(3e5)); IBS.recheck = () => recheck(0);

  /* ---------- 匿名の守り（2026-12-25 依頼者と決定） ---------- */
  // 紙・部室・キャラ・票には「だれの物か」を書かない。持ち主の印は own/ に置き、本人しか読めない（管理者にも見えない）。
  //   own/i_{紙}・own/c_{キャラ}・own/b_{部室の紙}_{仮の名} ＝ { p: 持ち主のuid, c, k, w }
  // 部室の書き手は、紙ごとに変わる「仮の名」（n:でたらめ）。同じ紙の中では同じ名前、別の紙では別の名前。
  // 前の形（by に uid）の物も読める。コンソールのルールが前のままなら、own が読めないので前の形で動く（V2=false）
  const rid = (n = 16) => [...crypto.getRandomValues(new Uint8Array(n))].map(x => (x % 36).toString(36)).join('');
  let V2 = false; const OWN = { i: new Set(), c: new Set(), b: new Map() }, ownOn = new Set(), redo = {};
  const batch = L => { const w = writeBatch(db); L.forEach(([t, r, d]) => t === 'del' ? w.delete(r) : w[t](r, d)); return w.commit() };
  const ownRef = (c, k, w) => doc(db, 'own', c + '_' + k + (w ? '_' + w : ''));
  const ownAdd = (c, k, w) => { if (c === 'b') { if (!OWN.b.has(k)) OWN.b.set(k, new Set()); OWN.b.get(k).add(w) } else OWN[c].add(k) };
  const isMine = (c, k, by) => typeof by === 'string' && by ? ids.has(by) : OWN[c].has(k);
  const inPost = (k, b) => isMe(b) || !!(OWN.b.get(k) && OWN.b.get(k).has(b));
  let ownGot; const ownFirst = Promise.race([new Promise(r => ownGot = r), new Promise(r => setTimeout(r, 5000))]);
  // 印が届く前に一覧を組み立てると、自分の紙がほかの人の紙に見えてしまうので、届くまで待つ
  const mineFirst = (k, f) => s => ownFirst.then(() => { redo[k] = () => f(s); f(s) });
  function watchOwn() {
    ids.forEach(u => {
      if (ownOn.has(u)) return; ownOn.add(u);
      const oq = query(collection(db, 'own'), where('p', '==', u)), got = s => {
        let add = false; s.docs.forEach(d => { const x = d.data(), k = String(x.k || ''); if (!'ibc'.includes(x.c) || !k) return; const had = x.c === 'b' ? OWN.b.has(k) && OWN.b.get(k).has(x.w) : OWN[x.c].has(k); if (!had) { ownAdd(x.c, k, x.w); add = true } });
        if (u === uid) { V2 = true; ownGot() }
        if (add) Object.values(redo).forEach(f => { try { f() } catch (e) { console.warn(e) } });
      }, ng = e => { ownOn.delete(u); if (u === uid) { V2 = false; ownGot(); console.info('[IDEA BOX] own', e && e.code) } };
      // この端末の印を作れるのはこの端末だけなので、枚数が合えば同じ。つないだ端末の印は、前と同じに読む
      if (u === uid) live('own', oq, oq, {}, got, ng); else onSnapshot(oq, got, ng);
    });
  }
  watchOwn(); window.addEventListener('ib-linked', watchOwn);
  IBS.anonOK = () => V2;

  /* ---------- 同じ人の端末どうしをつなぐ（PC・スマホ） ---------- */
  // つないだ端末は同じ「人」（PID）になる。保管庫・スタンプは pv/{PID} にあずけて、どの端末でも同じにする。
  const PID = mdata.pid || uid; IBS.pid = PID;
  const linkSet = new Set([uid]);
  onSnapshot(doc(db, 'people', PID), g => {
    const u = (g.exists() && g.data().uids) || [];
    u.forEach(x => { if (typeof x === 'string') { ids.add(x); linkSet.add(x) } });
    IBS.linked = linkSet.size; IBS.linkIds = [...linkSet]; try { IBS.repool && IBS.repool() } catch (e) { } try { window.dispatchEvent(new Event('ib-linked')) } catch (e) { }
  }, () => { });
  IBS.linkMake = async () => {
    try { const g = await getDoc(doc(db, 'people', PID)); if (!g.exists() && PID === uid) await setDoc(doc(db, 'people', PID), { uids: [uid], t: Date.now() }) } catch (e) { console.warn('[IDEA BOX] people', e) }
    const exp = Date.now() + 30 * 6e4;
    for (let tries = 0; tries < 4; tries++) {
      const code = newCode();
      try { await setDoc(doc(db, 'xlink', code), { pid: PID, by: uid, exp }); return { code, exp } } catch (e) { console.warn('[IDEA BOX] xlink', e); if (/permission|insufficient/i.test(String(e && (e.code || e.message)))) throw new Error('perm') }
    }
    throw new Error('code');
  };
  // つないだとき、メダル・部品・なかよし度は、これまでに集めたメダルが多いほうの端末に合わせる（新しい端末の少ない分で、貯めた分を上書きしない）。買った部品は両方とも残す
  const joinMedal = async pid => {
    try {
      const at = id => doc(db, 'pv', pid, 'i', id), K = { _medal: 'ideabox.medal', _shop: 'ideabox.shop', _aff: 'ideabox.aff' }, R = {};
      for (const id in K) { const g = await getDoc(at(id)); R[id] = g.exists() ? { u: g.data().u || 0, o: dec(g.data().ij) } : null }
      const sum = o => (o && (o.total || o.n)) || 0, far = !!(R._medal && R._medal.o) && sum(R._medal.o) >= sum(LS.get(K._medal, null)), now = Date.now();
      for (const id in K) {
        const r = R[id] && R[id].o, l = LS.get(K[id], null); let o = far ? r || l : l || r; if (!o) continue;
        o = clone(o); let add = !(far && r); if (id === '_shop' && r && l) { const own = [...new Set([...(o.own || []), ...(r.own || []), ...(l.own || [])])]; if (own.length !== (o.own || []).length) { o.own = own; add = true } }
        o.u = add ? now : R[id].u; LS.set(K[id], o); if (add) await setDoc(at(id), { ij: JSON.stringify(o), u: now });
      }
      if (far) { const s = LS.get('ideabox.stamp', null); if (s) { s.u = 0; LS.set('ideabox.stamp', s) } }
    } catch (e) { console.warn('[IDEA BOX] medal', e) }
  };
  IBS.linkTake = async (input) => {
    const code = fmt(input); if (!code) return { ng: 'form' };
    let g; try { g = await getDoc(doc(db, 'xlink', code)) } catch (e) { return { ng: 'none' } }
    if (!g.exists()) return { ng: 'none' };
    const x = g.data();
    if (!(x.exp > Date.now())) return { ng: 'old' };
    if (x.pid === PID) return { ng: 'self' };
    try { await updateDoc(doc(db, 'members', uid), { pid: x.pid, lc: code }) } catch (e) { console.warn('[IDEA BOX] link', e); return { ng: 'perm' } }
    // 1人につき10台まで。いっぱいでも、保管庫とメダルは同じになる
    try { await updateDoc(doc(db, 'people', x.pid), { uids: arrayUnion(uid) }) } catch (e) { console.info('[IDEA BOX] people', e && e.code) }
    await joinMedal(x.pid);
    LS.set('ideabox.pvh', { pid: x.pid, h: {} });   // この端末の紙を、つないだ先へ全部あずけ直す
    deleteDoc(doc(db, 'xlink', code)).catch(() => { });
    return { ok: true };
  };

  // 保管庫のあずけ先との同期
  {
    const VK = 'ideabox.v1', SK = 'ideabox.stamp', HK = 'ideabox.pvh';
    const fnv = str => { let h = 2166136261; for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0 } return h.toString(36) + str.length.toString(36) };
    const strip = o => { const c = Object.assign({}, o); delete c.u; return JSON.stringify(c) };
    let H = LS.get(HK, null); if (!H || H.pid !== PID) H = { pid: PID, h: {} };
    const saveH = () => LS.set(HK, H);
    const col = collection(db, 'pv', PID, 'i');
    let ready = false, pt = 0;
    /* 町（pv の _machi）。H.h._machi＝さいごにそろった中身の印、H.mu＝その時刻。
       あずけ先だけ変わった→そのまま受けとる／両方変わった→ machiMerge。ゲームを開いているあいだは、ゲームが手に持っている町で上書きされるので、受けとりを待つ（そのあいだは預けない）。
       中身は ij でなく mj に入れる（ij だと、古い版の端末が紙とまちがえて保管庫に入れる） */
    let mP = null, mL = 0, mS = null, mA = false; const mHash = o => fnv(machiStr(o)), asobi = () => { const g = document.getElementById('gview'); return !!(g && g.classList.contains('on')) };
    const machiIn = d => {
      const r = d && dec(d.mj); if (!r || typeof r !== 'object' || (d.u || 0) <= (H.mu || 0)) return;
      const l = machiGet(), h = mHash(r), own = mS && mS.h === h && mS.u === d.u; // own＝いま自分が預けた分が返ってきただけ
      if (!own && asobi()) { mP = d; return }
      if (!own && h !== H.h._machi) { const ok = !l || !r.tate || machiOk(r) ? r : { ...r, tate: null }; /* こわれた町は受けとらない */ machiSet(l && mHash(l) !== H.h._machi ? machiMerge(l, ok) : ok) }
      H.h._machi = h; H.mu = d.u || 0;
    };
    // 預ける。書く前にあずけ先を見て、まだ受けとっていない町があれば、書かずに先に合わせる（電波のない所で遊んだ端末が、ほかの端末の町を上書きしないように。setDoc だけだと、つながったときに確かめずに上書きする）
    const machiOut = async force => {
      if (mS || mP || asobi() && !document.hidden && !force && Date.now() - mL < 3e5) return;   // 遊んでいるあいだは5分に1回まで（書く量の無料枠）
      if (navigator.onLine === false) return;   // 端末には残っているので、つながったら預ける
      for (let n = 0; n < 3; n++) {
        const o = machiGet(); if (!o || !(o.tate || o.chio)) return; const h = mHash(o); if (H.h._machi === h) return;
        const at = doc(col, '_machi'), u = Math.max(Date.now(), (H.mu || 0) + 1); mS = { h, u }; let far = null;
        try { far = await runTransaction(db, async tx => { const g = await tx.get(at), d = g.exists() ? g.data() : null; if (d && (d.u || 0) > (H.mu || 0) && !(d.u === u)) return d; tx.set(at, { mj: JSON.stringify(o), u }); return null }) }
        catch (e) { mS = null; throw e }
        mS = null; if (!far) { H.h._machi = h; H.mu = Math.max(u, H.mu || 0); mL = Date.now(); saveH(); return }
        machiIn(far); saveH(); if (mP) return;
      }
    };
    // ゲームをとじたら、待たせていた町を受けとって預ける
    setInterval(() => { const a = asobi(); if (a === mA) return; mA = a; if (a) return; const p = mP; mP = null; if (p) { machiIn(p); saveH() } later() }, 700);
    window.addEventListener('online', () => later());
    const apply = L => { window.__pvApply = true; try { localStorage.setItem(VK, JSON.stringify(L)) } catch (e) { } window.__pvApply = false };
    // 管理者の「全部リセット」：この人の保管庫（この端末とあずけ先）を空にする
    const RK = 'ideabox.resetAt';
    const wipe = async r => {
      apply([]); ['ideabox.gotx', 'ideabox.dig', 'ideabox.fin', 'ideabox.board', 'ideabox.seen', 'ideabox.unpost', 'ideabox.elec'].forEach(k => { try { localStorage.removeItem(k) } catch (e) { } });
      H = { pid: PID, h: {} }; saveH(); LS.set(RK, r);
      try { const sn = await getDocs(col); await Promise.all(sn.docs.filter(d => d.id[0] !== '_').map(d => deleteDoc(d.ref).catch(() => { }))) } catch (e) { }
      await Promise.all([...ids].map(async u => { try { const sn = await getDocs(collection(db, 'words', u, 'w')); await Promise.all(sn.docs.map(d => deleteDoc(doc(db, 'words', u, 'w', d.id)).catch(() => { }))) } catch (e) { } }));
    };
    IBS.resetCheck = async r => { if (r && r > (LS.get(RK, 0) || 0)) { await wipe(r); return true } return false };
    try { const g = await getDoc(doc(db, 'meta', 'admin')); const r = g.exists() ? (g.data() || {}).reset || 0 : 0; if (g.exists()) LS.set('ideabox.adm', g.data() || {}); await IBS.resetCheck(r) } catch (e) { }
    onSnapshot(col, snap => {
      let L = LS.get(VK, []) || [], byId = new Map(L.map(x => [x.id, x])), changed = false, changed2 = false;
      snap.docChanges().forEach(ch => {
        if (ch.type === 'removed') return;
        const id = ch.doc.id, d = ch.doc.data() || {};
        if (id === '_medal' || id === '_shop' || id === '_aff') {
          const key = { _medal: 'ideabox.medal', _shop: 'ideabox.shop', _aff: 'ideabox.aff' }[id], r = dec(d.ij), l = LS.get(key, null);
          if (r && (!l || (d.u || 0) > (l.u || 0))) { r.u = d.u || 0; LS.set(key, r); changed2 = true }
          /* 「預けた印」は、あずけ先の中身でつける。端末の中身でつけると、返事が届く直前に端末で変えた分（メダルなど）が、預け済みとまちがわれて届かない */
          H.h[id] = fnv(strip(r || {})); return;
        }
        if (id === '_machi') { machiIn(d); return }
        if (id === '_gotx') {
          const r = dec(d.ij) || [], l = LS.get('ideabox.gotx', []) || [], m = [...new Set([...l, ...r])].slice(-3000);
          if (m.length !== l.length) { LS.set('ideabox.gotx', m); changed2 = true } H.h._gotx = fnv(JSON.stringify(m.length > new Set(r).size ? r : m)); return; // 並び順だけの違いでは預け直さない
        }
        if (id === '_stamp') {
          const r = dec(d.ij), l = LS.get(SK, null);
          if (r) { const m = l ? Object.assign({}, (d.u || 0) > (l.u || 0) ? r : l) : r; m.days = [...new Set([...(r.days || []), ...((l && l.days) || [])])].sort().slice(-400); m.u = Math.max(d.u || 0, (l && l.u) || 0); LS.set(SK, m); H.h._stamp = fnv(strip(r)) }
          return;
        }
        if (d.del) { if (byId.has(id)) { byId.delete(id); changed = true } H.h[id] = 'del'; return }
        const it = dec(d.ij); if (!it) return;
        const loc = byId.get(id);
        if (!loc || (d.u || 0) > (loc.u || 0)) { it.u = d.u || 0; byId.set(id, it); changed = true }
        H.h[id] = fnv(strip(it));
      });
      if (changed) { L = [...byId.values()].sort((a, b) => (b.t || parseInt(String(b.id).replace(/\D/g, '')) || 0) - (a.t || parseInt(String(a.id).replace(/\D/g, '')) || 0)); apply(L); refresh(); try { window.dispatchEvent(new Event('ib-pv')) } catch (e) { } }
      if (changed2) { refresh(); try { window.dispatchEvent(new Event('ib-pv')) } catch (e) { } }
      saveH();
      if (!ready && !(snap.metadata && snap.metadata.fromCache)) { if (!snap.docs.some(d => d.id === '_machi')) { delete H.h._machi; H.mu = 0 } /* 印だけ残って、あずけ先に町が無いときは預け直す */ ready = true; IBS.pvReady = true; push() }
    }, e => console.warn('[IDEA BOX] pv', e));
    async function push() {
      if (!ready || LS.get('ib.member', null) === null) return; // 端末の記録が消えたあとに「全部消した」とあずけ先へ伝えないように
      const L = LS.get(VK, []) || [], now = Date.now(), seen = new Set(), ups = [];
      let touched = false;
      L.forEach(x => {
        if (!x || !x.id) return; seen.add(x.id);
        const h = fnv(strip(x));
        if (H.h[x.id] !== h) { x.u = now; touched = true; H.h[x.id] = h; ups.push(setDoc(doc(col, x.id), { ij: JSON.stringify(x), u: now })) }
      });
      Object.keys(H.h).forEach(id => { if (id[0] !== '_' && H.h[id] !== 'del' && !seen.has(id)) { H.h[id] = 'del'; ups.push(setDoc(doc(col, id), { del: true, u: now })) } });
      { const gx = LS.get('ideabox.gotx', null); if (gx && gx.length) { const h = fnv(JSON.stringify(gx)); if (H.h._gotx !== h) { H.h._gotx = h; ups.push(setDoc(doc(col, '_gotx'), { ij: JSON.stringify(gx), u: now })) } } }
      const st = LS.get(SK, null);
      if (st) { const h = fnv(strip(st)); if (H.h._stamp !== h) { st.u = now; LS.set(SK, st); H.h._stamp = h; ups.push(setDoc(doc(col, '_stamp'), { ij: JSON.stringify(st), u: now })) } }
      [['_medal', 'ideabox.medal'], ['_shop', 'ideabox.shop'], ['_aff', 'ideabox.aff']].forEach(([id, key]) => { const o = LS.get(key, null); if (!o) return; const h = fnv(strip(o)); if (H.h[id] !== h) { o.u = now; LS.set(key, o); H.h[id] = h; ups.push(setDoc(doc(col, id), { ij: JSON.stringify(o), u: now })) } });
      ups.push(machiOut());
      if (touched) apply(L);
      saveH();
      if (ups.length) await Promise.all(ups.map(p => p.catch(e => console.warn('[IDEA BOX] pv push', e))));
    }
    const later = () => { clearTimeout(pt); pt = setTimeout(push, 1500) };
    window.addEventListener('ib-store', later);
    document.addEventListener('visibilitychange', () => { if (document.hidden) push(); });
    setInterval(push, 60000);
    IBS.pvPush = push;
    // みんなで使う端末を使い終わる：あずけ先に届いたのを確かめてから、この端末の記録だけを消し、次の人が合言葉から始められるようにする
    IBS.leave = async () => {
      if (!ready) throw new Error('not ready');
      await push(); { const o = machiGet(); if (o && (o.tate || o.chio) && mHash(o) !== H.h._machi) throw new Error('machi') } if (F.waitForPendingWrites) await wait(F.waitForPendingWrites(db), 12000);
      ready = false; clearTimeout(pt); await AU.signOut(auth);
      const drop = s => { try { Object.keys(s).filter(k => /^(ib\.|ideabox|chiouden)/.test(k) && k !== 'ib.shared').forEach(k => s.removeItem(k)) } catch (e) { } };
      drop(localStorage); drop(sessionStorage);
      try { await wait((async () => { await F.terminate(db); await F.clearIndexedDbPersistence(db) })(), 4000) } catch (e) { console.info('[IDEA BOX] leave', e && e.code) }
      drop(localStorage);
    };
    // 「保管庫をそろえ直す」：あずけ先の全部を読み直して合わせ、この端末の紙も全部あずけ直す
    IBS.pvResync = async () => {
      const sn = await getDocs(col);
      let L = LS.get(VK, []) || [];const byId = new Map(L.map(x => [x.id, x]));let remote = 0;
      H = { pid: PID, h: {} };
      sn.docs.forEach(dd => { const id = dd.id, d = dd.data() || {}; if (id === '_machi') machiIn(d); if (id[0] === '_') return; if (d.del) { H.h[id] = 'del'; return } const it = dec(d.ij); if (!it) return; remote++;
        const loc = byId.get(id); if (!loc || (d.u || 0) > (loc.u || 0)) { it.u = d.u || 0; byId.set(id, it) } });
      L = [...byId.values()].sort((a, b) => (b.t || parseInt(String(b.id).replace(/\D/g, '')) || 0) - (a.t || parseInt(String(a.id).replace(/\D/g, '')) || 0));
      apply(L); saveH(); ready = true; await push(); refresh(); try { window.dispatchEvent(new Event('ib-pv')) } catch (e) { }
      return { local: L.filter(x => !x.deleted).length, remote };
    };
  }

  /* ---------- 今週のお題：「困りごと」の紙から1枚 ----------
     elec/odai_{週} に紙の番号だけを残して、その週は全員同じにする（文は残さない。紙が消されたら、問いかけにもどる）。
     選ぶのは、掲示板の紙と、「お題に選ばれることがある」と書いた画面から箱に入った紙（od:1）だけ */
  let odDocs = {}, odPicks = {}, odTry = 0; const odOk = {}, base = new Map();
  const odLine = t => { t = String(t || '').replace(/\s+/g, ' ').trim(); if (t.length > 32) t = (t.match(/^[^。！？!?]+[！？!?]?/) || [''])[0]; t = t.replace(/[。.]+$/, ''); return t.length >= 5 && t.length <= 32 ? t : '' };
  const odAble = x => !!x && x.genre === 'trouble' && x.mode === 'text' && !x.parts && !x.sample && !x.seed && !x.theme && !!odLine(x.text);
  const odAll = () => { const M = new Map();
    rawIdeas.forEach(x => { if (odAble(x.idea)) M.set(x.id, { id: x.id, t: x.t, n: 0, x: x.idea, ok: !!x.idea.od, me: x.me }) });
    base.forEach(p => { if (/^c:/.test(p.by) || !odAble(p.idea)) return; const id = String(p.idea.id || p.key || p.id); M.set(id, { id, t: p.t, n: +(p.rx || {}).same || 0, x: p.idea, ok: true, me: isMe(p.by) }) });
    return M };
  const odPick = () => { const used = new Set(Object.values(odDocs)); return [...odAll().values()].filter(c => c.ok && !used.has(c.id) && c.t > Date.now() - 60 * 864e5).sort((a, b) => b.n - a.n || b.t - a.t || (a.id < b.id ? -1 : 1))[0] };
  const odGot = (k, s) => { if (s.metadata && s.metadata.fromCache) return; odOk[k] = 1; if (odOk.i && odOk.b && odOk.e) setTimeout(() => { try { window.dispatchEvent(new Event('ib-odaidb')) } catch (e) { } }, 0) };
  IBS.odai = w => {
    if (!(odOk.i && odOk.b && odOk.e)) return undefined;
    if (!(w in odDocs)) {
      if (Date.now() - odTry > 20000) { odTry = Date.now(); const c = odPick(), id = c ? c.id : '';
        runTransaction(db, async tx => { const r = doc(db, 'elec', 'odai_' + w), g = await tx.get(r); if (!g.exists()) tx.set(r, { w, id, t: Date.now() }) }).catch(() => { }) }
      return undefined }
    const c = odDocs[w] && odAll().get(odDocs[w]); return c ? { t: odLine(c.x.text), mine: !!c.me } : null };
  // みんなの答え：その週のお題で書かれた紙（theme がお題と同じ）と、困りごとの人が選んだ1枚（elec/odpick_{週}）。q は問いかけの週の文
  IBS.answers = (w, q) => {
    if (!(odOk.i && odOk.b && odOk.e) || !(w in odDocs)) return null;
    const c = odDocs[w] && odAll().get(odDocs[w]), t = c ? odLine(c.x.text) : '', th = t || q, lo = Date.now() - 30 * 864e5;
    return { t, mine: !!c && !!c.me, pick: odPicks[w] || '', list: rawIdeas.filter(x => x.idea.theme === th && x.t > lo).map(x => ({ id: x.id, t: x.t, me: x.me, x: x.idea })) } };
  IBS.odaiPick = (w, id) => runTransaction(db, async tx => { const r = doc(db, 'elec', 'odpick_' + w), g = await tx.get(r); if (!g.exists()) tx.set(r, { w, id, ...(V2 ? {} : { by: uid }), t: Date.now() }) });
  IBS.odaiNext = () => { const c = odOk.i && odOk.b && odOk.e && odPick(); return c ? odLine(c.x.text) : '' };

  /* ---------- 引く：みんなの投稿 ---------- */
  let pool = [], mineShared = new Set(), rawIdeas = [], ideaDocs = [];
  /* 箱の底：新しい300枚より前の紙。いつも読むと無料の枠を使うので、1日に20枚ずつ、場所をずらして読む（最後まで行ったら、また新しい方から）。
     その日の20枚を引き終わった人には、続きの20枚を出す（1回開くあいだに5回まで） */
  const BOXN = 300, DIG = 20; let digEnd = 0, digOn = 0, digN = 0, oldDocs = [];
  // 今日もう読んだ20枚は端末から出す（枚数だけ確かめて、合わなければ読み直す）
  const kept = async t => { const c = LS.get('ideabox.dig', {}) || {}; if (!KEEP || !F.getDocsFromCache || !F.getCountFromServer || c.d !== new Date().toDateString() || c.s !== t) return null;
    try { const s = await F.getDocsFromCache(query(collection(db, 'ideas'), where('t', '<', t), orderBy('t', 'desc'), limit(DIG))); if (s.docs.length < DIG) return null;
      const n = await F.getCountFromServer(query(collection(db, 'ideas'), where('t', '<', t), where('t', '>=', s.docs[DIG - 1].data().t))); return n.data().count === DIG ? s : null } catch (e) { return null } };
  const dig = async more => {
    if (!digEnd || digOn || digN >= 5 || (digN && !more)) return; digOn = 1; digN++;
    try {
      const day = new Date().toDateString(), c = LS.get('ideabox.dig', {}) || {}, nx = c.n && c.n < digEnd ? c.n : 0;
      let from = !more && c.d === day && c.s ? Math.min(c.s, digEnd) : nx || (more ? 0 : digEnd); if (!from) { digN = 9; return }
      const read = t => getDocs(query(collection(db, 'ideas'), where('t', '<', t), orderBy('t', 'desc'), limit(DIG))); let s = await kept(from) || await read(from);
      if (!s.docs.length && !more && from !== digEnd) s = await read(from = digEnd);
      const have = new Set(oldDocs.map(d => d.id)); oldDocs = oldDocs.concat(s.docs.filter(d => !have.has(d.id)).map(d => ({ id: d.id, x: d.data() })));
      LS.set('ideabox.dig', { d: day, s: more && c.d === day ? c.s : from, n: s.docs.length < DIG ? 0 : s.docs[s.docs.length - 1].data().t || 0 });
    } catch (e) { console.info('[IDEA BOX] dig', e && e.code) } finally { digOn = 0 }
  };
  IBS.old = () => oldDocs.filter(d => !isMine('i', d.id, d.x.by) && !ideaDocs.some(z => z.id === d.id)).map(d => sdec(d.x.ij)).filter(Boolean).map(x => { delete x.kind; delete x.deleted; delete x.fav; return x });
  IBS.digMore = () => dig(1);
  live('ideas', collection(db, 'ideas'), query(collection(db, 'ideas'), orderBy('t', 'desc'), limit(BOXN)), { n: BOXN, t: 1, u: 'u' }, mineFirst('i', s => {
    mineShared = new Set(s.docs.filter(d => isMine('i', d.id, d.data().by)).map(d => d.id));
    if (!(s.metadata && s.metadata.fromCache)) flushUnpost();
    { const D = s.docs.map(d => d.data()), t0 = new Date(); t0.setHours(0, 0, 0, 0);
      const last = D.reduce((m, x) => Math.max(m, x.t || 0), 0), others = s.docs.filter(d => !mineShared.has(d.id)).map(d => d.data()), lo = others.reduce((m, x) => Math.max(m, x.t || 0), 0);
      const prev = IBS.boxStat && IBS.boxStat.lastOther;
      IBS.boxStat = { last, lastOther: lo, today: D.filter(x => (x.t || 0) >= t0.getTime()).length, n: D.length };
      if (prev && lo > prev && !(s.metadata && s.metadata.fromCache)) { try { window.dispatchEvent(new Event('ib-newpost')) } catch (e) { } }
      try { window.dispatchEvent(new Event('ib-boxstat')) } catch (e) { } }
    rawIdeas = s.docs.map(d => ({ id: d.id, t: d.data().t || 0, me: mineShared.has(d.id), idea: sdec(d.data().ij) || {} }));
    ideaDocs = s.docs.map(d => ({ id: d.id, x: d.data() }));
    repool(); odGot('i', s); watchWd(); if (s.docs.length >= BOXN && !(s.metadata && s.metadata.fromCache)) { digEnd = s.docs[s.docs.length - 1].data().t || 0; dig() }
  }), e => console.warn('[IDEA BOX] ideas', e));
  // つないだ端末の一覧が届いたら、その端末の紙も「自分の紙」として箱の数から外す
  function repool() {
    mineShared = new Set(ideaDocs.filter(d => isMine('i', d.id, d.x.by)).map(d => d.id)); rawIdeas.forEach(x => { x.me = mineShared.has(x.id) });
    pool = ideaDocs.filter(d => !mineShared.has(d.id)).map(d => sdec(d.x.ij)).filter(Boolean).map(x => { delete x.kind; delete x.deleted; delete x.fav; return x });
  }
  IBS.repool = () => { repool(); refresh() };
  IBS.pool = () => pool.slice();
  // 箱に入れるのは紙の中身だけ。自分用のメモ・届いた一言・お気に入りは、ほかの人へ送らない
  const pub = ({ memo, words, said, fav, u, ...x }) => x;
  // 紙を置く。持ち主の印は、まだ無いときだけ一緒に置く
  const putIdea = (idea, t) => {
    const r = doc(db, 'ideas', idea.id), x = { ij: JSON.stringify(pub(idea)), genre: idea.genre || 'other', t, ...(Date.now() - t > 6e4 ? { u: Date.now() } : {}) }; // u＝書き直した時刻（変わった紙だけを読むため）
    if (!V2) return setDoc(r, { ...x, by: uid });
    if (OWN.i.has(idea.id)) return batch([['set', r, x]]);
    ownAdd('i', idea.id);
    return batch([['set', r, x], ['set', ownRef('i', idea.id), { p: uid, c: 'i', k: idea.id }]]).catch(e => { OWN.i.delete(idea.id); throw e }); // 置けなかったら、印も無かったことにする
  };
  const delIdea = id => V2 && OWN.i.has(id) ? batch([['del', doc(db, 'ideas', id)], ['del', ownRef('i', id)]]).then(() => OWN.i.delete(id)) : deleteDoc(doc(db, 'ideas', id));
  const denied = e => /permission/.test(String(e && (e.code || e.message)));
  IBS.postSeed = idea => putIdea(idea, idea.t).then(() => true).catch(e => { console.warn(e); return false }); // はじめの紙（管理画面）
  IBS.postIdea = idea => putIdea(idea, Date.now()).then(() => window.IBNet && IBNet.done(idea.id)).catch(e => { console.warn(e); if (denied(e) && window.IBNet) IBNet.fail(idea.id) });
  // 電波がなくて届かなかった紙を入れる。前に届いた印があるのに箱に無い紙は、消された紙なので入れ直さない
  IBS.flushPosts = async () => {
    const N = window.IBNet; if (!N || !Object.keys(N.list()).length) return; if (F.waitForPendingWrites) await F.waitForPendingWrites(db);
    for (const [id, k] of Object.entries(N.list())) {
      const x = (LS.get('ideabox.v1', []) || []).find(v => v && v.id === id && !v.deleted && (v.kind || 'mine') === 'mine'); if (!x) { N.drop(id); continue }
      try {
        const g = await getDoc(doc(db, 'ideas', id)); if (g.metadata && (g.metadata.fromCache || g.metadata.hasPendingWrites)) continue;
        if (!g.exists()) { if (k === 2 || (V2 && await getDoc(ownRef('i', id)).then(o => o.exists()).catch(() => false))) { N.drop(id); continue } OWN.i.delete(id); await putIdea(x, Date.now()) }
        else if (k === 2) await putIdea(x, g.data().t || Date.now());
        N.done(id);
      } catch (e) { console.warn('[IDEA BOX] unsent', e); if (denied(e)) N.fail(id) }
    }
  };
  IBS.unpostIdea = id => delIdea(id).catch(() => { });
  // 自分の投稿が箱に入っているか／書き直したら箱の中身も入れ替える
  IBS.isShared = id => mineShared.has(id);
  // 消したのに箱に残っている自分の紙を、つながったときに消す（電波がない時に消した場合など）
  function flushUnpost() {
    const q = new Set(LS.get('ideabox.unpost', []) || []);
    (LS.get('ideabox.v1', []) || []).forEach(x => { if (x && x.deleted && (x.kind || 'mine') === 'mine') q.add(x.id) });
    const left = [];
    q.forEach(id => { if (mineShared.has(id)) { left.push(id); delIdea(id).catch(() => { }) } });
    LS.set('ideabox.unpost', left);
  }
  // そのまま上書きする（途中で電波が切れても、箱から紙が消えない）。ルールが前のままのときだけ、消してから入れ直す
  IBS.repost = async idea => { const old = rawIdeas.find(x => x.id === idea.id); try { await putIdea(idea, old && old.t || Date.now()); window.IBNet && IBNet.done(idea.id) } catch (e) { if (V2 || !/permission/.test(String(e && (e.code || e.message)))) { console.warn(e); return } try { await deleteDoc(doc(db, 'ideas', idea.id)) } catch (_) { } return IBS.postIdea(idea) } };

  /* ---------- 引いた紙への一言（書いた人だけが読める） ---------- */
  // words/{書いた人のuid}/w/{紙のid}_{返した人} に置く。開いたら自分の紙に写して、ここからは消す（word.js）
  const wDocs = new Map(), wOn = new Set();
  const wcol = u => collection(db, 'words', u, 'w');
  function watchWords() {
    ids.forEach(u => {
      if (wOn.has(u)) return; wOn.add(u);
      onSnapshot(wcol(u), s => { wDocs.set(u, s.docs.map(d => { const x = sane(d.data()) || {}; return { id: d.id, to: u, k: String(x.k || ''), x: String(x.x || '').slice(0, 40), t: +x.t || 0 } })); try { window.dispatchEvent(new Event('ib-words')) } catch (e) { } }, e => { wOn.delete(u); console.info('[IDEA BOX] words', e && e.code) });
    });
  }
  watchWords(); window.addEventListener('ib-linked', watchWords);
  // 新しい置き場：wd/{紙}/w/{でたらめ}。だれが返したかは、受け取った人にも分からない。新しい8枚はいつも、30枚目までは4時間に1回、それより前の紙は1日1回見る（1枚見るのに約4件かかる）。あいだは端末に残った物を出す
  const wdOn = new Set(), wdGotOnce = new Set(), wdGot = (k, docs) => { wDocs.set('@' + k, docs.map(d => { const x = sane(d.data()) || {}; return { id: d.id, to: '@', k, x: String(x.x || '').slice(0, 40), t: +x.t || 0 } })); try { window.dispatchEvent(new Event('ib-words')) } catch (e) { } };
  function watchWd() {
    if (!V2) return; const L = rawIdeas.filter(x => x.me), day = new Date().toDateString(), old = LS.get('ideabox.wdDay', '') !== day; if (!L.length && !OWN.i.size) return;
    L.slice(0, 8).forEach(x => { if (wdOn.has(x.id)) return; wdOn.add(x.id); onSnapshot(collection(db, 'wd', x.id, 'w'), s => wdGot(x.id, s.docs), () => wdOn.delete(x.id)) });
    const mid = L.slice(8, 30), rest = L.slice(30).concat([...OWN.i.keys()].filter(k => !L.some(x => x.id === k)).slice(0, 60).map(id => ({ id }))), late = Date.now() - (LS.get('ideabox.wdMid', 0) || 0) > 4 * 36e5;
    if (old) LS.set('ideabox.wdDay', day); if (late && mid.length) LS.set('ideabox.wdMid', Date.now());
    [[mid, late], [rest, old]].forEach(([M, go]) => M.forEach(x => { if (wdOn.has(x.id) || (!go && wdGotOnce.has(x.id))) return; wdGotOnce.add(x.id); const c = collection(db, 'wd', x.id, 'w'); (go || !F.getDocsFromCache ? getDocs(c) : F.getDocsFromCache(c)).then(s => wdGot(x.id, s.docs)).catch(() => { }) }))
  }
  IBS.words = () => [...wDocs.values()].flat().filter(w => w.k && w.x).sort((a, b) => a.t - b.t);
  const author = id => { const d = ideaDocs.find(x => x.id === id) || oldDocs.find(x => x.id === id && !isMine('i', id, x.x.by)); return d && !mineShared.has(id) ? d.x.by || '@' : null };
  IBS.canSay = id => !!author(id);
  IBS.say = (id, text) => { const to = author(id); if (to && V2) return batch([['set', doc(db, 'wd', id, 'w', rid()), { x: String(text).slice(0, 40), t: Date.now() }], ['set', doc(db, 'said', id + '_' + PID), { t: Date.now() }]]); return to && to !== '@' ? setDoc(doc(db, 'words', to, 'w', id + '_' + PID), { k: id, x: String(text).slice(0, 40), t: Date.now() }) : Promise.reject(new Error('no author')) };
  IBS.wordDone = w => deleteDoc(w.to === '@' ? doc(db, 'wd', w.k, 'w', w.id) : doc(db, 'words', w.to, 'w', w.id)).catch(() => { });

  /* ---------- 掲示板 ---------- */
  const by0 = new Map(), mask = s => { let h = 2166136261, g = 5381; for (const c of s) { h = Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0; g = (Math.imul(g, 33) ^ c.charCodeAt(0)) >>> 0 } return h.toString(36) + g.toString(36) };
  const toPost = d => {
    const raw = d.data(), x = sane({ ...raw, ij: null }); x.ij = raw.ij; // ij は JSON の文字列。先に sane を通すと " が全角になって読めなくなる（中身は下の sdec が無害化する）
    // 前の形の紙も、あだ名が紙ごとに変わるように、書き手の番号を紙ごとの別の名に置きかえる
    const nm = b => inPost(d.id, b) ? me : /^u:/.test(b) ? 'u:' + mask(d.id + b) : b; by0.set(d.id, String(raw.by || ''));
    const by = nm(x.by), reps = (x.reps || []).map(r => ({ ...r, by: nm(r.by) }));
    return { id: d.id, key: x.key, idea: sdec(String(x.ij || '')) || {}, by, t: x.t || 0, rx: x.rx || {}, reps, aiSeen: (({ u, ...a }) => a)(x.aiSeen || {}) };
  };
  let boardReady;
  const boardFirst = new Promise(r => boardReady = r);
  /* 「できた」まで行った紙は、部室の新しい150枚から外れても残す。外れた紙は1枚につき1回だけ読んで、できた紙の番号を端末に覚える */
  const BDN = 150, finX = new Map(), finOn = new Set(), isFin = x => (x.reps || []).some(r => r.k === 'g3' && !/^c:/.test(String(r.by))); let finBusy = 0;
  // 変わったことは部室の「変わった紙」の知らせで端末に届くので、ここは端末の物を見るだけ。消されていないかは1日1回聞く
  const finKeep = KEEP && !!F.getCountFromServer; let finDay = finKeep && LS.get('ideabox.finDay', '') === new Date().toDateString();
  const finWatch = () => ((LS.get('ideabox.fin', {}) || {}).ids || []).slice(-40).forEach(id => { if (finOn.has(id)) return; finOn.add(id);
    let busy = 0; const ask = () => { if (busy) return; busy = 1; getDoc(doc(db, 'board', id)).then(d => { LS.set('ideabox.finDay', new Date().toDateString()); got(d) }).catch(() => { }).finally(() => { busy = 0 }) }, got = d => { if (d.exists()) finX.set(id, { id, data: () => d.data() }); else { if (!finX.delete(id) && d.metadata && d.metadata.fromCache) return; const c = LS.get('ideabox.fin', {}) || {}; if (!(d.metadata && d.metadata.fromCache)) LS.set('ideabox.fin', { ...c, ids: (c.ids || []).filter(k => k !== id) }) } if (redo.b) redo.b() };
    if (finKeep) { if (!finDay) ask(); onSnapshot(doc(db, 'board', id), { source: 'cache' }, d => { if (d.exists()) got(d); else ask() }, () => finOn.delete(id)) } else onSnapshot(doc(db, 'board', id), got, () => finOn.delete(id)) });
  const finScan = async lo => {
    if (finBusy) return; finBusy = 1;
    try { for (let i = 0; i < 3; i++) { const c = LS.get('ideabox.fin', {}) || {}, s = await getDocs(query(collection(db, 'board'), where('t', '>', c.t || 0), where('t', '<', lo), orderBy('t'), limit(100))); if (!s.docs.length) break;
      LS.set('ideabox.fin', { t: s.docs[s.docs.length - 1].data().t, ids: [...new Set([...(c.ids || []), ...s.docs.filter(d => isFin(d.data())).map(d => d.id)])] }); finWatch(); if (s.docs.length < 100) break } } catch (e) { console.info('[IDEA BOX] fin', e && e.code) }
  };
  live('board', collection(db, 'board'), query(collection(db, 'board'), orderBy('t', 'desc'), limit(BDN)), { n: BDN, t: 1, u: 'aiSeen.u' }, mineFirst('b', s => {
    const prev = LS.get('ideabox.board', []) || [];
    const mine = Object.fromEntries(prev.map(p => [p.id, p.mine || {}]));
    base.clear();
    const here = new Set(s.docs.map(d => d.id)), far = [...finX.values()].filter(d => !here.has(d.id)).sort((a, b) => b.data().t - a.data().t);
    const B = s.docs.concat(far).map(d => { const p = toPost(d); base.set(p.id, clone(p)); p.mine = mine[p.id] || {}; return p });
    LS.set('ideabox.board', B);
    boardReady(); refresh(); odGot('b', s); finWatch(); if (s.docs.length >= BDN && !(s.metadata && s.metadata.fromCache)) finScan(s.docs[s.docs.length - 1].data().t || 0);
  }), e => { console.warn('[IDEA BOX] board', e); boardReady() });
  IBS.unpostBoard = id => (V2 && OWN.b.has(id) ? batch([['del', doc(db, 'board', id)], ...[...OWN.b.get(id)].map(w => ['del', ownRef('b', id, w)])]) : deleteDoc(doc(db, 'board', id))).catch(e => console.warn('[IDEA BOX] board delete', e));
  // その紙での自分の仮の名（無ければ作る。L は一緒に置く印）
  const tok = k => { const S = OWN.b.get(k); if (S && S.size) return { w: [...S][0], L: [] }; const w = 'n:' + rid(); ownAdd('b', k, w); return { w, L: [['set', ownRef('b', k, w), { p: uid, c: 'b', k, w }]] } };
  // 返信は1つずつ足す（ルールが、1つずつ書き手を確かめる）。前の形のままの紙には、前の形で書く
  // aiSeen.u＝最後に何か足された時刻（変わった紙だけを読むため。10分きざみにして、細かい時刻は残さない）
  const stamp = () => Math.floor(Date.now() / 6e5) * 6e5;
  const addReps = async (k, add, up) => {
    up = add.length || Object.keys(up).length ? { ...up, 'aiSeen.u': stamp() } : up;
    const r = doc(db, 'board', k), anon = V2 && !/^u:/.test(by0.get(k) || '');
    if (!add.length) return Object.keys(up).length ? updateDoc(r, up) : null;
    for (let i = 0; i < add.length; i++) { let q = add[i], L = []; if (anon && q.by === me) { const n = mineTok(k, q); q = { ...q, by: n.w }; L = n.L } const d = { ...(i ? {} : up), reps: arrayUnion(q) }; try { await (L.length ? batch([...L, ['update', r, d]]) : updateDoc(r, d)) } catch (e) { if (L.length) OWN.b.get(k).delete(q.by); throw e } }
  };
  // 段の報告は、紙を貼った本人の名で書く
  const mineTok = (k, q) => { const a = by0.get(k); return /^g[123]$/.test(q.k || '') && OWN.b.has(k) && OWN.b.get(k).has(a) ? { w: a, L: [] } : tok(k) };
  IBS.boardSaved = B => {
    for (const p of B) {
      if (p.sample) continue;
      const b = base.get(p.id);
      if (!b) {
        if (!(p.by === me || p.by === 'me')) continue;
        const data = { key: p.key || p.id, ij: JSON.stringify(p.idea), by: me, t: p.t || Date.now(), rx: p.rx || {}, reps: (p.reps || []).map(r => ({ ...r, by: r.by === 'me' ? me : r.by })), aiSeen: p.aiSeen || {} };
        if (V2) { const n = tok(p.id), first = data.reps.slice(0, 1).filter(r => /^c:/.test(r.by)), rest = data.reps.slice(first.length); data.by = n.w; data.reps = first; by0.set(p.id, n.w);
          batch([['set', doc(db, 'board', p.id), data], ...n.L]).then(() => addReps(p.id, rest, {})).catch(e => console.warn(e)) }
        else setDoc(doc(db, 'board', p.id), data).catch(e => console.warn(e));
        const c = clone(p); c.by = me; base.set(p.id, c);
        continue;
      }
      const up = {};
      const keys = new Set([...Object.keys(p.rx || {}), ...Object.keys(b.rx || {})]);
      keys.forEach(k => { const d = (p.rx[k] || 0) - (b.rx[k] || 0); if (d) up['rx.' + k] = increment(d) });
      const seen = new Set((b.reps || []).map(r => r.by + '|' + r.t + '|' + r.text));
      const add = (p.reps || []).filter(r => !seen.has(r.by + '|' + r.t + '|' + r.text)).map(r => ({ by: r.by === 'me' ? me : r.by, text: String(r.text).slice(0, 400), t: r.t, ...(r.k ? { k: String(r.k).slice(0, 8) } : {}) }));
      Object.keys(p.aiSeen || {}).forEach(k => { if (!(b.aiSeen || {})[k]) up['aiSeen.' + k] = true });
      if (add.length || Object.keys(up).length) { addReps(p.id, add, up).catch(e => console.warn(e)); base.set(p.id, clone(p)) }
    }
  };

  /* ---------- 誕生キャラ（1人5体まで） ---------- */
  let charsReady;
  const charsFirst = new Promise(r => charsReady = r);
  let allChars = [];
  live('chars', collection(db, 'chars'), query(collection(db, 'chars'), orderBy('t', 'desc'), limit(250)), { n: 250, t: 1 }, mineFirst('c', s => {
    allChars = s.docs.slice().reverse().map(d => { const c = { ...sane(d.data()), id: d.id }; c.by = isMine('c', d.id, d.data().by) ? uid : ''; return c });
    LS.set('ideabox.chars.all', allChars);
    charsReady(); refresh();
  }), e => { console.warn('[IDEA BOX] chars', e); charsReady() });
  IBS.charsSaved = L => {
    const mineNow = allChars.filter(c => c.by === uid), ids = new Set(L.map(c => c.id));
    L.slice(0, 5).forEach(c => { if (!mineNow.some(x => x.id === c.id)) { const r = doc(db, 'chars', c.id), x = { ...clone(c), t: Date.now() }; delete x.by; (V2 ? batch([['set', r, x], ...(OWN.c.has(c.id) ? [] : [['set', ownRef('c', c.id), { p: uid, c: 'c', k: c.id }]])]) : setDoc(r, { ...x, by: uid })).catch(e => console.warn(e)); if (V2) ownAdd('c', c.id) } });
    mineNow.forEach(c => { if (!ids.has(c.id)) { const r = doc(db, 'chars', c.id); (V2 && OWN.c.has(c.id) ? batch([['del', r], ['del', ownRef('c', c.id)]]) : deleteDoc(r)).catch(() => { }) } });
    // 画面をすぐ変えるため、届く前に手元の一覧も更新する
    allChars = allChars.filter(c => c.by !== uid).concat(L.slice(0, 5).map(c => ({ ...c, by: uid })));
    LS.set('ideabox.chars.all', allChars);
  };

  /* ---------- 月例IDEA総選挙 ---------- */
  const mk = () => { const d = new Date(); const r = (LS.get('ideabox.adm', {}) || {}).reset || 0, q = new Date(r); return d.getFullYear() + '-' + (d.getMonth() + 1) + (r && q.getFullYear() === d.getFullYear() && q.getMonth() === d.getMonth() ? '-r' + r.toString(36) : '') };
  const el = { m: null, c: null, votes: [] };
  const voted = {}, seeVoted = k => { if (k in voted) return; voted[k] = ''; onSnapshot(doc(db, 'voted', k + '_' + PID), d => { if (d.exists()) { voted[k] = String(d.data().v || ''); refresh() } }, () => { }) };
  const watchMonth = m => {
    if (el.m === m) return; el.m = m; el.c = null; el.votes = []; el.ok = false;
    const vq = query(collection(db, 'votes'), where('m', '==', m)), got = s => { if (el.m !== m) return; el.votes = s.docs.map(d => ({ ...sane(d.data()), id: d.id })); if (!(s.metadata && s.metadata.fromCache)) el.ok = true; refresh() };
    onSnapshot(doc(db, 'elec', m), d => { el.c = d.exists() ? sane(d.data().c) : null; refresh() }, () => { });
    onSnapshot(vq, { includeMetadataChanges: true }, got, () => { }); // 端末に残っていた古い票だけで1位を決めないように、確かめ終わったか（fromCache）も受け取る
    seeVoted(m); // 自分の票はどれか（本人しか読めない）
  };
  watchMonth(mk());
  const ex = { hof: {}, yaru: [], task: {} };
  live('elec', collection(db, 'elec'), collection(db, 'elec'), { t: 1 }, s => {
    ex.hof = {}; ex.yaru = []; ex.task = {}; odDocs = {}; odPicks = {};
    s.docs.forEach(d => { const id = d.id, x = d.data();
      if (id.startsWith('hof_')) { try { ex.hof[x.m] = sane(JSON.parse(x.h)) } catch (e) { } }
      else if (id.startsWith('odai_')) odDocs[id.slice(5)] = String(x.id || '');
      else if (id.startsWith('odpick_')) odPicks[id.slice(7)] = String(x.id || '');
      else if (id.startsWith('yaru_')) ex.yaru.push({ ...sane(x), id });
      else if (id.startsWith('task_')) { try { ex.task[x.m] = sane(JSON.parse(x.j)) } catch (e) { } } });
    refresh(); odGot('e', s);
  }, () => { });
  IBS.hofs = () => Object.values(ex.hof);
  IBS.hofPut = (m, h) => runTransaction(db, async tx => { const r = doc(db, 'elec', 'hof_' + m), g = await tx.get(r); if (!g.exists()) tx.set(r, { m, h: JSON.stringify(h), t: Date.now() }) }).catch(() => { });
  IBS.yaru = m => { if (V2) { const k = 'yaru_' + m, v = k + '_' + rid(); return batch([['set', doc(db, 'elec', v), { m, t: Date.now() }], ['set', doc(db, 'voted', k + '_' + PID), { m: k, v }]]).then(() => { voted[k] = v; refresh() }).catch(e => console.warn(e)) } return setDoc(doc(db, 'elec', 'yaru_' + m + '_' + PID), { m, by: uid, t: Date.now() }).catch(e => console.warn(e)) };
  IBS.yaruN = m => new Set(ex.yaru.filter(x => x.m === m).map(x => x.by || x.id)).size;
  IBS.yaruMe = m => { seeVoted('yaru_' + m); return !!voted['yaru_' + m] || ex.yaru.some(x => x.m === m && ids.has(x.by)) };
  IBS.tasks = m => ex.task[m] || null;
  IBS.taskPut = (m, T) => runTransaction(db, async tx => { const r = doc(db, 'elec', 'task_' + m), g = await tx.get(r); if (!g.exists()) tx.set(r, { m, j: JSON.stringify(T), t: Date.now() }) }).catch(() => { });
  IBS.aiTasks = async (m, idea) => {
    if (ex.task[m]) return ex.task[m];
    const prompt = `あなたは大学の起業部の頼れる先輩です。部の月例アイデア総選挙で、次のアイデアが1位になりました。
「${cut(idea, 300)}」
部員（大学生・お金はほぼ0円・時間は放課後だけ）が、来月までに実際に動き出すための「最初の3つのタスク」を作ってください。
- 1つ30字以内。今週すぐできる小さい行動にする（聞きに行く・試作する・数える・見せるなど）。
- 1つ目はいちばん簡単なもの。3つ目は「来月の総選挙で報告できる形」にする。
- 実在の会社名やでっちあげの数字は使わない。
次の形のJSONだけを返す: {"tasks":["…","…","…"]}`;
    const out = await gem({}, { prompt, parse: o => o && Array.isArray(o.tasks) && o.tasks.length >= 3 ? { tasks: o.tasks.slice(0, 3).map(t => cut(String(t), 40)) } : null });
    if (!out) return null;
    try { await runTransaction(db, async tx => { const r = doc(db, 'elec', 'task_' + m), g = await tx.get(r); if (!g.exists()) tx.set(r, { m, j: JSON.stringify(out.tasks), t: Date.now() }) }) } catch (e) { }
    return out.tasks;
  };
  IBS.elecC = m => { watchMonth(m); return el.m === m ? el.c : null };
  IBS.ensureElec = (m, c) => runTransaction(db, async tx => { const r = doc(db, 'elec', m), g = await tx.get(r); if (!g.exists()) tx.set(r, { c, t: Date.now() }) }).catch(() => { });
  const oldVote = m => el.votes.find(x => x.m === m && ids.has(x.by));
  IBS.vote = (m, p) => {
    if (V2 && !oldVote(m)) { if (voted[m]) return updateDoc(doc(db, 'votes', voted[m]), { pid: p }).catch(e => console.warn(e));
      const v = rid(); return batch([['set', doc(db, 'votes', v), { m, pid: p }], ['set', doc(db, 'voted', m + '_' + PID), { m, v }]]).then(() => { voted[m] = v; refresh() }).catch(e => console.warn(e)) }
    return setDoc(doc(db, 'votes', m + '_' + PID), { m, pid: p, by: uid, t: Date.now() }).catch(e => console.warn(e)) };
  IBS.myVote = m => { const v = oldVote(m) || el.votes.find(x => x.m === m && voted[m] && x.id === voted[m]); return v ? v.pid : null };
  IBS.votesOK = m => el.m === m && !!el.ok;
  // 25日12:00をすぎてからの票は数えない
  const voteEnd = m => { const [y, k] = m.split('-').map(Number); return new Date(y, k - 1, 25, 12).getTime() };
  IBS.voteCount = (m, pid) => el.votes.filter(v => v.m === m && v.pid === pid && !(v.t >= voteEnd(m))).length;

  /* ---------- AI部員の当番（みんなの中で1回だけ動く） ---------- */
  IBS.claimAI = () => runTransaction(db, async tx => {
    const r = doc(db, 'meta', 'ai'), g = await tx.get(r), last = g.exists() ? g.data().last : 0, T = Date.now();
    if (T - last < 15 * 60e3) return null;
    tx.set(r, { last: T });
    return last || T - 3 * 36e5;
  });

  /* ---------- 合成のAI（Gemini・無料枠）：同じ組み合わせの答えはみんなで使い回す ---------- */
  // Firebaseコンソールの「AI Logic」で Gemini Developer API を有効にすると動く。動かないときは手作りのヒントだけが出る。
  const AIV = '12.11.0', AICDN = 'https://www.gstatic.com/firebasejs/' + AIV + '/';
  const MODELS = ['gemini-4-hydrogen', 'gemini-3-flash', 'gemini-2.5-flash-lite', 'gemini-2.5-flash'];
  let aiMods = null, aiOff = false;
  const aiLoad = async () => {
    if (aiMods) return aiMods;
    const [A2, AI] = await Promise.all([import(AICDN + 'firebase-app.js'), import(AICDN + 'firebase-ai.js')]);
    const app2 = (A2.getApps().find(a => a.name === 'ib-ai')) || A2.initializeApp(CONF, 'ib-ai');
    const ai = AI.getAI(app2, { backend: new AI.GoogleAIBackend() });
    return (aiMods = { AI, ai });
  };
  const pickJSON = t => { if (!t) return null; const i = t.indexOf('{'), j = t.lastIndexOf('}'); if (i < 0 || j < i) return null; try { return JSON.parse(t.slice(i, j + 1)) } catch (e) { return null } };
  const cut = (v, n) => String(v || '').replace(/\s+/g, ' ').trim().slice(0, n);
  const clean = o => {
    if (!o) return null;
    const pitch = cut(o.line || o.pitch, 120), cat = cut(o.catch || o.title, 24);
    if (pitch.length < 10) return null;
    const out = { pitch, catch: cat, v: 3 };
    const T = o.think || o.detail;
    if (T && typeof T === 'object') {
      const d = {}; ['who', 'scene', 'how', 'twist', 'risk', 'first'].forEach(k => { const v = cut(T[k], 260); if (v.length >= 6) d[k] = v });
      if (Object.keys(d).length >= 3) out.detail = d;
    }
    return out;
  };
  const aiDay = () => new Date(Date.now() - 17 * 36e5).toDateString();   // 無料枠が戻る時刻（日本の夕方5時ごろ）で日をくぎる
  const AICAP = 40;
  async function aiGate() { try { const g = await getDoc(doc(db, 'meta', 'aiday')), d = g.exists() ? g.data() : {}; return !(d.d === aiDay() && (d.full || (d.n || 0) >= AICAP)) } catch (e) { return true } }
  function aiMark(full) { const r = doc(db, 'meta', 'aiday'); runTransaction(db, async tx => { const g = await tx.get(r), d = g.exists() ? g.data() : {}, same = d.d === aiDay(); tx.set(r, { d: aiDay(), n: (same ? d.n || 0 : 0) + (full ? 0 : 1), full: !!full || (same && !!d.full) }) }).catch(() => { }) }
  IBS.aiLeft = async () => { try { const g = await getDoc(doc(db, 'meta', 'aiday')), d = g.exists() ? g.data() : {}; return d.d === aiDay() ? (d.full ? 0 : Math.max(0, AICAP - (d.n || 0))) : AICAP } catch (e) { return null } };
  async function gem(req, P) {
    if (aiOff || (IBS.adm && IBS.adm.aiOff)) return null;
    if (!(await aiGate())) return null;
    const used = LS.get('ideabox.aiuse', {}), day = new Date().toDateString();
    if (used.d === day && used.n >= 6) return null;   // 1台あたり1日6回まで（みんなの無料枠を守る）
    let M; try { M = await aiLoad() } catch (e) { console.warn('[IDEA BOX] AIを読み込めませんでした', e); aiOff = true; return null }
    const src = x => `「${cut(x.t, 160)}」${x.p ? `（この紙は前の合成で生まれたもの。そのときのひらめき：${cut(x.p, 160)}）` : ''}`;
    const prompt = P ? P.prompt : `あなたは大学の起業部の部室にいる、発想がぶっ飛んでいて話のうまい先輩です。部員が2枚の紙を合成しました（これで${req.depth || 1}回目の合成）。
紙A（${req.a.g}）: ${src(req.a)}
紙B（${req.b.g}）: ${src(req.b)}
合成の名前:「${cut(req.title, 40)}」

この2枚だけを材料に、常識にとらわれずに「これ、もしかしたら化けるかも」と思わせるアイデアを、じっくり考えてから書いてください。
まず頭の中で、2枚それぞれの「本当の困りごと・面白さ」を言い当て、ふつうの人が思いつく組み合わせ方を3つ出して捨て、そのうえで意外な組み合わせ方を選んでください（この考えた過程は書かなくていい）。
- 困りごとの解決に限らない。遊び・お店・イベント・作品・仕組み・未来の当たり前、何でもいい。
- 「アプリを作る」だけで終わる案はなし。実在の会社名や数字をでっちあげない。
- 話し言葉で、部室で先輩が話すように。前置きや箇条書きの記号は使わない。
返すもの:
- catch: 15字以内のキャッチコピー
- line: カードに載せる一文。40字以内で、景色が浮かぶように言い切る
- think: くわしい考え。各項目60〜140字くらい
  - who: だれの、どんな気持ちに刺さるか
  - scene: それが使われている具体的な場面（時間・場所・人の動き）
  - how: しくみ。どう回るか、なぜ続くか
  - twist: ふつうの案とちがう「ひとひねり」はどこか
  - risk: うまくいかなそうな点と、その逃げ道
  - first: 部員が今週、お金をかけずに試せる最初の一歩
次の形のJSONだけを返す（前後に文章を書かない）: {"catch":"…","line":"…","think":{"who":"…","scene":"…","how":"…","twist":"…","risk":"…","first":"…"}}`;
    const tries = [], good = LS.get('ideabox.aimodel', ''), bad = new Set();
    [good].concat(MODELS.filter(m => m !== good)).filter(Boolean).forEach(m => { tries.push({ m, g: false }) });
    for (const t of tries) {
      if (bad.has(t.m)) continue;
      try {
        const model = M.AI.getGenerativeModel(M.ai, Object.assign({ model: t.m, generationConfig: { temperature: 1.0, maxOutputTokens: P ? 900 : 4096 } }, t.g ? { tools: [{ googleSearch: {} }] } : {}));
        const r = await model.generateContent(prompt), res = r.response, txt = res.text();
        const out = P ? P.parse(pickJSON(txt)) : clean(pickJSON(txt));
        if (!out) continue;
        out.model = t.m;
        LS.set('ideabox.aimodel', t.m); aiMark(false);
        LS.set('ideabox.aiuse', { d: day, n: (used.d === day ? used.n : 0) + 1 });
        return out;
      } catch (e) {
        const msg = String(e && (e.message || e));
        console.warn('[IDEA BOX] AI', t.m, t.g ? '検索あり' : '検索なし', msg.slice(0, 160));
        if (/not found|is not supported|404/i.test(msg)) bad.add(t.m);
        if (/api-not-enabled|PERMISSION_DENIED|not been used|disabled|API key not valid/i.test(msg)) { aiOff = true; return null }
        if (/quota|429|RESOURCE_EXHAUSTED/i.test(msg) && !t.g) { aiMark(true); return null }
      }
    }
    return null;
  }
  IBS.aiFuse = async (key, req) => {
    const r = doc(db, 'aifuse', key);
    try { const g = await getDoc(r); if (g.exists()) { const d = sane(g.data()); if (d && d.pitch) return d } } catch (e) { }
    const out = await gem(req);
    if (!out) return null;
    try { await setDoc(r, Object.assign({ ideas: [] }, out, { t: Date.now() }, V2 ? {} : { by: uid })) } catch (e) { console.warn('[IDEA BOX] aifuse保存', e) }
    return out;
  };

  /* ---------- 引き継ぎコード（機種変更・別のブラウザへ） ---------- */
  // この端末の記録（保管庫・履歴・ゲームの記録など）を固めて、24時間だけ置いておく。コードを知っている部員の端末だけが1回受け取れる。
  const SKIP = new Set(['ib.member', 'ib.shared', 'ib.act', 'ideabox.board', 'ideabox.chars.all']);
  const AB = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  const newCode = () => { const a = new Uint8Array(8); crypto.getRandomValues(a); const c = [...a].map(x => AB[x % 32]).join(''); return c.slice(0, 4) + '-' + c.slice(4) };
  const b64 = u8 => { let s = ''; for (let i = 0; i < u8.length; i += 32768) s += String.fromCharCode.apply(null, u8.subarray(i, i + 32768)); return btoa(s) };
  const unb64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
  const pipe = async (u8, T) => new Uint8Array(await new Response(new Blob([u8]).stream().pipeThrough(new T('gzip'))).arrayBuffer());
  const pack = async () => {
    const o = { v: 1, ls: {}, mine: {} };
    for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (!SKIP.has(k)) o.ls[k] = localStorage.getItem(k) }
    (LS.get('ideabox.board', []) || []).forEach(p => { if (p && p.mine && Object.keys(p.mine).length) o.mine[p.id] = p.mine });
    const raw = new TextEncoder().encode(JSON.stringify(o));
    if (window.CompressionStream) { try { return 'z' + b64(await pipe(raw, CompressionStream)) } catch (e) { } }
    return 'j' + b64(raw);
  };
  const unpack = async s => {
    const u8 = unb64(s.slice(1));
    const raw = s[0] === 'z' ? await pipe(u8, DecompressionStream) : u8;
    return JSON.parse(new TextDecoder().decode(raw));
  };
  const norm = c => String(c || '').normalize('NFKC').toUpperCase().replace(/[^A-Z0-9]/g, '');
  const fmt = c => { c = norm(c); return c.length === 8 ? c.slice(0, 4) + '-' + c.slice(4) : null };
  IBS.xferMake = async () => {
    const data = await pack(), N = 900000, parts = [];
    for (let i = 0; i < data.length; i += N) parts.push(data.slice(i, i + N));
    if (parts.length > 12) throw new Error('big');
    const prev = mdata.prev || [], exp = Date.now() + 24 * 36e5;
    for (let tries = 0; tries < 4; tries++) {
      const code = newCode();
      try {
        await setDoc(doc(db, 'xfer', code), { by: uid, prev, exp, n: parts.length, d: parts[0] });
      } catch (e) { continue }
      for (let i = 1; i < parts.length; i++) await setDoc(doc(db, 'xfer', code + '-' + i), { by: uid, prev, exp, d: parts[i] });
      return { code, exp, bytes: data.length };
    }
    throw new Error('code');
  };
  IBS.xferTake = async (input) => {
    const code = fmt(input);
    if (!code) return { ng: 'form' };
    let g;
    try { g = await getDoc(doc(db, 'xfer', code)) } catch (e) { return { ng: 'none' } }
    if (!g.exists()) return { ng: 'none' };
    const x = g.data();
    if (!(x.exp > Date.now())) return { ng: 'old' };
    if (x.by === uid) return { ng: 'self' };
    let data = x.d;
    for (let i = 1; i < (x.n || 1); i++) data += (await getDoc(doc(db, 'xfer', code + '-' + i))).data().d;
    const o = await unpack(data);
    // 前の端末で投稿したもの・誕生させたキャラを、この端末でも自分のものとして扱えるようにする
    const prev = [x.by, ...(x.prev || [])];
    try { await updateDoc(doc(db, 'members', uid), { prev, xc: code }) } catch (e) { console.warn('[IDEA BOX] link', e) }
    // 記録を書き戻す
    Object.entries(o.ls || {}).forEach(([k, v]) => { if (!SKIP.has(k)) try { localStorage.setItem(k, v) } catch (e) { } });
    const B = LS.get('ideabox.board', []) || [];
    B.forEach(p => { if (o.mine && o.mine[p.id]) p.mine = o.mine[p.id] });
    LS.set('ideabox.board', B);
    for (let i = (x.n || 1) - 1; i >= 0; i--) deleteDoc(doc(db, 'xfer', i ? code + '-' + i : code)).catch(() => { });
    return { ok: true };
  };

  /* ---------- 管理者（お知らせ・メンテナンス・AI停止・全員更新・紙の削除） ---------- */
  // 管理者の合言葉もルールの中にだけある（GitHubのルールは '__KANRI__' のまま）
  let admin = false;
  try { admin = (await getDoc(doc(db, 'admins', uid))).exists() } catch (e) { admin = false }
  IBS.isAdmin = () => admin;
  IBS.adminJoin = async w => { try { await setDoc(doc(db, 'admins', uid), { code: String(w || '').slice(0, 60), t: Date.now() }); admin = true; try { window.dispatchEvent(new Event('ib-adminjoin')) } catch (e) { } return true } catch (e) { return false } };
  IBS.adm = LS.get('ideabox.adm', {}) || {};
  onSnapshot(doc(db, 'meta', 'admin'), s => { IBS.adm = s.exists() ? s.data() || {} : {}; LS.set('ideabox.adm', IBS.adm); if (IBS.resetCheck) IBS.resetCheck(IBS.adm.reset || 0).then(d => { if (d) setTimeout(() => location.reload(), 300) }); try { window.dispatchEvent(new Event('ib-admin')) } catch (e) { } }, () => { });
  IBS.admSet = patch => setDoc(doc(db, 'meta', 'admin'), patch, { merge: true });
  IBS.admIdeas = () => rawIdeas.slice();
  IBS.admChars = () => allChars.slice();
  IBS.admDel = (col, id) => deleteDoc(doc(db, col, id));

  /* 前の形の「だれの物か」を外す（管理者が1回だけ）。中身・返信・票の数は変えない。途中で止まっても、もう一度押せば続きから */
  const OLD = { ideas: x => 'by' in x, chars: x => 'by' in x, aifuse: x => 'by' in x, votes: x => 'by' in x, elec: x => 'by' in x, board: x => /^u:/.test(x.by) || (x.reps || []).some(r => /^u:/.test(r.by)) };
  IBS.anonLeft = async () => { const L = []; for (const c of Object.keys(OLD)) (await getDocs(collection(db, c))).docs.forEach(d => { if (OLD[c](d.data() || {})) L.push([c, d.id]) }); return L };
  const moveOne = (c, id) => runTransaction(db, async tx => {
    const r = doc(db, c, id), g = await tx.get(r); if (!g.exists()) return; const { by, ...x } = g.data(); if (!OLD[c](g.data())) return;
    if (c === 'board') { const N = {}, S = [], f = b => { if (!/^u:/.test(b)) return b; if (!N[b]) { N[b] = 'n:' + rid(); S.push(N[b]); } return N[b] }, d = { ...x, by: f(by), reps: (x.reps || []).map(q => ({ ...q, by: f(q.by) })) };
      Object.entries(N).forEach(([b, w]) => tx.set(ownRef('b', id, w), { p: b.slice(2), c: 'b', k: id, w })); tx.set(r, d) }
    else if (c === 'ideas' || c === 'chars') { tx.set(ownRef(c[0], id), { p: by, c: c[0], k: id }); tx.set(r, x) }
    else if (c === 'votes' || id.startsWith('yaru_')) { const y = c === 'elec', k = (y ? 'yaru_' : '') + x.m, p = id.slice(k.length + 1), v = (y ? k + '_' : '') + rid(); tx.set(doc(db, c, v), y || x.t >= voteEnd(x.m) ? x : { m: x.m, pid: x.pid }); tx.set(doc(db, 'voted', k + '_' + p), { m: k, v }); tx.delete(r) }
    else tx.set(r, x);
  });
  IBS.anonMove = async tell => { const L = await IBS.anonLeft(); let ng = 0; for (let i = 0; i < L.length; i++) { try { await moveOne(...L[i]) } catch (e) { ng++; console.warn('[IDEA BOX] anon', L[i][0], e) } tell && tell(i + 1, L.length) } return { n: L.length, ng } };

  /* ---------- 困った紙の知らせ（だれが知らせたかは残さない。読めるのは管理者だけ） ---------- */
  const fdRef = (c, k) => doc(db, 'flagdone', c + '_' + k + '_' + PID), fCol = { i: 'ideas', b: 'board' };
  IBS.flags = []; IBS.flagOK = false; let flOn = 0;
  const watchFlags = () => { if (!admin || flOn) return; flOn = 1; onSnapshot(collection(db, 'flag'), s => { IBS.flagOK = true; IBS.flags = s.docs.map(d => ({ id: d.id, ...sane(d.data()) })); try { window.dispatchEvent(new Event('ib-flags')) } catch (e) { } }, () => { flOn = 0 }) };
  watchFlags(); window.addEventListener('ib-adminjoin', watchFlags);
  IBS.flagDone = async (c, k) => (await getDoc(fdRef(c, k))).exists();
  IBS.flagSend = (c, k, w) => batch([['set', doc(db, 'flag', rid()), { c, k, w }], ['set', fdRef(c, k), { c }]]);
  const unflag = f => Promise.all(f.ids.map(id => deleteDoc(doc(db, 'flag', id))));
  // 紙ごとにまとめて、本物を1枚ずつ読む（新しい300枚・150枚の外でも見られる）。もう無い紙の知らせは片づける
  IBS.flagRead = async () => {
    const M = new Map(); IBS.flags.forEach(f => { if (!fCol[f.c]) return; const m = M.get(f.c + f.k) || { c: f.c, k: String(f.k), w: {}, ids: [] }; m.w[f.w] = (m.w[f.w] || 0) + 1; m.ids.push(f.id); M.set(f.c + f.k, m) });
    const L = await Promise.all([...M.values()].map(async m => { const g = await getDoc(doc(db, fCol[m.c], m.k)); if (!g.exists()) { if (!(g.metadata && g.metadata.fromCache)) unflag(m).catch(() => { }); return null } const x = g.data(); return { ...m, key: String(x.key || m.k), idea: sdec(String(x.ij || '')) || {}, reps: (x.reps || []).map(r => ({ text: String(r.text || ''), t: r.t || 0 })) } }));
    return L.filter(Boolean).sort((a, b) => b.ids.length - a.ids.length);
  };
  IBS.flagDo = async (f, a, r) => {
    if (a === 'rep') return runTransaction(db, async tx => { const q = doc(db, 'board', f.k), g = await tx.get(q); if (g.exists()) tx.update(q, { 'aiSeen.u': stamp(), reps: (g.data().reps || []).filter(z => !(String(z.text || '') === r.text && (z.t || 0) === r.t)) }) });
    if (a === 'del') { // 同じ紙が、箱と部室の両方にあれば、どちらも消す
      const twin = f.c === 'i' ? (await getDocs(query(collection(db, 'board'), where('key', '==', f.k)))).docs.map(d => ['board', d.id]) : [['ideas', f.key]];
      await deleteDoc(doc(db, fCol[f.c], f.k)); await Promise.all(twin.map(([c, k]) => deleteDoc(doc(db, c, k)))) }
    return unflag(f);
  };

  /* ---------- アプリの感想（だれの答えかは残さない。読めるのは管理者だけ） ---------- */
  const askMark = r => doc(db, 'askdone', r + '_' + PID);
  IBS.surveyDone = async r => (await getDoc(askMark(r))).exists();
  IBS.surveySend = (r, a, x) => runTransaction(db, async tx => {
    const id = [...crypto.getRandomValues(new Uint8Array(12))].map(n => (n % 36).toString(36)).join('');
    tx.set(doc(db, 'ask', id), { r, a, x }); tx.set(askMark(r), { r }) });
  IBS.surveyDrop = async r => Promise.all((await getDocs(query(collection(db, 'ask'), where('r', '==', r)))).docs.map(d => deleteDoc(doc(db, 'ask', d.id))));
  IBS.surveyRead = async r => (await getDocs(query(collection(db, 'ask'), where('r', '==', r)))).docs.map(d => ({ id: d.id, ...sane(d.data()) })).sort((a, b) => a.id < b.id ? -1 : 1);

  await Promise.race([Promise.all([boardFirst, charsFirst]), new Promise(r => setTimeout(r, 8000))]);
  IBS.uid = uid; IBS.me = me; IBS.on = true; try { window.dispatchEvent(new Event('ib-ready')) } catch (e) { }
  IBS.flushPosts().catch(e => console.warn(e));
  document.documentElement.dataset.shared = '1';
  refresh();
}

/* 合言葉の画面と、つながらないときの画面の見た目 */
function gateCss() {
  const st = document.createElement('style');
  st.textContent = `.gate{position:fixed;inset:0;z-index:200;display:grid;place-items:center;background:radial-gradient(ellipse at 50% 40%,rgba(30,22,14,.86),rgba(4,3,2,.97));backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);padding:20px}
.gate .gbox{width:min(340px,100%);display:grid;gap:14px;justify-items:center;padding:26px 22px 22px;border-radius:14px;background:linear-gradient(#3a2a1a,#22180e);box-shadow:inset 0 0 0 3px #c9a45e,inset 0 0 0 5px #22180e,0 18px 40px rgba(0,0,0,.6);color:#f6e2b4;text-align:center}
.gate h2{margin:0;font:400 26px/1.1 var(--f-sign,sans-serif);color:#ffe9b0;letter-spacing:.04em}
.gate p{margin:0;font:400 13px/1.6 var(--f-ui,sans-serif);opacity:.85}
.gate input{width:100%;min-height:48px;padding:0 14px;border-radius:10px;border:0;background:#fff8e6;color:#2b1d0a;font:400 18px/1 var(--f-led,monospace);text-align:center;letter-spacing:.12em}
.gate button{width:100%;min-height:50px;border-radius:25px;border:0;font:400 17px/1 var(--f-ui,sans-serif);color:#fff;background:radial-gradient(circle at 40% 30%,#ff8a70,#c8261c 60%,#6e0c08);box-shadow:0 5px 0 #4a0805;cursor:pointer}
.gate button:active{transform:translateY(4px);box-shadow:0 1px 0 #4a0805}
.gate .gbox button.sub{min-height:44px!important;background:none!important;box-shadow:none!important;color:#fff6e4cc!important;font-size:15px!important;text-decoration:underline;text-underline-offset:5px}
.gate button.shr{display:flex;align-items:center;justify-content:center;gap:10px;text-decoration:none!important}
.gate button.shr i{flex:none;width:20px;height:20px;border-radius:5px;box-shadow:inset 0 0 0 2px #fff6e4aa;display:grid;place-items:center;font:700 15px/1 sans-serif;color:#1c1206}
.gate button.shr[aria-pressed=true]{color:#ffd98f!important}.gate button.shr[aria-pressed=true] i{background:#ffd98f;box-shadow:none}.gate button.shr[aria-pressed=true] i::before{content:"✓"}
.gate .gbox p[hidden]{display:none!important}
.gate ol{margin:0;padding:0;list-style:none;width:100%;display:grid;gap:4px;counter-reset:n;text-align:left}
.gate li{counter-increment:n;display:grid;grid-template-columns:34px 1fr;align-items:center;min-height:46px;font:700 17px/1.5 var(--f-ui,sans-serif);color:#fff6e4}
.gate li::before{content:counter(n);font:700 24px/1 var(--f-ui,sans-serif);color:#ffd98f}
.gate li small{display:block;font:500 13px/1.3 var(--f-ui,sans-serif);opacity:.75}
.gate li svg{width:22px;height:22px;vertical-align:-4px;margin:0 3px;fill:none;stroke:#ffd98f;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.gate .ng{min-height:18px;font:400 13px/1.4 var(--f-ui,sans-serif);color:#ff9b8a}`;
  document.head.appendChild(st);
  return st;
}
/* はじめる場所の案内（2026-12-27）：iPhoneでは、Safari・ホーム画面のアプリ・LINEなどの中の画面が、それぞれ別の人になる。合言葉を入れる前に、いつも使う場所へ案内する */
const PLACE = (() => {
  const u = navigator.userAgent, ios = /iPhone|iPad|iPod/.test(u) || (/Macintosh/.test(u) && navigator.maxTouchPoints > 1), app = navigator.standalone === true || matchMedia('(display-mode: standalone)').matches;
  const line = /\bLine\//i.test(u), inn = !app && (line || /Instagram|FBAN|FBAV|Twitter|Discord|; wv\)/.test(u) || (ios && !/Safari\//.test(u)));
  return { ios, app, line, inn, pc: !ios && !/Android|Mobile/.test(u) };
})();
function guidePlace() {
  if (PLACE.app || !(PLACE.inn || PLACE.ios)) return Promise.resolve();
  return new Promise(done => {
    const st = gateCss(), g = document.createElement('div'); g.className = 'gate way';
    const sh = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3M8 7l4-4 4 4M7 11H5v10h14V11h-2"/></svg>';
    g.innerHTML = '<div class="gbox" role="dialog" aria-label="はじめる場所">' + (PLACE.inn
      ? `<h2>ブラウザで<br>開いてね</h2><p>ここで始めると、次に開いたとき<br>別の人になってしまいます。</p><button type="button" class="go">${PLACE.line ? 'ブラウザで開く' : 'リンクをコピー'}</button>`
      : `<h2>先に、アプリにする</h2><ol><li><span>共有${sh}を押す<small>ないときは「≡」か「…」の中</small></span></li><li><span>「ホーム画面に追加」<small>ないときは「表示を増やす」</small></span></li><li><span>増えたアイコンから開く</span></li></ol><p>ここで始めると、あとでアプリにしたとき<br>別の人になってしまいます。</p>`) + '<button type="button" class="sub">このまま始める</button></div>';
    document.body.appendChild(g);
    const go = g.querySelector('.go');
    if (go) go.onclick = async () => {
      const url = location.origin + location.pathname;
      if (PLACE.line) { location.href = url + '?openExternalBrowser=1'; return }
      try { await navigator.clipboard.writeText(url); go.textContent = 'コピーしました' } catch (e) { go.textContent = 'メニューから開いてね' }
    };
    g.querySelector('.sub').onclick = () => { g.remove(); st.remove(); done() };
  });
}
/* 合言葉の画面 */
async function askWord(tryWord) {
  await guidePlace();
  return new Promise(done => {
    const st = gateCss();
    const g = document.createElement('div'); g.className = 'gate';
    g.innerHTML = '<form class="gbox"><h2>合言葉は？</h2><p>部員だけの場所です。<br>合言葉は、Discordにあります。</p><input name="w" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="合言葉" maxlength="40"><div class="ng" role="status"></div><button type="submit">入る</button>' + (PLACE.pc ? '<button type="button" class="sub shr" aria-pressed="false"><i></i>部のPCなど、みんなで使う端末</button><p class="shp" hidden>帰るときに、ホームの「使い終わる」を押してね。スマホの自分で使うなら、入ったあとに「端末をつなぐ」へ。</p>' : PLACE.ios && PLACE.app ? '<p>前にSafariで使っていた人は、入ったあとに<br>「端末をつなぐ」で同じ人になれます。</p>' : '') + '</form>';
    document.body.appendChild(g);
    const f = g.querySelector('form'), inp = g.querySelector('input'), ng = g.querySelector('.ng'), bt = g.querySelector('button');
    setTimeout(() => inp.focus(), 100);
    const sb = g.querySelector('.shr'); if (sb) { const set = v => { sb.setAttribute('aria-pressed', v); g.querySelector('.shp').hidden = !v; try { v ? localStorage.setItem('ib.shared', '1') : localStorage.removeItem('ib.shared') } catch (e) { } }; let v = false; try { v = localStorage.getItem('ib.shared') === '1' } catch (e) { } set(v); sb.onclick = () => set(v = !v) }
    f.onsubmit = async e => {
      e.preventDefault(); const w = inp.value.trim(); if (!w) return;
      bt.disabled = true; ng.textContent = ''; bt.textContent = '確認中…'; inp.blur();
      const ok = await tryWord(w);
      bt.disabled = false; bt.textContent = '入る';
      if (ok) { window.__ungateT = Date.now(); bt.disabled = true; bt.textContent = 'ようこそ！'; g.style.pointerEvents = 'auto'; g.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 450, delay: 250, fill: 'forwards' }).finished.then(() => { g.remove(); st.remove(); window.__ungateT = Date.now() }); done() }
      else { ng.textContent = 'ちがうみたい。もう一度。'; inp.select(); f.animate([{ transform: 'translateX(0)' }, { transform: 'translateX(-8px)' }, { transform: 'translateX(8px)' }, { transform: 'translateX(0)' }], { duration: 240 }) }
    };
  });
}
