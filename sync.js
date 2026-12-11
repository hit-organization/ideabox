// IDEA BOX：部員みんなで共有するための同期（Firebase）
// config.js に window.IB_FB（firebaseConfig）があるときだけ動く。無いとき・つながらないときは、その端末の中だけで動く。
// 共有するもの：投稿したアイデア（引く）、掲示板（紙・ステッカー・返信）、誕生キャラ、総選挙の候補と票
// 共有しないもの：保管庫、履歴、ゲームの記録（それぞれの端末に残る）
const IBS = (window.IBS = { on: false, me: null, uid: null, pool: () => [] });
const CONF = window.IB_FB;
const V = '10.12.2', CDN = 'https://www.gstatic.com/firebasejs/' + V + '/';
const LS = {
  get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d } catch (e) { return d } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)) } catch (e) { } }
};
const refresh = () => { try { window.IB && IB.refresh && IB.refresh() } catch (e) { } };
const clone = o => JSON.parse(JSON.stringify(o));
const dec = s => { try { return JSON.parse(s) } catch (e) { return null } };

const ungate = () => { window.__ungateT = Date.now(); document.documentElement.classList.remove('gating'); setTimeout(() => window.dispatchEvent(new Event('resize')), 60) };
if (CONF && CONF.apiKey) {
  // つながらないまま待たせない（初めての端末で15秒たっても進まなければ、読み込み失敗の案内を出す）
  const slow = setTimeout(() => { if (document.documentElement.classList.contains('gating')) failGate() }, 15000);
  boot().then(() => clearTimeout(slow)).catch(e => { clearTimeout(slow); console.warn('[IDEA BOX] 共有につながりませんでした。', e); if (document.documentElement.classList.contains('gating')) failGate(); else ungate() });
}
function failGate() {
  const g = document.createElement('div'); g.className = 'gate';
  g.style.cssText = 'position:fixed;inset:0;z-index:200;display:grid;place-items:center;background:#0b0806;color:#f6e2b4;font:400 15px/1.7 sans-serif;text-align:center;padding:24px';
  g.innerHTML = '<div>うまくつながりませんでした。<br>電波のよい所で、もう一度開いてください。<br><br><button style="padding:12px 26px;border-radius:22px;border:0;background:#c8261c;color:#fff;font:inherit">もう一度</button></div>';
  g.querySelector('button').onclick = () => location.reload();
  document.body.appendChild(g);
}

async function boot() {
  const [A, AU, F] = await Promise.all([import(CDN + 'firebase-app.js'), import(CDN + 'firebase-auth.js'), import(CDN + 'firebase-firestore.js')]);
  const app = A.initializeApp(CONF), auth = AU.getAuth(app), db = F.getFirestore(app);
  const user = await new Promise((res, rej) => {
    const un = AU.onAuthStateChanged(auth, u => { if (u) { un(); res(u) } });
    AU.signInAnonymously(auth).catch(rej);
  });
  const uid = user.uid, me = 'u:' + uid;
  const { collection, doc, setDoc, getDoc, updateDoc, deleteDoc, onSnapshot, query, orderBy, limit, where, increment, arrayUnion, runTransaction } = F;

  /* ---------- 部の合言葉（部員だけがデータを見られる） ---------- */
  // 合言葉の正解は Firestore のルールの中だけにあり、このコードには書かない。
  let member = false;
  try { member = (await getDoc(doc(db, 'members', uid))).exists() } catch (e) { member = false }
  if (!member) await askWord(async w => {
    try { await setDoc(doc(db, 'members', uid), { code: w, t: Date.now() }); return true } catch (e) { return false }
  });
  try { localStorage.setItem('ib.member', '1') } catch (e) { }
  // ブラウザに「このサイトのデータは消さないで」と頼む（対応しているブラウザだけ）
  try { navigator.storage && navigator.storage.persist && navigator.storage.persist() } catch (e) { }
  ungate();

  /* ---------- 引く：みんなの投稿 ---------- */
  let pool = [];
  onSnapshot(query(collection(db, 'ideas'), orderBy('t', 'desc'), limit(600)), s => {
    pool = s.docs.map(d => d.data()).filter(x => x.by !== uid).map(x => dec(x.ij)).filter(Boolean);
  }, e => console.warn('[IDEA BOX] ideas', e));
  IBS.pool = () => pool.slice();
  IBS.postIdea = idea => setDoc(doc(db, 'ideas', idea.id), { ij: JSON.stringify(idea), genre: idea.genre || 'other', by: uid, t: Date.now() }).catch(e => console.warn(e));
  IBS.unpostIdea = id => deleteDoc(doc(db, 'ideas', id)).catch(() => { });

  /* ---------- 掲示板 ---------- */
  const base = new Map();
  const toPost = d => {
    const x = d.data();
    return { id: d.id, key: x.key, idea: dec(x.ij) || {}, by: x.by, t: x.t || 0, rx: x.rx || {}, reps: x.reps || [], aiSeen: x.aiSeen || {} };
  };
  let boardReady;
  const boardFirst = new Promise(r => boardReady = r);
  onSnapshot(query(collection(db, 'board'), orderBy('t', 'desc'), limit(300)), s => {
    const prev = LS.get('ideabox.board', []) || [];
    const mine = Object.fromEntries(prev.map(p => [p.id, p.mine || {}]));
    base.clear();
    const B = s.docs.map(d => { const p = toPost(d); base.set(p.id, clone(p)); p.mine = mine[p.id] || {}; return p });
    LS.set('ideabox.board', B);
    boardReady(); refresh();
  }, e => { console.warn('[IDEA BOX] board', e); boardReady() });
  IBS.boardSaved = B => {
    for (const p of B) {
      if (p.sample) continue;
      const b = base.get(p.id);
      if (!b) {
        if (!(p.by === me || p.by === 'me')) continue;
        const data = { key: p.key || p.id, ij: JSON.stringify(p.idea), by: me, t: p.t || Date.now(), rx: p.rx || {}, reps: (p.reps || []).map(r => ({ ...r, by: r.by === 'me' ? me : r.by })), aiSeen: p.aiSeen || {} };
        setDoc(doc(db, 'board', p.id), data).catch(e => console.warn(e));
        const c = clone(p); c.by = me; base.set(p.id, c);
        continue;
      }
      const up = {};
      const keys = new Set([...Object.keys(p.rx || {}), ...Object.keys(b.rx || {})]);
      keys.forEach(k => { const d = (p.rx[k] || 0) - (b.rx[k] || 0); if (d) up['rx.' + k] = increment(d) });
      const seen = new Set((b.reps || []).map(r => r.by + '|' + r.t + '|' + r.text));
      const add = (p.reps || []).filter(r => !seen.has(r.by + '|' + r.t + '|' + r.text)).map(r => ({ by: r.by === 'me' ? me : r.by, text: String(r.text).slice(0, 400), t: r.t }));
      if (add.length) up.reps = arrayUnion(...add);
      Object.keys(p.aiSeen || {}).forEach(k => { if (!(b.aiSeen || {})[k]) up['aiSeen.' + k] = true });
      if (Object.keys(up).length) { updateDoc(doc(db, 'board', p.id), up).catch(e => console.warn(e)); base.set(p.id, clone(p)) }
    }
  };

  /* ---------- 誕生キャラ（1人5体まで） ---------- */
  let charsReady;
  const charsFirst = new Promise(r => charsReady = r);
  let allChars = [];
  onSnapshot(query(collection(db, 'chars'), orderBy('t', 'asc'), limit(400)), s => {
    allChars = s.docs.map(d => ({ ...d.data(), id: d.id }));
    LS.set('ideabox.chars.all', allChars);
    charsReady(); refresh();
  }, e => { console.warn('[IDEA BOX] chars', e); charsReady() });
  IBS.charsSaved = L => {
    const mineNow = allChars.filter(c => c.by === uid), ids = new Set(L.map(c => c.id));
    L.slice(0, 5).forEach(c => { if (!mineNow.some(x => x.id === c.id)) setDoc(doc(db, 'chars', c.id), { ...clone(c), by: uid, t: Date.now() }).catch(e => console.warn(e)) });
    mineNow.forEach(c => { if (!ids.has(c.id)) deleteDoc(doc(db, 'chars', c.id)).catch(() => { }) });
    // 画面をすぐ変えるため、届く前に手元の一覧も更新する
    allChars = allChars.filter(c => c.by !== uid).concat(L.slice(0, 5).map(c => ({ ...c, by: uid })));
    LS.set('ideabox.chars.all', allChars);
  };

  /* ---------- 月例IDEA総選挙 ---------- */
  const mk = () => { const d = new Date(); return d.getFullYear() + '-' + (d.getMonth() + 1) };
  const el = { m: null, c: null, votes: [] };
  const watchMonth = m => {
    if (el.m === m) return; el.m = m; el.c = null; el.votes = [];
    onSnapshot(doc(db, 'elec', m), d => { el.c = d.exists() ? d.data().c : null; refresh() }, () => { });
    onSnapshot(query(collection(db, 'votes'), where('m', '==', m)), s => { el.votes = s.docs.map(d => d.data()); refresh() }, () => { });
  };
  watchMonth(mk());
  IBS.elecC = m => { watchMonth(m); return el.m === m ? el.c : null };
  IBS.ensureElec = (m, c) => runTransaction(db, async tx => { const r = doc(db, 'elec', m), g = await tx.get(r); if (!g.exists()) tx.set(r, { c, t: Date.now() }) }).catch(() => { });
  IBS.vote = (m, pid) => setDoc(doc(db, 'votes', m + '_' + uid), { m, pid, by: uid, t: Date.now() }).catch(e => console.warn(e));
  IBS.myVote = m => { const v = el.votes.find(x => x.m === m && x.by === uid); return v ? v.pid : null };
  IBS.voteCount = (m, pid) => el.votes.filter(v => v.m === m && v.pid === pid).length;

  /* ---------- AI部員の当番（みんなの中で1回だけ動く） ---------- */
  IBS.claimAI = () => runTransaction(db, async tx => {
    const r = doc(db, 'meta', 'ai'), g = await tx.get(r), last = g.exists() ? g.data().last : 0, T = Date.now();
    if (T - last < 15 * 60e3) return null;
    tx.set(r, { last: T });
    return last || T - 3 * 36e5;
  });

  await Promise.race([Promise.all([boardFirst, charsFirst]), new Promise(r => setTimeout(r, 8000))]);
  IBS.uid = uid; IBS.me = me; IBS.on = true;
  document.documentElement.dataset.shared = '1';
  refresh();
}

/* 合言葉の画面 */
function askWord(tryWord) {
  return new Promise(done => {
    const st = document.createElement('style');
    st.textContent = `.gate{position:fixed;inset:0;z-index:200;display:grid;place-items:center;background:radial-gradient(ellipse at 50% 40%,rgba(30,22,14,.86),rgba(4,3,2,.97));backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);padding:20px}
.gate .gbox{width:min(340px,100%);display:grid;gap:14px;justify-items:center;padding:26px 22px 22px;border-radius:14px;background:linear-gradient(#3a2a1a,#22180e);box-shadow:inset 0 0 0 3px #c9a45e,inset 0 0 0 5px #22180e,0 18px 40px rgba(0,0,0,.6);color:#f6e2b4;text-align:center}
.gate h2{margin:0;font:400 26px/1.1 var(--f-sign,sans-serif);color:#ffe9b0;letter-spacing:.04em}
.gate p{margin:0;font:400 13px/1.6 var(--f-ui,sans-serif);opacity:.85}
.gate input{width:100%;min-height:48px;padding:0 14px;border-radius:10px;border:0;background:#fff8e6;color:#2b1d0a;font:400 18px/1 var(--f-led,monospace);text-align:center;letter-spacing:.12em}
.gate button{width:100%;min-height:50px;border-radius:25px;border:0;font:400 17px/1 var(--f-ui,sans-serif);color:#fff;background:radial-gradient(circle at 40% 30%,#ff8a70,#c8261c 60%,#6e0c08);box-shadow:0 5px 0 #4a0805;cursor:pointer}
.gate button:active{transform:translateY(4px);box-shadow:0 1px 0 #4a0805}
.gate .ng{min-height:18px;font:400 13px/1.4 var(--f-ui,sans-serif);color:#ff9b8a}`;
    document.head.appendChild(st);
    const g = document.createElement('div'); g.className = 'gate';
    g.innerHTML = '<form class="gbox"><h2>合言葉は？</h2><p>IDEA BOXは部員だけの場所です。<br>Discordのチャンネルに書いてある合言葉を入れてください。</p><input name="w" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="合言葉" maxlength="40"><div class="ng" role="status"></div><button type="submit">入る</button></form>';
    document.body.appendChild(g);
    const f = g.querySelector('form'), inp = g.querySelector('input'), ng = g.querySelector('.ng'), bt = g.querySelector('button');
    setTimeout(() => inp.focus(), 100);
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
