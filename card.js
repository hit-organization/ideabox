/* 出勤カード（星空の見た目）：連続の日数を1つ大きく、7日分は北斗七星の7つの星。くわしい記録は「これまでの記録」の中
   日数・ごほうび・休み券の計算は index.html の「出勤タイムカード」のまま。ここは見せ方だけ */
(() => {
  const C = document.getElementById('stc'); if (!C || !document.documentElement.classList.contains('sky')) return;
  const PT = [[4, 58], [20, 26], [35, 34], [50, 44], [57, 82], [86, 88], [93, 40]]; // 柄の先から順に、1日目〜7日目
  const c = document.createElement('div'); c.className = 'ngc'; C.append(c); const $ = s => c.querySelector(s);
  c.innerHTML = '<button class="ngx" aria-label="閉じる">✕</button><p class="ngl">連続出勤</p><p class="ngn"><b></b><span>日</span></p><div class="ngs" role="img"></div><p class="ngr" role="status"></p><i class="ngf"></i><button class="ngg"></button><button class="ngm">これまでの記録</button><div class="ngk" hidden></div>';
  const old = id => document.getElementById(id);
  $('.ngx').onclick = () => { if (!$('.ngk').hidden) return rec(false); old('stClose').click() };
  $('.ngg').onclick = () => old('stToday').click();
  const rec = v => { $('.ngk').hidden = !v; c.classList.toggle('rec', v) };
  $('.ngm').onclick = () => { IB.click && IB.click(); rec(true) };
  const got = r => r.gold ? '金の1枚' : r.tk ? 'ガチャ券' : r.gf ? '部員の好物' : `メダル${r.m}枚`;
  window.IBCard = {
    star: () => $('.ngs .new'),
    paint: ({ o, st, p, fresh, rw, ymd }) => {
      rec(false); $('.ngn b').textContent = st;
      $('.ngs').innerHTML = PT.map(([x, y], i) => `<i class="${i < p ? 'on' : ''}${fresh && i === p - 1 ? ' new' : ''}${i === 6 ? ' g' : ''}" style="--x:${x}%;--y:${y}%;--i:${i}"></i>`).join(''); $('.ngs').classList.toggle('full', !!fresh && p === 7); $('.ngs').setAttribute('aria-label', `7日のうち${p}日`);
      $('.ngr').textContent = fresh && rw ? `${got(rw)}をもらいました` : o.gold ? '次の1枚は、金の1枚です' : `あと${7 - p}日で、金の1枚`;
      const g = $('.ngg'), used = o.used === ymd(new Date()); g.disabled = used; g.textContent = used ? '今日の1枚は、また明日' : '今日の1枚を引く';
      const d = new Date(), y = d.getFullYear(), m = d.getMonth(), D = (n, k = '') => `<i class="${k}">${n}</i>`;
      $('.ngk').innerHTML = `<h3>${m + 1}月</h3><div class="ngc7">${[...'日月火水木金土'].map(w => D(w, 'w')).join('')}${D('').repeat(new Date(y, m, 1).getDay())}${Array.from({ length: new Date(y, m + 1, 0).getDate() }, (_, i) => { const k = ymd(new Date(y, m, i + 1)); return D(i + 1, o.days.includes(k) ? o.rest.includes(k) ? 'rs' : 'on' : '') }).join('')}</div><p>通算 <b>${o.days.length}</b>日</p><small>1日休んでも、週に1回だけは<br>連続がつながります${o.rest.length ? `（使った回数 ${o.rest.length}回）` : ''}</small>`;
    }
  };
})();
