/* 星空の会場（2026-12-24 依頼者と決めた見た目。?sky=0 を開いた端末だけ前の見た目）
   ホーム＝プラネタリウム。箱が投影機で、ドームに広島の初夏の夜（6月の夜9時半ごろ・七夕の少し前）の本当の星空が映る。夏の大三角（ベガ・アルタイル・デネブ）が題字の下に来る。
   ・みんなの紙は、空の星になっている（星の色＝ジャンル）。引くと星が箱に降りて紙になり、入れると星が1つ増える
   ・部屋を開いているあいだと、書いているあいだは空を止める（電池のため）。重い端末では、自動で細かさを下げる
   星：HYG Database（astronexus, CC BY-SA 4.0）→ img/sky/stars.json［赤経°, 赤緯°, 等級, 色］
   天の川：Kevinmloch（Gaia EDR3, ESA/Gaia/DPAC, CC BY-SA 4.0）→ img/sky/mw.jpg（小さくしたもの） */
(() => {
const B = window.IBBox; if (!B || !B.on() || !document.documentElement.classList.contains('sky')) return;
const X$ = document.getElementById('bxh'), $ = s => X$.querySelector(s), still = matchMedia('(prefers-reduced-motion:reduce)').matches;
const box = $('.bbox'), title = $('#bxTheme'), rd = document.getElementById('reader'), pad = document.getElementById('pad');
box.insertAdjacentHTML('afterbegin', '<canvas class="sgl"></canvas><div class="shall"></div><canvas class="sfx"></canvas><i class="slamp"></i><button class="hot sslot" data-put="" aria-label="投函口（入れる）"></button><i class="smouth"></i>');
const cv2 = $('.sgl'), cv = $('.sfx'), lt = $('.slamp'), hall = $('.shall');
B.slot = () => $('.smouth');

let g = cv.getContext('2d'), W, H, D, S = [], BR = [], gl = [], tr = [], mine = [], last = 0, next = .8, T = [-9, -9, -8, -8], HZ, CY, K, ang = 0, M = [], HZ0 = 0, view = 0, q0 = window.__skyQ || 2.5, open = 0;
let sd = 7; const r = () => (sd = (sd * 16807) % 2147483647) / 2147483647, { sin, cos, PI } = Math;
/* 広島（北緯34.4度・東経132.5度）の、初夏の夜（6月7日 午後9時半ごろ）の空。東の空を見上げる */
const LAT = 34.4 * PI / 180, WIDE = [30 * PI / 180, -66 * PI / 180], TALL = [60 * PI / 180, -110 * PI / 180]; let [ALT, FACE] = TALL;
const day = Date.UTC(2026, 5, 7, 12, 38) / 864e5 + 2440587.5 - 2451545, LST = ((280.46062 + 360.98564737 * day + 132.45) % 360) * PI / 180;
const cam = () => {
  const L = LST + ang, cl = cos(LAT), sl = sin(LAT), cL = cos(L), sL = sin(L), ca = cos(FACE), sa = sin(FACE), cA = cos(ALT), sA = sin(ALT);
  const x = [cL, sL, 0], w = [sL, -cL, 0], So = x.map((v, i) => v * sl - (i == 2 ? cl : 0)), U = x.map((v, i) => v * cl + (i == 2 ? sl : 0)), f = So.map((v, i) => v * ca + w[i] * sa), R = So.map((v, i) => -v * sa + w[i] * ca);
  M = [R, f.map((v, i) => -v * sA + U[i] * cA), f.map((v, i) => v * cA + U[i] * sA)];
};
const pos = s => { const e = s.e, d = m => m[0] * e[0] + m[1] * e[1] + m[2] * e[2], z = 1 + d(M[2]); return z < .15 ? [-99, -99] : [W / 2 + 2 * K * d(M[0]) / z, CY - 2 * K * d(M[1]) / z] };
/* 画面の場所 → 空の場所 */
const toSky = (x, y) => { const px = (x - W / 2) / 2 / K, py = (CY - y) / 2 / K, q = px * px + py * py, v = [2 * px, 2 * py, 1 - q].map(a => a / (1 + q)); return [0, 1, 2].map(i => M[0][i] * v[0] + M[1][i] * v[1] + M[2][i] * v[2]) };
/* 部屋（保管庫・部室）に入ると、顔を上げて空だけを見る。view 0＝会場、1＝空 */
const UP = ['vault', 'club'], tilt = () => { const e = view * view * (3 - 2 * view); HZ = HZ0 + (H * 1.14 - HZ0) * e; CY = HZ - 2 * K * Math.tan(ALT / 2); box.style.setProperty('--tilt', (HZ - HZ0).toFixed(1) + 'px') };
const size = () => {
  W = X$.clientWidth; H = X$.clientHeight; if (!W || !H) return; D = Math.min(q0, devicePixelRatio || 1);
  X$.style.setProperty('--u', Math.min(W / 100, H * .004623) + 'px');
  for (const c of [cv, cv2]) { c.width = W * D; c.height = H * D }
  HZ0 = HZ = hall.offsetTop + hall.offsetHeight * .052; [ALT, FACE] = W > H ? WIDE : TALL; K = W > H ? Math.max(HZ, W / 3.8) : Math.max(HZ * .7 / 2 / Math.tan(ALT / 2), W / 2.31); CY = HZ - 2 * K * Math.tan(ALT / 2); tilt();
  const R = document.createRange(); R.selectNodeContents(title); const b = R.getBoundingClientRect(), f = parseFloat(getComputedStyle(title).fontSize);
  T = b.width ? [b.left - f * .15, b.top - f * .42, b.right + f * .15, b.bottom - f * .02] : [-9, -9, -8, -8];
};

/* ---- 空（WebGL。使えない端末では、明るい星だけを点で描く） ---- */
let G = null, P1, P2, buf, quad, N = 0, img;
const FS=`precision highp float;uniform vec2 R;uniform float K,CY,D,X;uniform mat3 M,Q;uniform sampler2D m;uniform float cA,sA;
float h1(float n){return fract(sin(n*127.1)*43758.5);}
void main(){vec2 P=vec2(gl_FragCoord.x/D-R.x*.5,CY-(R.y-gl_FragCoord.y/D))/(2.*K);float q=dot(P,P);vec3 v=vec3(2.*P,1.-q)/(1.+q);float al=asin(clamp(v.y*cA+v.z*sA,-1.,1.)),az=atan(v.x,v.z*cA-v.y*sA);
 vec3 e=M*v,g=Q*e;vec3 w=texture2D(m,vec2(.5-atan(g.y,g.x)/6.283185,.5+asin(clamp(g.z,-1.,1.))/3.141593)).rgb;float l=dot(w,vec3(.35,.45,.2));
 float a=max(al,0.),ext=1.-exp(-a*5.);
 vec3 c=mix(vec3(.030,.040,.092),vec3(.006,.008,.022),smoothstep(0.,1.1,a));c+=vec3(.62,.72,1.)*pow(l,1.3)*.46*ext*X;c+=mix(vec3(l),w,.6)*.05*ext*X;
 c+=vec3(.09,.12,.26)*exp(-a*5.)*.9+vec3(.60,.33,.16)*exp(-a*15.)*.42*(.75+.25*sin(az*2.+1.));
 // ドームの板のつぎ目
 float px=1./(2.*K*D);float s1=abs(fract(az/.19635+.5)-.5)*.19635*cos(al),s2=abs(fract(al/.2618+.5)-.5)*.2618;float sm=max(1.-smoothstep(0.,px*2.2,s1),1.-smoothstep(0.,px*2.2,s2));c*=1.-.13*sm*(1.-smoothstep(1.2,1.5,al));
 // 街と山の影
 float hh=.030+.020*sin(az*3.1+.6)+.011*sin(az*7.7+2.)+.004*sin(az*23.);float id=floor(az*62.),u=h1(id),b=step(.52,u)*(.026+.022*h1(id+9.))*step(-.7,sin(az*2.3+4.));float id2=floor(az*105.+.4);b=max(b,step(.6,h1(id2+50.))*(.018+.024*h1(id2+77.)));float ct=step(hh,b);hh=max(hh,b);
 float k=smoothstep(-px*1.2,px*1.2,al-hh);c=mix(vec3(.004,.005,.011),c,k);
 vec2 wc=vec2(az*620.,al*620.),wi=floor(wc),wf=fract(wc);if(ct>.5&&al>.012&&al<b-.004&&h1(wi.x*3.7+wi.y*91.3)>.93&&wf.x>.3&&wf.x<.75&&wf.y>.35&&wf.y<.75)c+=vec3(.55,.36,.16)*.6;
 c+=(fract(sin(dot(mod(gl_FragCoord.xy,61.),vec2(12.9898,78.233)))*43758.5453)-.5)/200.;gl_FragColor=vec4(c,1.);}`;
const VS=`precision highp float;attribute vec3 e;attribute vec4 c;attribute vec4 k;uniform mat3 M;uniform vec2 R;uniform float K,CY,D,t,cA,sA,tw,X;uniform vec4 T;varying vec4 vc;varying float vb;
void main(){vec3 v=e*M;v=vec3(dot(e,M[0]),dot(e,M[1]),dot(e,M[2]));vec2 p=vec2(R.x*.5,CY)+vec2(2.*K,-2.*K)*v.xy/(1.+v.z);float al=v.y*cA+v.z*sA;float a=c.a*smoothstep(.04,.24,al)*(1.-tw*k.y*(.5+.5*sin(t*k.z+k.w)))*X;
 vec2 b=smoothstep(T.xy-7.,T.xy+5.,p)*(1.-smoothstep(T.zw-5.,T.zw+7.,p));a*=1.-b.x*b.y;if(v.z<-.7)a=0.;gl_Position=vec4(p.x/R.x*2.-1.,1.-p.y/R.y*2.,0.,1.);gl_PointSize=k.x*D;vb=step(6.,k.x);vc=vec4(c.rgb,a);}`;
const PS=`precision mediump float;varying vec4 vc;varying float vb;void main(){float d=length(gl_PointCoord-.5)*2.;float a=vb>.5?exp(-d*d*42.)*1.3+exp(-d*7.)*.34*(1.-d):exp(-d*d*3.4)*(1.-d*d);a=max(a,0.)*vc.a;gl_FragColor=vec4(mix(vc.rgb,vec3(1.),vb*exp(-d*d*50.)*.7)*a,1.);}`;
const Q = [-.0548756, -.8734371, -.4838350, .4941094, -.4448296, .7469823, -.8676661, -.1980764, .4559838], ROOM = 80;
const row = s => [...s.e, s.c[0] / 255, s.c[1] / 255, s.c[2] / 255, s.al, s.sz, s.w, s.f, s.p];
const prog = (v, f) => {
  const p = G.createProgram(); for (const [t, s] of [[G.VERTEX_SHADER, v], [G.FRAGMENT_SHADER, f]]) { const h = G.createShader(t); G.shaderSource(h, s); G.compileShader(h); if (!G.getShaderParameter(h, G.COMPILE_STATUS)) throw Error(G.getShaderInfoLog(h)); G.attachShader(p, h) }
  G.linkProgram(p); const u = {}; for (let i = 0, n = G.getProgramParameter(p, G.ACTIVE_UNIFORMS); i < n; i++) { const a = G.getActiveUniform(p, i).name; u[a] = G.getUniformLocation(p, a) } return { p, u };
};
function start() {
  try {
    G = cv2.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'low-power' }); if (!G || G.isContextLost()) { G = null; return }
    P1 = prog('attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}', FS); P1.a = G.getAttribLocation(P1.p, 'a');
    P2 = prog(VS, PS); P2.a = [['e', 3, 0], ['c', 4, 12], ['k', 4, 28]].map(([n, c, o]) => [G.getAttribLocation(P2.p, n), c, o]);
    quad = G.createBuffer(); G.bindBuffer(G.ARRAY_BUFFER, quad); G.bufferData(G.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), G.STATIC_DRAW);
    G.bindTexture(G.TEXTURE_2D, G.createTexture()); G.pixelStorei(G.UNPACK_FLIP_Y_WEBGL, true); G.texImage2D(G.TEXTURE_2D, 0, G.RGB, G.RGB, G.UNSIGNED_BYTE, img);
    for (const [a, v] of [[G.TEXTURE_MIN_FILTER, G.LINEAR], [G.TEXTURE_MAG_FILTER, G.LINEAR], [G.TEXTURE_WRAP_S, G.REPEAT], [G.TEXTURE_WRAP_T, G.CLAMP_TO_EDGE]]) G.texParameteri(G.TEXTURE_2D, a, v);
    const f = new Float32Array((S.length + ROOM) * 11); S.forEach((s, i) => f.set(row(s), i * 11));
    buf = G.createBuffer(); G.bindBuffer(G.ARRAY_BUFFER, buf); G.bufferData(G.ARRAY_BUFFER, f, G.DYNAMIC_DRAW); put();
  } catch (e) { console.warn('[IDEA BOX] sky', e); G = null }
}
/* みんなの紙の星を、描く列のうしろに足す */
function put() { N = S.length + mine.length; if (!G || !mine.length) return; const f = new Float32Array(mine.length * 11); mine.forEach((s, i) => f.set(row(s), i * 11)); G.bindBuffer(G.ARRAY_BUFFER, buf); G.bufferSubData(G.ARRAY_BUFFER, S.length * 44, f) }
cv2.addEventListener('webglcontextlost', e => { e.preventDefault(); G = null }); cv2.addEventListener('webglcontextrestored', start);
const sky = t => {
  const X = still ? 1 : Math.min(1, t / 2.2);
  if (!G) { BR.concat(mine).forEach(s => { const p = pos(s); if (p[1] > 0 && p[1] < HZ - 14 && !off(p)) { g.fillStyle = `rgba(${s.c},${Math.min(1, s.al)})`; g.beginPath(); g.arc(p[0], p[1], Math.min(1.8, s.sz * .3), 0, 7); g.fill() } }); return }
  G.viewport(0, 0, cv2.width, cv2.height);
  const set = q => { G.useProgram(q.p); const u = q.u; G.uniform2f(u.R, W, H); G.uniform1f(u.K, K); G.uniform1f(u.CY, CY); G.uniform1f(u.D, D); G.uniform1f(u.X, X * X); G.uniform1f(u.cA, cos(ALT)); G.uniform1f(u.sA, sin(ALT)); G.uniformMatrix3fv(u.M, false, M.flat()) };
  set(P1); G.uniformMatrix3fv(P1.u.Q, false, [Q[0], Q[3], Q[6], Q[1], Q[4], Q[7], Q[2], Q[5], Q[8]]); G.disable(G.BLEND); G.bindBuffer(G.ARRAY_BUFFER, quad); [0, 1, 2].forEach(i => G.disableVertexAttribArray(i)); G.enableVertexAttribArray(P1.a); G.vertexAttribPointer(P1.a, 2, G.FLOAT, false, 0, 0); G.drawArrays(G.TRIANGLE_STRIP, 0, 4);
  set(P2); G.uniform1f(P2.u.t, t); G.uniform1f(P2.u.tw, still ? 0 : 1); G.uniform4f(P2.u.T, ...(open || view > .2 ? [-9, -9, -8, -8] : T)); G.enable(G.BLEND); G.blendFunc(G.ONE, G.ONE); G.bindBuffer(G.ARRAY_BUFFER, buf); P2.a.forEach(([l, n, o]) => { G.enableVertexAttribArray(l); G.vertexAttribPointer(l, n, G.FLOAT, false, 44, o) }); G.drawArrays(G.POINTS, 0, N);
};

/* ---- キラッ・流れる光 ---- */
const off = p => !open && view < .2 && p[0] > T[0] - 12 && p[0] < T[2] + 12 && p[1] > T[1] - 34 && p[1] < T[3] + 12;
const edge = y => Math.max(0, Math.min(1, (HZ - H * .02 - y) / (H * .07)));
const glint=(x,y,s,e)=>{const c=s.c.join(),L=s.len*(.35+.65*e)*(W<600?1:1.25);g.globalCompositeOperation='lighter';const h=g.createRadialGradient(x,y,0,x,y,L*.5);h.addColorStop(0,`rgba(${c},${.55*e})`);h.addColorStop(.3,`rgba(${c},${.13*e})`);h.addColorStop(1,`rgba(${c},0)`);g.fillStyle=h;g.beginPath();g.arc(x,y,L*.5,0,7);g.fill();
 for(let i=0;i<s.n;i++){const a=s.t+i*Math.PI*2/s.n,l=L*(i%2?s.k:1),X=Math.cos(a),Y=Math.sin(a),q=g.createLinearGradient(x,y,x+X*l,y+Y*l);q.addColorStop(0,`rgba(255,255,255,${e})`);q.addColorStop(.25,`rgba(${c},${.5*e})`);q.addColorStop(1,`rgba(${c},0)`);g.fillStyle=q;const w=.5+s.q*.55;g.beginPath();g.moveTo(x-Y*w,y+X*w);g.lineTo(x+X*l,y+Y*l);g.lineTo(x+Y*w,y-X*w);g.fill()}
 g.fillStyle=`rgba(255,255,255,${e})`;g.beginPath();g.arc(x,y,s.q*(1+.5*e),0,7);g.fill();g.globalCompositeOperation='source-over'};

let raf = 0, was = 0, slow = 0, cnt = 0, zero = 0;
const busy = () => document.hidden || document.querySelector('#lab.on,#arcade.on,#pview.on,.gate,.wdpg:not([hidden]),.shop2,.tpage.on') || pad.classList.contains('on');
function draw(ms) {
  raf = requestAnimationFrame(draw); if (!zero) zero = ms; const gap = ms - was;
  /* 流れる光があるとき以外は、1秒に30コマで足りる */
  const goal = UP.includes(location.hash.slice(1)) ? 1 : 0; if (!tr.length && gap < (goal && view === 1 ? 95 : view !== goal ? 14 : 28)) return; was = ms;
  if (busy()) { last = (ms - zero) / 1000; return }
  if (view !== goal) { view = still ? goal : goal ? Math.min(1, view + Math.min(260, gap) / 760) : Math.max(0, view - Math.min(260, gap) / 760); tilt() }
  if (gap < 400 && !goal && !window.__skyQ) { slow += gap; if (++cnt === 45) { if (slow / cnt > 46 && q0 > .8) { q0 = Math.max(.75, Math.min(q0, devicePixelRatio || 1) * .66); size() } slow = cnt = 0 } }
  const t = (ms - zero) / 1000, dt = Math.min(.05, t - last); last = t; open = rd.classList.contains('on'); if (!still) ang = .045 * sin(t * .024) - .01; cam(); g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, W, H); sky(t);
  if (t > next) { next = t + .55 + r() * 1.1; for (let i = 0; i < 30; i++) { const s = BR[r() * BR.length | 0], p = s && pos(s); if (p && p[0] > 14 && p[0] < W - 14 && p[1] > 14 && edge(p[1]) > .6 && !off(p) && !gl.some(q => q.s === s)) { gl.push({ s, t, d: .7 + r() * .7, m: still ? 0 : .55 + r() * .45 }); break } } }
  gl = gl.filter(q => { const u = (t - q.t) / q.d; if (u >= 1) return 0; const p = pos(q.s); glint(p[0], p[1], q.s, q.m * Math.pow(sin(PI * Math.pow(u, .55)), 2)); return 1 });
  tr = tr.filter(q => {
    const u = Math.min(1, (t - q.t) / q.d), v = q.up ? 1 - Math.pow(1 - u, 2.2) : u * u * (3 - 2 * u);
    for (let i = 0; i < 16; i++) { const z = Math.max(0, v - i * .013), x = (1 - z) ** 2 * q.a[0] + 2 * z * (1 - z) * q.c[0] + z * z * q.b[0], y = (1 - z) ** 2 * q.a[1] + 2 * z * (1 - z) * q.c[1] + z * z * q.b[1]; if (!i) glint(x, y, q.s, .9); else { g.fillStyle = `rgba(${q.s.c},${.32 * (1 - i / 16)})`; g.beginPath(); g.arc(x, y, 2.2 * (1 - i / 18), 0, 7); g.fill() } }
    if (u >= 1) { q.done(); return 0 } return 1;
  });
}
const fly = (s, a, b, d, up) => new Promise(done => tr.push({ s, a, b, up, d, t: last, c: [(a[0] + b[0]) / 2 + (a[0] < W / 2 ? -1 : 1) * W * .10, (a[1] + b[1]) / 2 - H * .05], done }));
const flash = (s, len) => gl.push({ s: { ...s, len, n: 4, t: PI / 2, k: .6, q: 2.3 }, t: last, d: 1, m: 1 });
const lamp = (k, d) => lt.animate([{ opacity: .5 }, { opacity: 1, scale: k, offset: .3 }, { opacity: .5 }], { duration: d, easing: 'ease-out' });
const mouth = () => { const b = B.slot().getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2] };

const tint = c => c < -.05 ? [176, 200, 255] : c < .2 ? [208, 222, 255] : c < .6 ? [244, 246, 255] : c < 1 ? [255, 242, 218] : c < 1.4 ? [255, 220, 176] : [255, 190, 146];
const mk = (ra, de, m, c) => {
  const F = Math.pow(10, -.4 * (m - 2)), k = tint(c + (r() - .5) * .25); ra *= PI / 180; de *= PI / 180;
  return { e: [cos(de) * cos(ra), cos(de) * sin(ra), sin(de)], c: k, m, q: Math.min(1.5, .5 + F * .4), p: r() * 7, F, n: [4, 4, 4, 6, 8, 2][r() * 6 | 0], t: r() < .6 ? PI / 2 : r() * 3, k: .35 + r() * .55, len: 12 + r() * 14 + Math.min(12, F * 3),
    sz: m < 2.6 ? Math.min(34, 10 + F * 4.8) : Math.max(1.5, Math.min(3.4, 1.45 + Math.pow(F, .42) * 2.1)) * (.9 + r() * .2), al: Math.min(1, m < 2.6 ? .62 + F * .25 : .09 + Math.pow(F, .52) * 1.05) * (.85 + r() * .3), w: .1 + r() * .28, f: .6 + r() * 2.6 };
};

/* ---- みんなの紙の星（新しい順に多くて40こ）。場所は紙ごとに決まっている ---- */
const COL = { trouble: [255, 205, 96], trend: [255, 158, 184], news: [150, 196, 255], ideal: [255, 250, 236], other: [255, 176, 112] };
/* 「できた」まで行った紙（grow.js）は、金色の大きい星で、いつも空にある */
const fin = () => window.IBGrow ? IBGrow.done() : [], isFin = id => fin().some(x => x.id === id);
const papers = () => { try { const own = IB.store.get().filter(x => (x.kind || 'mine') !== 'drawn' && !x.deleted), P = window.IBS && IBS.on ? IBS.pool() : []; const k = new Set(); return fin().concat(own, P).filter(x => x && x.id && !k.has(x.id) && k.add(x.id)) } catch (e) { return [] } };
const hash = s => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h ^= h >>> 15; h = Math.imul(h, 2246822519); return (h ^ h >>> 13) >>> 0 };
const place = id => { const h = hash(id), a = (h & 1023) / 1023, b = (h >>> 10 & 1023) / 1023, w = Math.min(W * .88, 900), y0 = Math.max(T[3], H * .1) + 18; return [W / 2 + (a - .5) * w, y0 + b * Math.max(20, HZ - H * .10 - y0)] };
const star = (i, at) => ({ ...mk(0, 0, 1.6, .9), id: i.id, e: toSky(...(at || place(i.id))), c: COL[i.genre] || COL.other, al: .55, sz: 8, w: .25, k: .6, len: 26, n: 4, t: PI / 2, ...(isFin(i.id) ? { c: [255, 190, 84], al: 1.25, sz: 36, w: .12, fin: 1 } : {}) });
let held = new Set();
const crowd = () => { if (!S.length || tr.length || !W || view) return; const L = papers().filter(i => !held.has(i.id)).slice(0, 40), old = new Map(mine.map(s => [s.id, s])); mine = L.map(i => { const s = old.get(i.id), p = s && pos(s); return s && !!s.fin === isFin(i.id) && p[0] > 8 && p[0] < W - 8 && p[1] < HZ - H * .04 ? s : star(i) }); put() };

/* 引く：その紙の星が、箱に降りる（はじまりの紙は、空の明るい星を1つ借りる） */
let cur = null;
B.fall = async (idea, wait) => {
  if (!BR.length) return wait(300);
  cur = mine.find(s => s.id === idea.id); if (!cur) { const c = BR.filter(s => { const p = pos(s); return p[0] > 24 && p[0] < W - 24 && Math.abs(p[0] - W / 2) < 280 && p[1] > T[3] + 16 && p[1] < HZ - H * .06 }); cur = { ...(c[Math.random() * c.length | 0] || BR[0]), c: COL[idea.genre] || COL.other } }
  flash(cur, 62); try { IB.tone('sine', 1320, 1760, .5, .03) } catch (e) { } await wait(620); lamp(1.3, 1700);
  await Promise.race([fly({ ...cur, len: 34, q: 2, n: 4, t: PI / 2, k: .6 }, pos(cur), mouth(), still ? .01 : 1, 0), wait(2500)]); tr = []; lamp(1.6, 900); await wait(90);
};
/* 入れる：箱の光が空へのぼって、新しい星になる */
B.born = async (idea, wait) => {
  if (!S.length) return; held.add(idea.id); lamp(1.7, 1400); const p = place(idea.id), s = star(idea, p); await Promise.race([fly({ ...s, len: 30, q: 1.9 }, mouth(), p, still ? .01 : 1.25, 1), wait(3000)]); tr = [];
  held.delete(idea.id); mine = [s, ...mine.filter(x => x.id !== s.id)].slice(0, 40); put(); flash(s, 70);
};
/* 紙をとじると、小さくなって星に戻る */
addEventListener('ib-gacha', e => {
  e.preventDefault(); const M = document.createElement('div'), d = e.detail; M.className = 'thpv gcp'; M.setAttribute('role', 'dialog');
  M.innerHTML = `<div class="thpb"><p>${d.rare ? 'めずらしい品' : '当たり'}</p><div class="gci">${d.ic}</div><h3>${d.n}</h3><div class="thpr"><button class="xgo">受け取る</button></div></div>`;
  document.body.appendChild(M); M.onclick = v => { if (v.target === M || v.target.closest('.xgo')) M.remove() };
  M.querySelector('.gci').animate([{ transform: 'scale(.6)', opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 700, easing: 'cubic-bezier(.2,.8,.3,1)' })
});
document.getElementById('rClose').addEventListener('click', e => {
  const a = document.getElementById('sheet'); if (!e.isTrusted || still || !cur || !rd.classList.contains('on')) return;
  const b = a.getBoundingClientRect(), c = a.cloneNode(true), p = pos(cur), s = cur; c.removeAttribute('id'); c.classList.add('sback'); Object.assign(c.style, { left: b.left + 'px', top: b.top + 'px', width: b.width + 'px', height: b.height + 'px' }); X$.append(c);
  c.animate([{ transform: 'none' }, { transform: `translate(${p[0] - b.left - b.width / 2}px,${p[1] - b.top - b.height / 2}px) scale(.01)` }], { duration: 620, easing: 'cubic-bezier(.6,0,.8,.5)', fill: 'both' }).finished.then(() => { c.remove(); flash(s, 50) }).catch(() => c.remove());
}, true);
/* ---- 部屋の出入り：顔を上げて空を見る（保管庫・部室）／灯りが移る（工房・ゲーム広場） ---- */
let seq = 0; const nap = m => new Promise(z => setTimeout(z, m)), veil = document.querySelector('.bxveil');
B.travel = async (to, from, swap) => {
  const n = ++seq, el = i => document.getElementById(i), up = i => UP.includes(i); if (still) { swap(); return }
  X$.classList.add('away');
  if (from) await el(from).animate([{ opacity: 1 }, { opacity: 0 }], { duration: 200, fill: 'forwards' }).finished.catch(() => { });
  if (from && el(from)) el(from).getAnimations().forEach(a => a.cancel());
  if (n !== seq) return;
  if (to && !from) { if (up(to)) await nap(300); else await veil.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 300, fill: 'forwards' }).finished.catch(() => { }) }
  if (n !== seq) { veil.getAnimations().forEach(a => a.cancel()); return }
  swap(); veil.getAnimations().forEach(a => a.cancel());
  if (to) el(to).animate([{ opacity: 0 }, { opacity: 1 }], { duration: up(to) ? 420 : 620, easing: 'ease-out' }); else { if (up(from)) await nap(420); if (n === seq) X$.classList.remove('away') }
};

/* ゲーム広場：会場のドームに映画のように映す。写真は、本当に遊んでいるところ（img/sky/g/。撮り方は CLAUDE.md） */
{ const R = document.getElementById('arcade'), row = document.getElementById('arow'), e = document.createElement('i'); e.className = 'cine'; e.setAttribute('aria-hidden', 'true'); e.innerHTML = '<u></u><b></b>'; R.querySelector('.rbody').append(e);
  const L = [...row.querySelectorAll('.cab2')].map(c => { const n = c.dataset.g, m = document.createElement('img'); m.className = 'film'; m.alt = ''; m.draggable = false; m.decoding = 'async'; c.querySelector('.crt2').prepend(m); c.querySelector('.cabbox').style.setProperty('--gl', `url(${new URL(`img/sky/g/${n}_g.webp`, location.href)})`); return { c, m, n, set: '' } });
  /* 光の通り道：客席のまん中の映写機から、絵の下の角まで */
  const fit = () => { const q = row.querySelector('.cab2.focus .crt2') || L[0].m.parentNode, a = e.getBoundingClientRect(), b = q.getBoundingClientRect(); if (!b.width || !a.width) return; e.parentNode.style.setProperty('--pb', b.bottom - a.top + 'px'); { const t = q.parentNode.querySelector('.marq2').getBoundingClientRect(); e.parentNode.style.setProperty('--pt', t.top + t.height / 2 - a.top + 'px') } e.parentNode.style.setProperty('--pw', b.width + 'px'); const u = e.firstChild.getBoundingClientRect(); e.parentNode.style.setProperty('--ba', Math.atan2(b.width * .485, Math.max(20, u.bottom - b.bottom)) * 180 / Math.PI + 'deg') };
  /* 映っている1本だけ動かす。となり・ゲーム中・部屋の外では止める */
  /* 季節の飾りなどで映像の大きさが変わったら、矢印と光を合わせ直す */
  if (window.ResizeObserver) { const o = new ResizeObserver(() => fit()); for (const l of L) o.observe(l.m.parentNode) }
  const roll = () => { const on = R.classList.contains('on'), gv = document.getElementById('gview'), play = on && !still && !(gv && gv.classList.contains('on')) && !document.hidden; for (const o of L) { const f = o.c.classList.contains('focus'), w = !on && !o.set ? '' : play && f ? `img/sky/g/${o.n}.webp` : `img/sky/g/${o.n}0.webp`; if (w !== o.set) { o.set = w; if (w) o.m.src = w } } fit() };
  new MutationObserver(roll).observe(R, { attributes: true, attributeFilter: ['class'], subtree: true }); addEventListener('resize', () => setTimeout(fit, 60)); document.addEventListener('visibilitychange', roll);
  new MutationObserver(v => { for (const x of v) for (const n of x.addedNodes) if (n.id === 'gview') new MutationObserver(roll).observe(n, { attributes: true, attributeFilter: ['class'] }) }).observe(document.body, { childList: true }) }

/* 工房・部品屋：会場のまん中の丸い台に、機械や店の人が立つ。絵の台を、物の足もとに合わせる */
const STAND = [['lab', '#mach,.capwrap']];
const stand = (R, sel) => {
  const o = [...R.querySelectorAll(sel)].find(e => e.offsetParent && e.getBoundingClientRect().width); let e = R.querySelector('.sstage'); if (!o) { if (e) e.hidden = true; return }
  if (!e) { e = document.createElement('i'); e.className = 'sstage'; e.setAttribute('aria-hidden', 'true'); (R.querySelector('.inbox') || R).prepend(e) }
  const b = o.getBoundingClientRect(), a = R.getBoundingClientRect();
  const w = Math.max(b.width * 3.7, 900), k = b.left + b.width / 2 - a.left; e.hidden = false; e.style.cssText = `width:${w}px;height:${w * .4429}px;left:${k - w / 2}px;top:${b.bottom - a.top - w * .4429 * (R.id === 'lab' && o.id === 'mach' ? .725 : .685)}px`;
};
const stands = () => { for (const [i, q] of STAND) { const R = document.getElementById(i); if (R.classList.contains('on') && R.querySelector('.inbox')) stand(R, q) } const s = document.querySelector('.shop2'); if (s && s.querySelector('.shmc')) stand(s, '.shmc') };
for (const [i] of STAND) { const R = document.getElementById(i); R.querySelector('.rbody').addEventListener('scroll', stands, { passive: true, capture: true }); new MutationObserver(() => { stands(); setTimeout(stands, 260) }).observe(R, { attributes: true, attributeFilter: ['class', 'hidden'], subtree: true }) }
new MutationObserver(() => { if (document.querySelector('.shop2')) requestAnimationFrame(stands) }).observe(document.body, { childList: true }); addEventListener('resize', () => setTimeout(stands, 60));

/* ホームの下：ふだんは「入れる」「引く」と「ほかの部屋へ」だけ。押すと、同じ場所が4つの部屋に入れかわる */
{ const b = document.createElement('button'), set = v => { X$.classList.toggle('rooms', v); b.textContent = v ? 'もどる' : 'ほかの部屋へ'; b.setAttribute('aria-expanded', String(v)) }; b.className = 'brm'; $('.bmenu').after(b); set(false);
  b.onclick = e => { e.stopPropagation(); window.IB && IB.click && IB.click(); set(!X$.classList.contains('rooms')) };
  X$.addEventListener('click', e => { if (e.target !== b) setTimeout(() => set(false), e.target.closest('.bmenu') ? 700 : 0) }); addEventListener('keydown', e => { if (e.key === 'Escape') set(false) }) }

/* 部室：みんなで見上げる客席 */
{ const e = document.createElement('i'); e.className = 'sseats'; e.setAttribute('aria-hidden', 'true'); document.querySelector('#club .cbar2').before(e) }
B.push = () => { };
B.burst = () => { };

const name = () => { const n = title.textContent; if (n !== name.v) { name.v = n; size() } }; new MutationObserver(name).observe(title, { childList: true, characterData: true, subtree: true });
let z; addEventListener('resize', () => { clearTimeout(z); z = setTimeout(() => { if (pad.classList.contains('on')) return; size(); crowd() }, 120) });
document.addEventListener('focusout', () => setTimeout(() => { if (!pad.classList.contains('on') && H !== X$.clientHeight) { size(); crowd() } }, 400));
['ib-store', 'ib-ready', 'ib-pv'].forEach(k => addEventListener(k, crowd)); addEventListener('hashchange', () => setTimeout(crowd, 900)); setInterval(crowd, 15000);
size(); cam(); document.fonts && document.fonts.ready.then(size);
img = new Image; img.src = 'img/sky/mw.jpg';
Promise.all([fetch('img/sky/stars.json').then(q => q.json()), img.decode()]).then(([d]) => { S = d.map(a => mk(...a)); BR = S.slice(0, 900); start(); crowd(); raf = requestAnimationFrame(draw) }).catch(e => console.warn('[IDEA BOX] sky', e));
B.sky = { get n() { return mine.length }, get q() { return D }, get gl() { return !!G }, get view() { return view } };
})();
