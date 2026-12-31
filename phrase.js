/* 文を、言葉の切れ目で改行する（2026-12-31）
   Chrome は CSS の word-break:auto-phrase でできるが、iPhone（Safari）はできず「だれか／を笑顔にするな／ら、」のように切れていた。
   できないブラウザでだけ、切ってよい所に <wbr> を入れて、ほかでは切れないようにする。文の中身（textContent）は変わらない */
(() => {
  if (!window.__noPhrase && window.CSS && CSS.supports('word-break', 'auto-phrase') || !(window.Intl && Intl.Segmenter)) return;
  const seg = new Intl.Segmenter('ja', { granularity: 'word' }), memo = new Map();
  const HIRA = /^[ぁ-んー]+$/, END = /^[、。，．！？!?…」』）)\]】〉》・ー〜～：:]/, OPEN = /[「『（(\[【〈《]$/, KAN = /^[一-龠々]+$/, NUM = /[0-9０-９.,]$/;
  /* 前の言葉につなげる、ひらがな */
  const TAIL = /^(が|の|を|に|へ|と|や|も|は|で|か|ね|よ|な|さ|ば|て|た|だ|し|ん|う|ず|ぬ|から|まで|だけ|ので|のに|けど|けれど|なら|たら|たり|です|ます|でし|まし|ませ|でした|ました|ません|ない|なく|なかっ|なけれ|たい|など|って|では|には|とは|でも|ても|より|ながら|くらい|ぐらい|しか|こそ|さえ|ほど|れる|られ|られる|せる|させ|させる|う|よう|そう|だっ|だろ|だろう|でしょ|でしょう|じゃ|ちゃ|とか|かも|かな|する|し|さ|せ|した|して|しい|いる|い|ある|ます|まい|らしい|みたい|っぽい|たち|さん|くん|ちゃん|け|く|き|り|る|れ|ら|ろ|め|み|つ|っ|え|げ|べ|び|じ|す|そ|ち|ぶ|む|ゆ|わ)+$/;
  const split = t => {
    if (memo.has(t)) return memo.get(t);
    const U = []; let last = '';
    for (const { segment: w } of seg.segment(t)) {
      const p = U[U.length - 1];
      const join = p !== undefined && (/^\s+$/.test(w) || !/\s$/.test(p) && (END.test(w) || OPEN.test(p) || !/[、。！？!?]$/.test(p) && (HIRA.test(w) && TAIL.test(w) || KAN.test(last) && KAN.test(w) && p.length + w.length <= 6 || NUM.test(last) && !HIRA.test(w) || /^[ァ-ヶー]+$/.test(last) && /^[ァ-ヶー]+$/.test(w) && p.length + w.length <= 8)));
      if (join) U[U.length - 1] += w; else U.push(w);
      last = w;
    }
    if (memo.size > 800) memo.clear(); memo.set(t, U); return U;
  };
  const SEL = '.sheet .tx,.mini .mt,.kc b,.ftl b,.kai,.kxo p,.gate .gbox p,.gdp b,.gdt p,.svs,.svq.end small,.agi,.empty,.note,.msq,.msp,.msnote,.shnote,.mbub,.mwb,.drama,#toast,.wdw b,.yhd b,.ffan,.fnone';
  const one = e => {
    if (e.closest('textarea,[contenteditable=true]')) return;
    const W = document.createTreeWalker(e, NodeFilter.SHOW_TEXT), T = []; while (W.nextNode()) if (W.currentNode.data.trim().length > 4) T.push(W.currentNode);
    let hit = 0;
    for (const n of T) {
      if (n.previousSibling && n.previousSibling.nodeName === 'WBR' || n.nextSibling && n.nextSibling.nodeName === 'WBR') { hit = 1; continue }
      const U = split(n.data); if (U.length < 2 && !/[ぁ-ん一-龠]/.test(n.data)) continue; hit = 1;
      if (U.length > 1) { const f = document.createDocumentFragment(); U.forEach((u, i) => { if (i) f.append(document.createElement('wbr')); f.append(u) }); n.replaceWith(f) }
    }
    if (hit && !e._ph) { e._ph = 1; e.style.setProperty('word-break', 'keep-all', 'important'); e.style.setProperty('overflow-wrap', 'anywhere', 'important') }
  };
  const run = r => { if (r.nodeType !== 1) return; const c = r.closest(SEL); if (c) one(c); else r.querySelectorAll(SEL).forEach(one) };
  new MutationObserver(L => { const D = new Set(); for (const m of L) { if ([...m.addedNodes].every(n => n.nodeName === 'WBR' || m.addedNodes.length > 1 && [...m.addedNodes].some(x => x.nodeName === 'WBR'))) continue; const c = m.target.closest && m.target.closest(SEL); if (c) D.add(c); else m.addedNodes.forEach(n => D.add(n)) } D.forEach(run) }).observe(document.documentElement, { childList: true, subtree: true });
  run(document.body); window.IBPhrase = split;
})();
