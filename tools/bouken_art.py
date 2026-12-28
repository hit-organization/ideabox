#!/usr/bin/env python3
"""アイデア大冒険（試作）の絵。全部ドットで描く（1ドット＝1px で保存し、ゲームの中で拡大）。
  python3 tools/bouken_art.py   # games/bouken/img/*.webp と atlas.json
部員の走る・跳ぶコマは、元のドット絵（img/char_*.webp）から aibu_tug.py の部品で組み立てる。
場面の絵は「明るい所で見た色」で描く。夜の暗さと明かりはゲーム側で掛ける。
"""
import json, random, sys, pathlib
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import aibu_tug as A
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'games/bouken/img'; OUT.mkdir(parents=True, exist_ok=True)
OL = (26, 18, 16, 255)
def new(w, h): im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def save(im, n): im.save(OUT / f'{n}.webp', lossless=True)
def h(c, a=255): c = c.lstrip('#'); return tuple(int(c[i:i+2], 16) for i in (0, 2, 4)) + (a,)
def mix(a, b, t): return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))
BAY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
def grad(w, H, stops):
    """縦のぼかし。色の段は市松のあみ（ディザ）でつなぐ"""
    cols = [h(c) for _, c in stops]; ps = [p for p, _ in stops]; im = Image.new('RGBA', (w, H)); px = im.load()
    for y in range(H):
        t = y / (H - 1); k = max(i for i in range(len(ps)) if ps[i] <= t); k = min(k, len(ps) - 2)
        u = (t - ps[k]) / (ps[k + 1] - ps[k]); n = 5; v = u * n
        for x in range(w):
            q = min(n, int(v) + (1 if v - int(v) > BAY[y % 4, x % 4] else 0)); px[x, y] = mix(cols[k], cols[k + 1], q / n)
    return im

# ---------- 部員 ----------
CW, CH = 40, 38; FL = CH - 2
def cell(name, lean=0, by=0, feet=((0, 0), (0, 0)), arms=((0, 1), (0, 1)), lift=0, sq=0, blink=False):
    body, arm, limb = PARTS[name]; c = A.CHAR[name]; f = np.zeros((CH, CW, 4), np.uint8); OX = 4
    hy = c['leg'] + (FL - (c['leg'] + c['L'] - 1)); oy = hy - c['leg'] + by - lift
    b = body.copy()
    if blink:
        y0, y1 = c['face']
        for y in range(y0, y1):
            for x in range(32):
                p = b[y, x]
                if p[3] and min(p[:3]) > 205: b[y, x] = b[y1 + 2, 15]
    def limbs(i):
        L = np.zeros_like(f); fx = OX + c['feet'][i] + 2; dx, up = feet[i]
        A.leg(L, fx, c['leg'] + oy - 1, fx + dx, limb, 1, FL - lift - up); A.over(f, A.outline(L))
    def hand(i):
        L = np.zeros_like(f); cols = np.where(b[c['arm'][1]:c['arm'][3], :, 3].any(0))[0]
        x0 = OX + (cols.max() - 1 if i else cols.min() - 2); y0 = c['arm'][1] + oy; dx, dy = arms[i]
        for k in range(6):
            t = k / 5; X = round(x0 + dx * t); Y = round(y0 + (k if dy >= 0 else -k * .8) * (1 - abs(dx) / 14))
            for j in range(3): L[Y, X + j] = limb[0] if j == 0 else limb[1] if j == 1 else limb[2]
        A.over(f, A.outline(L))
    limbs(0); hand(0)
    big = np.zeros_like(f); A.over(big, A.shear(b, lean, c['leg'], c['face']), OX, oy); A.over(f, A.outline(big))
    limbs(1); hand(1)
    return f
PARTS = {}
def chars():
    F = {'idle': [dict(), dict(by=1)], 'blink': [dict(blink=True)],
         'run': [dict(lean=.10, feet=((-6, 3), (5, 0)), arms=((4, 1), (-4, 1))), dict(lean=.12, by=1, feet=((-1, 3), (1, 0)), arms=((1, 1), (-1, 1))),
                 dict(lean=.10, by=-1, feet=((5, 2), (-5, 0)), arms=((-3, 1), (4, 1))), dict(lean=.10, feet=((7, 0), (-7, 3)), arms=((-4, 1), (5, 1))),
                 dict(lean=.12, by=1, feet=((2, 0), (-3, 3)), arms=((-1, 1), (1, 1))), dict(lean=.10, by=-1, feet=((-5, 0), (4, 2)), arms=((3, 1), (-3, 1)))],
         'up': [dict(lean=.06, feet=((-3, 1), (2, 4)), arms=((-3, -1), (4, -1)), lift=2)], 'down': [dict(lean=-.04, feet=((-4, 3), (4, 2)), arms=((-6, -1), (6, -1)), lift=2)],
         'land': [dict(by=2, feet=((-2, 0), (2, 0)), arms=((-4, 1), (4, 1)))]}
    m = {}
    for n in ('gear', 'memo', 'radio'):
        PARTS[n] = A.parts(n); cells = []
        for k, v in F.items(): m[k] = [len(cells), len(v)]; cells += [cell(n, **p) for p in v]
        save(Image.fromarray(np.concatenate(cells, 1)), 'c_' + n)
    return dict(w=CW, h=CH, f=m)

# ---------- 遠くの町（昼・夜の2枚。横につながる） ----------
def city(seed, W, H, night, base, near):
    R = random.Random(seed); im, d = new(W, H); x = -4
    while x < W:
        w = R.choice([22, 28, 34, 40, 48] if near else [14, 18, 24, 30, 36]); hh = R.randint(int(H * .35), int(H * .93)); y = H - hh; w = min(w, W - x - 0)
        if w < 10: break
        t = R.random(); body = mix(h(base[0]), h(base[1]), t); side = mix(body, (0, 0, 0, 255), .22 if near else .12); hi = mix(body, (255, 255, 255, 255), .10)
        sw = max(3, w // 5); d.rectangle((x, y, x + w - 1, H), fill=body); d.rectangle((x + w - sw, y, x + w - 1, H), fill=side); d.line((x, y, x + w - 1, y), fill=hi); d.line((x, y + 1, x, H), fill=hi)
        k = R.randint(0, 4)                                            # 屋上のもの
        if k == 0: d.rectangle((x + 5, y - 7, x + 12, y - 3), fill=side); d.line((x + 5, y - 7, x + 12, y - 7), fill=hi); d.line((x + 6, y - 2, x + 6, y), fill=side); d.line((x + 11, y - 2, x + 11, y), fill=side)
        elif k == 1: d.line((x + w // 2, y - 14, x + w // 2, y), fill=side); d.line((x + w // 2 - 2, y - 10, x + w // 2 + 2, y - 10), fill=side); night and d.point((x + w // 2, y - 14), fill=h('ff6a5a'))
        elif k == 2: d.rectangle((x + 3, y - 4, x + w // 2, y), fill=body); d.line((x + 3, y - 4, x + w // 2, y - 4), fill=hi)
        sx, sy = (6, 9) if near else (4, 6); ww, wh = (3, 4) if near else (2, 2); rate = R.choice([.1, .2, .34])
        for wy in range(y + 5, H - 4, sy):
            for wx in range(x + 3, x + w - sw - ww, sx):
                on = R.random() < rate; lc = h(R.choice(['ffd98a', 'ffe9b8', 'f7b765', 'cfe6ff'])); on = on and night; c = lc if on else (mix(body, (8, 10, 24, 255), .45) if night else mix(body, h('5f86a6'), .5))
                d.rectangle((wx, wy, wx + ww - 1, wy + wh - 1), fill=c)
                if near and on: d.line((wx, wy + wh - 1, wx + ww - 1, wy + wh - 1), fill=mix(c, (120, 70, 30, 255), .4)); 
            if near and wy % 2 == 0: d.line((x + 1, wy + wh + 1, x + w - sw - 1, wy + wh + 1), fill=mix(body, side, .6))
        x += w + (R.choice([0, 0, 3, 7]) if near else 0)
    return im
def back():
    save(grad(8, 320, [(0, '#070b1f'), (.35, '#101a3f'), (.62, '#263063'), (.82, '#4d4577'), (1, '#8a6480')]), 'sky_n')
    save(grad(8, 320, [(0, '#5f8fc4'), (.35, '#93b7d6'), (.62, '#e2cdbd'), (.82, '#f7c08e'), (1, '#ffdda0')]), 'sky_d')
    W = 512
    save(city(11, W, 120, True, ('#1d2752', '#2a3262'), False), 'far_n'); save(city(11, W, 120, False, ('#9fb0c8', '#b9bccb'), False), 'far_d')
    save(city(5, W, 104, True, ('#141a3a', '#222650'), True), 'mid_n'); save(city(5, W, 104, False, ('#8f8f9d', '#b09c93'), True), 'mid_d')
    # 電柱と電線（奥）
    im, d = new(256, 170); c = h('5b5a66'); s = h('45434f')
    d.rectangle((60, 14, 63, 169), fill=c); d.line((63, 14, 63, 169), fill=s)
    for y in (22, 32): d.rectangle((48, y, 75, y + 1), fill=s); [d.rectangle((x, y - 3, x + 1, y - 1), fill=h('b9b5a8')) for x in (49, 56, 67, 74)]
    d.rectangle((65, 40, 72, 54), fill=c); d.line((65, 40, 72, 40), fill=h('8a8894')); d.line((72, 41, 72, 54), fill=s)
    for (ax, ay, sag) in ((49, 18, 16), (75, 18, 13), (62, 48, 11)):
        for x in range(256): t = ((x - ax) % 256) / 255; d.point((x, int(ay + sag * 4 * t * (1 - t))), fill=s)
    save(im, 'wire')

# ---------- 手前のもの ----------
def ground():
    R = random.Random(3); W = 96; im, d = new(W, 90)
    top, joint, hi = h('b9ab98'), h('8d8072'), h('d8cbb5')
    d.rectangle((0, 0, W, 13), fill=top); d.line((0, 0, W, 0), fill=hi)
    for r, (y0, y1) in enumerate(((1, 3), (4, 7), (8, 13))):
        d.line((0, y1, W, y1), fill=joint); step = (12, 16, 24)[r]
        for x in range((r % 2) * step // 2, W, step):
            d.line((x, y0, x, y1), fill=joint)
            if R.random() < .4: d.rectangle((x + 1, y0, min(W, x + step - 1), y1 - 1), fill=mix(top, R.choice([hi, joint]), .3))
    d.rectangle((0, 14, W, 20), fill=h('cfc6b6')); d.line((0, 14, W, 14), fill=h('ece3d2')); d.line((0, 20, W, 20), fill=h('7d7468'))   # 縁石
    [d.line((x, 15, x, 20), fill=h('8f8678')) for x in range(0, W, 32)]
    d.rectangle((0, 21, W, 90), fill=h('57565f'))
    for _ in range(420): d.point((R.randrange(W), R.randrange(22, 90)), fill=h(R.choice(['4a4952', '656470', '5e5d67'])))
    d.rectangle((0, 46, 95, 49), fill=h('e4dccb')); d.rectangle((56, 46, 95, 49), fill=h('57565f')); d.line((0, 49, 55, 49), fill=h('b5ad9e'))
    save(im, 'ground')
    # 水路の岸（右はし・左はしは反転）
    im, d = new(10, 90); d.rectangle((0, 0, 9, 90), fill=h('9a917f')); d.rectangle((0, 0, 9, 3), fill=h('d8cbb5')); d.line((9, 4, 9, 90), fill=h('5f584d')); d.line((0, 4, 9, 4), fill=h('6d6558'))
    for y in range(12, 90, 9): d.line((0, y, 9, y), fill=h('7d7566')); d.line((4 if y % 2 else 7, y - 8, 4 if y % 2 else 7, y), fill=h('7d7566'))
    save(im, 'bank')
    # 向こう岸（道とガードレール）
    im, d = new(64, 34); d.rectangle((0, 12, 63, 17), fill=h('6a6872')); d.line((0, 12, 63, 12), fill=h('86848e')); d.rectangle((0, 18, 63, 33), fill=h('8b8272')); d.line((0, 18, 63, 18), fill=h('b3a994'))
    [d.line((0, y, 63, y), fill=h('706858')) for y in (23, 29)]; [d.line((x, 19 + (x // 16 % 2) * 5, x, 23 + (x // 16 % 2) * 5), fill=h('706858')) for x in range(0, 64, 16)]
    save(im, 'far_bank')
    im, d = new(32, 14); d.rectangle((0, 2, 31, 7), fill=h('e9e6de')); d.line((0, 2, 31, 2), fill=h('ffffff')); d.line((0, 5, 31, 5), fill=h('b4b2ae')); d.line((0, 7, 31, 7), fill=h('8b8a88')); d.rectangle((14, 1, 17, 13), fill=h('c3c1bb')); d.line((17, 1, 17, 13), fill=h('85847f'))
    save(im, 'rail')

FONT = {'2': ['111', '001', '111', '100', '111'], '4': ['101', '101', '111', '001', '001']}
def digits(d, x, y, s, col, k=2):
    for ch in s:
        for j, r in enumerate(FONT[ch]):
            for i, b in enumerate(r):
                if b == '1': d.rectangle((x + i * k, y + j * k, x + i * k + k - 1, y + j * k + k - 1), fill=col)
        x += 4 * k
def bulb(d, x, y):
    """看板の印：電球（IDEA BOX の印）"""
    d.ellipse((x, y, x + 9, y + 9), fill=h('ffd76a')); d.rectangle((x + 3, y + 9, x + 6, y + 12), fill=h('6b5a3c')); d.line((x + 3, y + 10, x + 6, y + 10), fill=h('d9c79a')); d.point([(x + 2, y + 3), (x + 3, y + 2)], fill=h('ffffff'))
STORE = (204, 104); DOOR = (88, 40, 30, 64)
def store():
    R = random.Random(8); W, H = STORE; im, d = new(W, H)
    d.rectangle((2, 12, W - 3, H - 1), fill=h('d9d4c8')); d.rectangle((0, 6, W - 1, 30), fill=h('f4efe2'))      # 壁と看板
    d.line((0, 6, W - 1, 6), fill=h('ffffff')); d.rectangle((0, 13, W - 1, 23), fill=h('1f6f78')); d.rectangle((0, 24, W - 1, 26), fill=h('f0a63a')); d.line((0, 13, W - 1, 13), fill=h('2f8f98')); d.line((0, 30, W - 1, 30), fill=h('8d877a')); d.rectangle((0, 31, W - 1, 33), fill=h('6f6a60'))
    d.rectangle((86, 9, 119, 27), fill=h('fffaf0')); d.rectangle((86, 9, 119, 27), outline=h('1f6f78')); bulb(d, 90, 12); digits(d, 103, 13, '24', h('1f6f78'))
    d.rectangle((20, 0, 52, 5), fill=h('a9a498')); d.line((20, 0, 52, 0), fill=h('d0ccc0')); [d.line((x, 2, x, 5), fill=h('77736a')) for x in range(23, 52, 3)]     # 屋上の室外機
    gx0, gx1, gy = 7, W - 8, 38
    d.rectangle((gx0, gy, gx1, H - 6), fill=h('fdf3d4')); d.rectangle((gx0, gy, gx1, gy + 3), fill=h('ffffff'))          # 中
    [d.rectangle((x, gy + 1, x + 13, gy + 2), fill=h('fffbe8')) for x in range(gx0 + 4, gx1 - 12, 20)]
    d.rectangle((gx0, H - 14, gx1, H - 6), fill=h('d9c9a4'))
    GOOD = ['d9534a', 'f0a63a', 'f4d35e', '5aa469', '3f7fb0', '8f6bb0', 'f3efe4', 'c9784a', '7cc0c9', 'e58aa0']
    def shelf(x0, x1, y0, rows, tall):
        d.rectangle((x0, y0, x1, y0 + rows * tall + 1), fill=h('b9ae97'))
        for r in range(rows):
            y = y0 + r * tall; d.rectangle((x0 + 1, y + 1, x1 - 1, y + tall - 2), fill=h('8f836c')); x = x0 + 1
            while x < x1 - 2:
                w = R.choice([2, 3, 3, 4]); c = h(R.choice(GOOD)); n = R.randint(1, 3); hh = R.randint(tall - 5, tall - 3)
                for _ in range(n):
                    if x + w > x1 - 1: break
                    d.rectangle((x, y + tall - 2 - hh, x + w - 1, y + tall - 2), fill=c); d.line((x, y + tall - 2 - hh, x + w - 1, y + tall - 2 - hh), fill=mix(c, (255, 255, 255, 255), .5)); w > 2 and d.line((x + w - 1, y + tall - 1 - hh, x + w - 1, y + tall - 2), fill=mix(c, (0, 0, 0, 255), .25)); x += w
                x += R.choice([0, 0, 1])
            d.line((x0, y + tall - 1, x1, y + tall - 1), fill=h('efe6cf'))
    shelf(12, 40, 50, 4, 10); shelf(46, 80, 54, 4, 9)
    d.rectangle((126, 46, 166, H - 14), fill=h('dfe9ec'))                                                             # 飲み物の冷蔵庫
    for k in range(3):
        x = 128 + k * 13; d.rectangle((x, 48, x + 11, H - 16), fill=h('bfe0e8'))
        for y in range(48, H - 24, 10):
            for i in range(4): c = h(R.choice(GOOD)); d.rectangle((x + 1 + i * 3, y + 2, x + 2 + i * 3, y + 7), fill=c); d.point((x + 1 + i * 3, y + 1), fill=h('ffffff'))
            d.line((x, y + 8, x + 11, y + 8), fill=h('f5fbfc'))
        d.line((x + 11, 48, x + 11, H - 16), fill=h('8fa7ae'))
    d.rectangle((170, 70, 194, H - 10), fill=h('e9dcc0')); d.rectangle((168, 68, 195, 71), fill=h('8a6a48')); d.rectangle((176, 60, 184, 67), fill=h('4c5158')); d.rectangle((177, 61, 183, 65), fill=h('9fd4dc'))     # レジ
    d.rectangle((187, 62, 193, 67), fill=h('c9583f')); d.rectangle((187, 60, 193, 61), fill=h('f0e6cc')); d.rectangle((172, 44, 192, 54), fill=h('5b3f2c')); [d.rectangle((174 + i * 6, 46, 178 + i * 6, 52), fill=h(c)) for i, c in enumerate(('f0c36a', 'e98b4a', 'f3e6c4'))]
    # ガラスの枠と映りこみ
    for x in (gx0, 43, 83, 122, 160, gx1): d.rectangle((x, gy, x + 1, H - 6), fill=h('8f9496')); d.line((x, gy, x, H - 6), fill=h('d5d9da'))
    d.rectangle((gx0, gy - 1, gx1, gy), fill=h('8f9496')); d.rectangle((2, H - 6, W - 3, H - 1), fill=h('77706a')); d.line((2, H - 6, W - 3, H - 6), fill=h('a59d94'))
    ov, o = new(W, H)
    for x in (18, 62, 136, 178): o.line((x, H - 8, x + 22, gy + 3), fill=(255, 255, 255, 46), width=4); o.line((x + 8, H - 8, x + 30, gy + 3), fill=(255, 255, 255, 34), width=1)
    im.alpha_composite(ov)
    x, y, w, hh = DOOR; d = ImageDraw.Draw(im); d.rectangle((x - 2, y - 4, x + w + 1, H - 6), fill=h('8f9496')); d.rectangle((x, y, x + w - 1, H - 6), fill=h('fff6d8')); d.rectangle((x, H - 16, x + w - 1, H - 5), fill=h('d2bf95'))
    d.rectangle((x + 4, y + 14, x + 25, H - 17), fill=h('b9ae97')); [d.rectangle((x + 5 + i * 4, y + 17 + j * 10, x + 7 + i * 4, y + 22 + j * 10), fill=h(R.choice(GOOD))) for i in range(5) for j in range(3)]
    d.rectangle((x + 10, y - 3, x + 19, y - 2), fill=h('3a4348')); d.point((x + 14, y - 3), fill=h('ff6a5a'))
    save(im, 'store')
    im, d = new(15, hh - 5); d.rectangle((0, 0, 14, hh - 6), fill=(214, 236, 240, 96)); d.rectangle((0, 0, 14, hh - 6), outline=h('aeb5b7')); d.line((4, 40, 11, 26), fill=(255, 255, 255, 120)); d.rectangle((0, 24, 14, 26), fill=h('1f6f78', 210)); d.line((0, 27, 14, 27), fill=h('f0a63a', 210)); save(im, 'door')
def props():
    # 街灯
    im, d = new(34, 118); p, s, l = h('6d7378'), h('474c52'), h('a3a9ac')
    d.rectangle((5, 14, 8, 117), fill=p); d.line((8, 14, 8, 117), fill=s); d.line((5, 14, 5, 117), fill=l); d.rectangle((3, 104, 10, 117), fill=p); d.line((10, 104, 10, 117), fill=s); d.line((3, 104, 10, 104), fill=l)
    d.line((6, 14, 12, 7), fill=p, width=3); d.rectangle((11, 5, 24, 7), fill=p); d.line((11, 5, 24, 5), fill=l); d.polygon([(20, 4), (32, 4), (33, 9), (18, 9)], fill=s); d.line((20, 4, 32, 4), fill=l); d.rectangle((19, 10, 32, 11), fill=h('fff3c4')); save(im, 'lamp')
    # つり下がる作業灯（またたく明かり）
    im, d = new(26, 16); d.rectangle((12, 0, 13, 3), fill=s); d.polygon([(8, 3), (17, 3), (25, 11), (0, 11)], fill=h('c98a2e')); d.line((8, 3, 17, 3), fill=h('f3c26a')); d.line((1, 11, 24, 11), fill=h('7a5118')); d.ellipse((8, 10, 17, 15), fill=h('fff3c4')); save(im, 'hang')
    # 自動販売機
    im, d = new(28, 52); d.rectangle((0, 0, 27, 51), fill=h('c8473b')); d.rectangle((24, 0, 27, 51), fill=h('93302a')); d.line((0, 0, 27, 0), fill=h('ec7a68')); d.line((0, 0, 0, 51), fill=h('ec7a68')); d.rectangle((3, 4, 21, 28), fill=h('fffbea'))
    R = random.Random(2)
    for r in range(3):
        for i in range(6): c = h(R.choice(['3f7fb0', '5aa469', 'f0a63a', 'd9534a', '6b4a33', 'f4d35e'])); d.rectangle((4 + i * 3, 5 + r * 8, 5 + i * 3, 10 + r * 8), fill=c); d.point((4 + i * 3, 5 + r * 8), fill=h('ffffff'))
        d.line((3, 11 + r * 8, 21, 11 + r * 8), fill=h('b9c4c6'))
    d.rectangle((4, 39, 20, 46), fill=h('3a2320')); d.line((4, 39, 20, 39), fill=h('6d3a34')); d.rectangle((17, 31, 21, 36), fill=h('e9e2d2')); d.rectangle((18, 32, 20, 32), fill=h('3a2320')); save(im, 'vend')
    # 配送のケース（足場）
    for n, (b, dk, lt) in {'tray_a': ('3f78a8', '2a5480', '7db4d9'), 'tray_b': ('d99a35', 'a56d1d', 'ffd080')}.items():
        im, d = new(38, 12); d.rectangle((0, 1, 37, 10), fill=h(b)); d.rectangle((0, 0, 37, 1), fill=h(lt)); d.line((1, 11, 36, 11), fill=h(dk)); d.line((37, 2, 37, 10), fill=h(dk)); d.line((0, 3, 37, 3), fill=h(dk))
        for x in range(3, 34, 5): d.rectangle((x, 5, x + 2, 8), fill=h(dk)); d.line((x, 9, x + 2, 9), fill=h(lt))
        d.rectangle((15, 4, 22, 6), fill=h('1a1410')); save(im, n)
    # 配送トラック（右向き）
    im, d = new(112, 62); d.rectangle((0, 2, 76, 48), fill=h('f1ece0')); d.rectangle((0, 2, 76, 4), fill=h('ffffff')); d.rectangle((0, 22, 76, 31), fill=h('1f6f78')); d.rectangle((0, 32, 76, 34), fill=h('f0a63a')); d.rectangle((0, 45, 76, 48), fill=h('b7b1a4')); d.line((76, 2, 76, 48), fill=h('a8a294')); bulb(d, 32, 6)
    [d.line((x, 5, x, 44), fill=h('ddd7c8')) for x in (14, 60)]
    d.polygon([(79, 13), (97, 13), (106, 30), (109, 33), (109, 48), (79, 48)], fill=h('1f6f78')); d.line((79, 13, 97, 13), fill=h('57aab2')); d.polygon([(84, 17), (95, 17), (102, 30), (84, 30)], fill=h('a9d3dc')); d.line((88, 29, 94, 18), fill=h('e4f5f8')); d.line((83, 17, 83, 47), fill=h('155158')); d.rectangle((86, 34, 90, 35), fill=h('d5d9da'))
    d.rectangle((104, 35, 109, 40), fill=h('fff6cf')); d.rectangle((0, 38, 2, 43), fill=h('d9534a')); d.rectangle((0, 48, 109, 51), fill=h('3b3a40'))
    save(im, 'truck')
    ws = []
    for k in range(4):
        im, d = new(18, 18); d.ellipse((0, 0, 17, 17), fill=h('24232a')); d.ellipse((1, 1, 16, 16), outline=h('3d3c45')); d.ellipse((5, 5, 12, 12), fill=h('aab0b3')); d.ellipse((7, 7, 10, 10), fill=h('5f6568'))
        a = [(8, 5), (12, 8), (9, 12), (5, 9)][k]; d.rectangle((a[0], a[1], a[0] + 1, a[1] + 1), fill=h('4a4f53')); ws.append(np.asarray(im))
    save(Image.fromarray(np.concatenate(ws, 1)), 'wheel')
    # 自転車どめ・ごみ箱・植えこみ
    im, d = new(44, 24)
    for i, c in enumerate(('3f78a8', 'd99a35', '5a8f5f')): x = i * 15; d.rectangle((x, 2, x + 12, 23), fill=h('d7d3c8')); d.rectangle((x, 2, x + 12, 5), fill=h(c)); d.rectangle((x + 3, 8, x + 9, 11), fill=h('2b2a30')); d.line((x + 12, 6, x + 12, 23), fill=h('9d988b')); d.line((x, 2, x + 12, 2), fill=h('f5f2ea'))
    save(im, 'bins')
    R = random.Random(4); im, d = new(72, 26)
    for i in range(60): x, y, r = R.randint(4, 66), R.randint(5, 14), R.randint(2, 5); c = R.choice(['4f7d4c', '3f6a43', '6b9a58']); d.ellipse((x - r, y - r, x + r, y + r), fill=h(c))
    [d.point((R.randint(3, 67), R.randint(2, 15)), fill=h('8fbf6c')) for _ in range(60)]
    d.rectangle((0, 17, 71, 25), fill=h('b3a791')); d.line((0, 17, 71, 17), fill=h('d8cbb5')); d.line((0, 25, 71, 25), fill=h('7d7468')); [d.line((x, 18, x, 25), fill=h('8f8472')) for x in range(17, 72, 18)]; save(im, 'bush')

if __name__ == '__main__':
    m = chars(); back(); ground(); store(); props()
    m['door'] = DOOR; (OUT / 'atlas.json').write_text(json.dumps(m)); print('ok', sum(f.stat().st_size for f in OUT.iterdir()) // 1024, 'KB')
