"""本物の「アイデアBOX」の写真から、段ボール工作の素材を作る → img/craft/*.webp
   使う写真は tools/craft_src/（card*.png＝字のない段ボールの面、slot.png＝破れた投函口、tape.png＝ガムテープ）。
   python3 tools/craft.py"""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC = R + '/tools/craft_src/'; OUT = R + '/img/craft/'
rng = np.random.default_rng(7)
arr = lambda i: np.asarray(i.convert('RGB')).astype(np.float32)
blur = lambda a, r: np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)
def blur1(m, r): return blur(m * 255, r) / 255
def save(n, rgb, a=None, q=86):
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    if a is not None: im.putalpha(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)))
    im.save(OUT + n + '.webp', quality=q, method=6); print(n, im.size, os.path.getsize(OUT + n + '.webp') // 1024, 'KB')

# ---- 段ボールの面：写真のざらつきだけを取り出し、つなぎ目なしで敷きつめる ----
def grain(N=1024, P=120):
    src = []
    for k in range(3):
        i = Image.open(SRC + f'card{k}.png'); i = i.resize((int(i.width * .6), int(i.height * .6)), 3); a = arr(i); src.append(a - blur(a, 14))
    acc = np.zeros((N, N, 3), np.float32); w2 = np.zeros((N, N, 1), np.float32); h = np.hanning(P + 2)[1:-1]; w = np.outer(h, h)[..., None].astype(np.float32)
    for y in range(0, N, P // 2 - 9):
        for x in range(0, N, P // 2 - 9):
            s = src[rng.integers(3)]; sy = rng.integers(0, s.shape[0] - P); sx = rng.integers(0, s.shape[1] - P); p = s[sy:sy + P, sx:sx + P]
            if rng.random() < .5: p = p[:, ::-1]
            iy = (np.arange(P) + y) % N; ix = (np.arange(P) + x) % N; acc[np.ix_(iy, ix)] += p * w; w2[np.ix_(iy, ix)] += w * w
    return acc / np.sqrt(w2 + 1e-6)
G = grain(); KRAFT = np.array([201, 176, 143], np.float32)
def card(w, h, amp=.8, base=KRAFT, ox=None):
    ox = rng.integers(1024) if ox is None else ox; iy = (np.arange(h) + ox) % 1024; ix = (np.arange(w) + ox) % 1024
    return base + G[np.ix_(iy, ix)] * amp
def noise(w, h, s): # ゆっくりした むら（-1〜1）
    n = rng.random((max(2, h // s + 2), max(2, w // s + 2))).astype(np.float32); return np.asarray(Image.fromarray(n).resize((w, h), 3)) * 2 - 1
def shape(w, h, pts, ss=3):
    m = Image.new('L', (w * ss, h * ss), 0); ImageDraw.Draw(m).polygon([(x * ss, y * ss) for x, y in pts], fill=255); return np.asarray(m.resize((w, h), 1)).astype(np.float32) / 255
def cut(x0, y0, x1, y1, j=1.6, step=26): # はさみで切った、少しだけよれた四角
    P = [];
    def side(a, b):
        n = max(2, int(np.hypot(b[0] - a[0], b[1] - a[1]) / step))
        for t in np.linspace(0, 1, n, endpoint=False): P.append((a[0] + (b[0] - a[0]) * t + rng.normal(0, j * .5), a[1] + (b[1] - a[1]) * t + rng.normal(0, j * .5)))
    c = [(x0 + rng.uniform(-j, j) * 1.6, y0 + rng.uniform(-j, j) * 1.6), (x1 + rng.uniform(-j, j) * 1.6, y0 + rng.uniform(-j, j) * 1.6), (x1 + rng.uniform(-j, j) * 1.6, y1 + rng.uniform(-j, j) * 1.6), (x0 + rng.uniform(-j, j) * 1.6, y1 + rng.uniform(-j, j) * 1.6)]
    for i in range(4): side(c[i], c[(i + 1) % 4])
    return P
def shift(m, dx, dy): # ずらす（はみ出した所は空）
    o = np.zeros_like(m); H, W = m.shape; o[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = m[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]; return o
def over(rgb, a, crgb, ca): # 上に重ねる
    o = ca + a * (1 - ca); c = (crgb * ca[..., None] + rgb * (a * (1 - ca))[..., None]) / np.maximum(o, 1e-4)[..., None]; return c, o

def plate(m, face, thick=7, sh=(.34, 7, 5)): # 厚みのある1枚：影 → 切り口（波の段）→ 表
    H, W = m.shape; rgb = np.zeros((H, W, 3), np.float32); s = np.clip(blur1(shift(m, 0, thick + sh[2]), sh[1]), 0, 1) * sh[0]; rgb[:] = (52, 34, 16); a = s
    side = m.copy()
    for k in range(1, thick + 1): side = np.maximum(side, shift(m, 0, k))
    x = np.arange(W); wave = .5 + .5 * np.sin(x / 9.5 * 2 * np.pi / 1.0 * .75); ec = np.array([150, 120, 84], np.float32) * (.62 + .5 * wave)[None, :, None] * np.ones((H, 1, 1), np.float32)
    rgb, a = over(rgb, a, ec, side)
    hi = np.clip(m - shift(m, 0, 2), 0, 1)[..., None]; lo = np.clip(m - shift(m, 0, -2), 0, 1)[..., None]
    return over(rgb, a, face + hi * 34 - lo * 22, m)
def paperface(w, h, col=(253, 251, 245)): n = noise(w, h, 70) * 3.5 + noise(w, h, 24) * 1.2; return np.array(col, np.float32) + n[..., None]
def tapeimg(w, h): # 本物のガムテープ。はしはギザギザ
    t = Image.open(SRC + 'tape.png'); s = h / t.height; t = arr(t.resize((max(w, int(t.width * s)), h), 3))[:, :w]; z = []
    for y in range(0, h + 1, 6): z.append((3 + (5 if (y // 6) % 2 else 0), y))
    z += [(w - 3 - (5 if (y // 6) % 2 else 0), y) for y in range(h, -1, -6)]
    return t * 1.06 + 6, shape(w, h, z) * .95

# ---- 箱の中（天井・奥の壁・横の壁・床）。真ん中は縦にのびるので、上と下だけ形がある ----
def room(n, W, H, k, slotw, x0): # k＝1cssピクセルが何ドットか
    top, bot = int(104 * k), H - int(110 * k); X0 = int(x0 * k); Y, X = np.mgrid[0:H, 0:W].astype(np.float32); cx = W / 2
    tl = np.clip(Y / top, 0, 1); bl = np.clip((H - Y) / (H - bot), 0, 1); edge = X0 * np.minimum(tl, bl); left, right = X < edge, X > W - edge
    L = np.full((H, W), 1.0, np.float32); tex = card(W, H, .85)
    ce, fl = (Y < top) & ~left & ~right, (Y > bot) & ~left & ~right; back = ~(left | right | ce | fl)
    # 天井と床は奥へ行くほど細かく
    for m, d in ((ce, 1 - tl), (fl, 1 - bl)):
        u = ((X - cx) * (1 - .12 * (1 - d)) * 1.0).astype(int) % 1024; v = (d * 260 / (1 + .8 * (1 - d))).astype(int) % 1024; t2 = KRAFT + G[v, u] * .85; tex[m] = t2[m]
    L[ce] = (.60 + .14 * tl)[ce]; L[fl] = (.98 - .10 * (1 - bl))[fl]; L[left] = .78; L[right] = .74
    dx = np.minimum(X - X0, W - X0 - X); dt, db = Y - top, bot - Y; ao = 1 - .20 * np.exp(-np.clip(dx, 0, None) / (20 * k)) - .24 * np.exp(-np.clip(dt, 0, None) / (24 * k)) - .16 * np.exp(-np.clip(db, 0, None) / (18 * k)); L = np.where(back, .97 * ao, L)
    L = np.where(fl, L * (1 - .22 * np.exp(-np.clip(Y - bot, 0, None) / (12 * k))), L)
    # 投函口からの光（はしはぼける）
    t = np.clip((Y - 90 * k) / (H - 90 * k), 0, 1); half = slotw * k * .5 + t * min(W * .36, 330 * k); soft = (8 + 60 * t) * k; beam = 1 / (1 + np.exp((np.abs(X - cx) - half) / (soft * .42))); beam *= np.where(Y > 88 * k, 1, 0) * (1 - .45 * t)
    L += np.where(back | fl, beam * .22, 0); L += noise(W, H, int(160 * k)) * .018
    rgb = tex * L[..., None]; rgb += (beam * np.where(back | fl, 1, 0))[..., None] * np.array([8, 5, -2], np.float32)
    # 折り目：暗い筋と、すぐ横の明るい筋
    def crease(d, s=.30): return 1 - s * np.exp(-(d / (1.1 * k)) ** 2) + .10 * np.exp(-((d - 2.4 * k) / (1.2 * k)) ** 2)
    ins = (X >= X0) & (X <= W - X0); f = np.ones((H, W), np.float32)
    f = np.where(ins, f * crease(Y - top) * crease(bot - Y), f); f = np.where((Y > top) & (Y < bot), f * crease(X - X0) * crease(W - X0 - X), f)
    f = np.where((Y <= top) | (Y >= bot), f * crease(X - edge, .22) * crease(W - edge - X, .22), f); rgb *= f[..., None]
    # 本物の破れた投函口。黒い所を外の光にする
    s = Image.open(SRC + 'slot.png').convert('RGB'); sw, sh = int(slotw * k * 1.16), int(46 * k); q = arr(s.transpose(Image.FLIP_TOP_BOTTOM).resize((sw, sh), 1)); lum = q.mean(2); hole = blur1((lum < 40).astype(np.float32), .8 * k * .5)
    x, y = int(cx - sw / 2), int(54 * k); e = np.minimum.outer(np.minimum(np.arange(sh), np.arange(sh)[::-1]) / (5 * k), np.ones(sw)); e = np.clip(np.minimum(e, np.minimum(np.arange(sw), np.arange(sw)[::-1])[None] / (9 * k)), 0, 1)[..., None]
    reg = rgb[y:y + sh, x:x + sw]; near = blur1((lum < 40).astype(np.float32), 5 * k)[..., None]; rim = q * (.70 + .55 * near) + near * np.array([30, 20, 4]); reg[:] = reg * (1 - e) + rim * e
    H1 = hole[..., None] * e; reg[:] = reg * (1 - H1) + np.array([255, 250, 234], np.float32) * H1
    g = np.zeros((H, W), np.float32); g[y:y + sh, x:x + sw] = hole; glow = blur1(g, 9 * k) * .55 + blur1(g, 26 * k) * .7; rgb += glow[..., None] * np.array([86, 76, 54], np.float32)
    save(n, rgb, q=80)
if __name__ == '__main__':
    room('room_v', 900, 1500, 900 / 390, 132, 13); room('room_h', 1600, 900, 1600 / 1280, 210, 38)
    save('kraft', card(1024, 1024, .8, KRAFT * .98)[:512, :512], q=78)
    # ---- ボタン：切った段ボール／えらんでいる所は白い紙 ----
    for n, w, h in (('btn_s', 220, 116), ('btn_l', 420, 116)):
        for v in 'ab':
            m = shape(w, h, cut(9, 7, w - 9, h - 21)); save(n + v, *plate(m, card(w, h, .75, KRAFT * 1.07 + 4), 6, (.30, 6, 4)))
        m = shape(w, h, cut(8, 6, w - 8, h - 20, 1.0, 60)); f = paperface(w, h); f -= (np.linspace(0, 1, h) ** 6 * 16)[:, None, None]; save(n.replace('btn', 'pap'), *plate(m, f, 1, (.42, 6, 7)))
    # 前・次：まるく切った段ボール
    N = 150; th = np.linspace(0, 2 * np.pi, 46, endpoint=False); r = 60 + rng.normal(0, .9, 46); m = shape(N, N, [(N / 2 + a * np.cos(t), 68 + a * np.sin(t)) for a, t in zip(r, th)]); save('disc', *plate(m, card(N, N, .75, KRAFT * 1.07 + 4), 6, (.34, 6, 4)))
    # ガムテープ（紙を留める）
    t, a = tapeimg(230, 76); H = np.zeros((100, 250, 3), np.float32); A = np.zeros((100, 250), np.float32); H[8:84, 10:240] = t; A[8:84, 10:240] = a; s = blur1(shift(A, 0, 4), 4) * .28; rgb = np.zeros_like(H); rgb[:] = (52, 34, 16); save('tape', *over(rgb, s, H, A))
    # ---- 紙を入れておく箱（元の絵と同じ位置・大きさ） ----
    W, Hh = 1430, 770; Y, X = np.mgrid[0:Hh, 0:W].astype(np.float32)
    inn = shape(W, Hh, [(100, 22), (1330, 22), (1408, 276), (1408, 742), (22, 742), (22, 276)]); f = card(W, Hh, 1.0) * (.50 + .22 * np.clip(1 - Y / 300, 0, 1))[..., None]
    rim = shape(W, Hh, [(96, 16), (1334, 16), (1334, 34), (96, 34)]); f = f * (1 - rim[..., None]) + card(W, Hh, 1.0, KRAFT * 1.06) * rim[..., None]; save('crate_back', f, inn, q=80)
    P = cut(18, 276, 1412, 742, 2.4, 60); hole = [(498, 262), (506, 300), (530, 334), (566, 352), (866, 354), (902, 334), (926, 300), (934, 262)]
    m = shape(W, Hh, P) * (1 - shape(W, Hh, [(x + rng.normal(0, 1.5), y + rng.normal(0, 1.5)) for x, y in hole])); f = card(W, Hh, 1.05, KRAFT * 1.03) * (1.03 - .12 * np.clip((Y - 276) / 466, 0, 1) ** 1.5 + noise(W, Hh, 260) * .02)[..., None]
    x = np.arange(W); lip = np.clip(m - shift(m, 0, 13), 0, 1)[..., None]; wave = (.60 + .5 * (.5 + .5 * np.sin(x / 17 * 2 * np.pi)))[None, :, None]; f = f * (1 - lip) + np.array([172, 142, 104], np.float32) * wave * lip; f *= (1 - .18 * np.exp(-(((Y - 294) / 7) ** 2)) * m)[..., None]
    t, ta = tapeimg(330, 110); 
    for x0, y0 in ((0, 560), (W - 330, 520)): # 角のガムテープ
        f[y0:y0 + 110, x0:x0 + 330] = f[y0:y0 + 110, x0:x0 + 330] * (1 - ta[..., None]) + t * ta[..., None]
    m = np.minimum(m, 1); lab = shape(W, Hh, cut(540, 452, 890, 610, 2, 90)); ls = blur1(shift(lab, 0, 8), 8) * .35; f *= (1 - ls)[..., None]; f = f * (1 - lab[..., None]) + paperface(W, Hh) * lab[..., None]; save('crate_front', f, m, q=82)
    # ---- 積もる紙（ジャンルの色×2枚。ペンの走り書き・そり・影つき） ----
    COL = dict(news=(238, 234, 224), trend=(250, 214, 222), trouble=(251, 226, 143), ideal=(254, 252, 246), other=(231, 212, 176))
    for g, c in COL.items():
        for v in range(2):
            w, h = 176, 132; pw, ph = 140 - v * 14, 96 + v * 4; x0, y0 = (w - pw) / 2, 12; b = 5 + v * 3
            pts = [(x0 + pw * t, y0 + b * np.sin(np.pi * t)) for t in np.linspace(0, 1, 16)] + [(x0 + pw * t, y0 + ph + b * np.sin(np.pi * t)) for t in np.linspace(1, 0, 16)]; m = shape(w, h, pts)
            X, Y = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)); f = paperface(w, h, c) * (1.0 - .10 * np.abs(X - (.35 + .3 * v)) - .05 * Y)[..., None]
            im = Image.new('L', (w * 3, h * 3), 0); d = ImageDraw.Draw(im)
            for r in range(3 + v):
                yy = y0 + 24 + r * 18; e = pw * (.78 if r < 2 + v else .42); q = [(x0 + 14 + s, yy + b * np.sin(np.pi * (14 + s) / pw) + rng.normal(0, 2.6)) for s in np.arange(0, e, 5.5) if rng.random() > .16]; d.line([(a * 3, z * 3) for a, z in q], fill=170, width=5, joint='curve')
            ink = np.asarray(im.resize((w, h), 1)).astype(np.float32) / 255; f = f * (1 - ink[..., None]) + np.array([52, 48, 46], np.float32) * ink[..., None]; save(f'p_{g}{v}', *plate(m, f, 1, (.45, 5, 5)))
    # ---- AI部員：印刷して切り抜いた紙の人形（白いふち・影） ----
    for g in ('gear', 'memo', 'radio'):
        i = Image.open(f'{R}/img/char_{g}.webp').convert('RGBA'); i = i.crop(i.getbbox()); i = i.resize((int(i.width * 200 / i.height), 200), 0); W, H = i.width + 44, 252; c = Image.new('RGBA', (W, H)); c.paste(i, (22, 18)); a = np.asarray(c).astype(np.float32); al = a[..., 3] / 255
        m = np.asarray(Image.fromarray((np.clip(blur1((blur1(al, 5) > .06).astype(np.float32), 3.2) * 6 - 2.5, 0, 1) * 255).astype(np.uint8))).astype(np.float32) / 255; f = paperface(W, H); f = f * (1 - al[..., None]) + a[..., :3] * .97 * al[..., None]; save('ai_' + g, *plate(m, f, 2, (.42, 5, 5)))
