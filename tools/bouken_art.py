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

# ---------- 雨の日の校門 ----------
def rain():
    save(grad(8, 320, [(0, '#56657d'), (.4, '#74839a'), (.7, '#93a0b0'), (1, '#b4bcc4')]), 'sky_r')
    # 校舎（3階建て・時計つき）
    R = random.Random(6); W, H = 300, 150; im, d = new(W, H); wall, sh, hi, fr = h('d9cdb6'), h('b3a68e'), h('efe5d0'), h('8f866f')
    d.rectangle((0, 34, W - 1, H - 1), fill=wall); d.rectangle((0, 30, W - 1, 35), fill=h('8d6a55')); d.line((0, 30, W - 1, 30), fill=h('b58c74')); d.line((0, 36, W - 1, 36), fill=sh)
    d.rectangle((122, 6, 177, H - 1), fill=mix(wall, hi, .4)); d.rectangle((174, 6, 177, H - 1), fill=sh); d.rectangle((118, 2, 181, 7), fill=h('8d6a55')); d.line((118, 2, 181, 2), fill=h('b58c74'))
    d.ellipse((139, 12, 160, 33), fill=h('6f5442')); d.ellipse((141, 14, 158, 31), fill=h('fdf6e2')); d.line((149, 22, 149, 16), fill=OL); d.line((149, 22, 154, 24), fill=OL); [d.point(p, fill=fr) for p in ((149, 15), (149, 30), (142, 22), (157, 22))]
    for r in range(3):
        y = 44 + r * 34
        for x in list(range(8, 112, 26)) + list(range(188, 290, 26)):
            lit = R.random() < .45; g = h('ffe2a0') if lit else h('7f98a8'); d.rectangle((x - 1, y - 1, x + 19, y + 19), fill=fr); d.rectangle((x, y, x + 18, y + 18), fill=g)
            if lit: d.rectangle((x, y + 11, x + 18, y + 18), fill=h('f0bf72')); q = x + 3 + R.randint(0, 6); d.rectangle((q, y + 9, q + 5, y + 18), fill=h('a9744a'))
            else: d.line((x + 2, y + 14, x + 12, y + 3), fill=h('b7cbd4')); d.line((x + 6, y + 15, x + 15, y + 5), fill=h('97b0be'))
            d.line((x + 9, y, x + 9, y + 18), fill=fr); d.line((x, y + 6, x + 18, y + 6), fill=fr); d.line((x - 2, y + 20, x + 20, y + 20), fill=hi); d.line((x - 2, y + 21, x + 20, y + 21), fill=sh)
        d.line((0, y + 27, 121, y + 27), fill=sh); d.line((178, y + 27, W, y + 27), fill=sh)
    for r in range(2):
        for x in (130, 154): y = 44 + r * 34; d.rectangle((x - 1, y - 1, x + 15, y + 19), fill=fr); d.rectangle((x, y, x + 14, y + 18), fill=h('ffe2a0') if (x + r) % 3 else h('7f98a8')); d.line((x + 7, y, x + 7, y + 18), fill=fr)
    d.rectangle((130, 112, 169, H - 1), fill=h('5b4a3c')); d.rectangle((133, 115, 166, H - 1), fill=h('ffdf9a')); [d.rectangle((x, 115, x + 1, H - 1), fill=h('5b4a3c')) for x in (143, 149, 155)]; d.rectangle((124, 107, 175, 111), fill=h('8d6a55')); d.line((124, 107, 175, 107), fill=h('b58c74'))
    save(im, 'school')
    # 校門：門柱と鉄のとびら
    im, d = new(26, 100); d.rectangle((2, 8, 23, 99), fill=h('a4644c')); [d.line((2, y, 23, y), fill=h('7d4636')) for y in range(12, 100, 5)]
    for i, y in enumerate(range(8, 100, 5)): [d.line((x, y, x, y + 4), fill=h('7d4636')) for x in range(5 + (i % 2) * 5, 23, 10)]
    for _ in range(26): x, y = R.randint(3, 20), 9 + R.randint(0, 17) * 5; d.line((x, y, x + 2, y), fill=h('c98a6c'))
    d.line((23, 8, 23, 99), fill=h('6b3a2d')); d.rectangle((0, 2, 25, 8), fill=h('d8cbb5')); d.line((0, 2, 25, 2), fill=h('f3ead6')); d.line((0, 8, 25, 8), fill=h('8f8472')); d.rectangle((8, 34, 17, 66), fill=h('f3ead6')); d.rectangle((8, 34, 17, 66), outline=h('6f5442')); [d.rectangle((11, y, 14, y + 5), fill=h('4a3a30')) for y in (38, 47, 56)]
    save(im, 'pillar')
    im, d = new(70, 86); c, l, k = h('4d5b57'), h('84958f'), h('2f3a38')
    [d.rectangle((0, y, 69, y + 2), fill=c) or d.line((0, y, 69, y), fill=l) for y in (10, 46, 80)]
    for x in range(2, 70, 8): d.rectangle((x, 4, x + 1, 85), fill=c); d.line((x, 4, x, 85), fill=l); d.polygon([(x - 1, 4), (x + 2, 4), (x, 0)], fill=l)
    [d.ellipse((x, 24, x + 8, 34), outline=c) for x in range(2, 66, 16)]; save(im, 'gate')
    # ケヤキ
    R = random.Random(12); im, d = new(84, 128); d.polygon([(38, 128), (47, 128), (45, 60), (40, 60)], fill=h('6d5646')); d.line((45, 62, 47, 127), fill=h('4d3b2f')); d.line((42, 80, 26, 56), fill=h('6d5646'), width=3); d.line((43, 74, 60, 52), fill=h('6d5646'), width=3)
    for col, n, dy in (('2f5a44', 60, 5), ('3f7350', 60, 0), ('5a9060', 34, -4), ('7fb274', 26, -8)):
        for _ in range(n):
            a, r = R.random() * 6.283, R.random() ** .6; x, y = 42 + np.cos(a) * r * 33, 38 + dy + np.sin(a) * r * 27; q = R.randint(2, 6) if n > 30 else R.randint(1, 3); d.ellipse((x - q, y - q, x + q, y + q), fill=h(col))
    save(im, 'tree')
    # 開いた傘（ギアが持つ）
    im, d = new(44, 24); red, dk, lt = h('d9503f'), h('9c3329'), h('f58a72')
    d.pieslice((1, 2, 42, 40), 180, 360, fill=red); d.pieslice((22, 2, 42, 40), 180, 360, fill=mix(red, dk, .45)); d.pieslice((14, 2, 29, 40), 180, 360, fill=mix(red, lt, .35)); d.arc((1, 2, 42, 40), 180, 360, fill=OL)
    for x in (1, 11, 22, 32): d.pieslice((x, 17, x + 10, 25), 180, 360, fill=(0, 0, 0, 0)); d.arc((x, 17, x + 10, 25), 180, 360, fill=OL)
    d.line((9, 9, 16, 5), fill=lt); d.rectangle((21, 0, 22, 3), fill=OL); save(im, 'kasa')
    # 休める場所：朝礼台・とび箱
    im, d = new(52, 22); d.rectangle((0, 0, 51, 3), fill=h('dfe4e2')); d.line((0, 0, 51, 0), fill=h('ffffff')); d.line((0, 4, 51, 4), fill=h('7f8a8a')); [d.rectangle((x, 5, x + 2, 21), fill=h('a9b3b2')) for x in (3, 46)]; d.line((5, 7, 46, 19), fill=h('8a9594')); d.line((46, 7, 5, 19), fill=h('8a9594')); save(im, 'dai')
    im, d = new(44, 34); d.polygon([(6, 0), (37, 0), (43, 33), (0, 33)], fill=h('d9a767')); d.rectangle((5, 0, 38, 6), fill=h('f1ece0')); d.line((5, 0, 38, 0), fill=h('ffffff')); d.line((5, 6, 38, 6), fill=h('a59d8a')); [d.line((4 - (y - 14) // 9, y, 39 + (y - 14) // 9, y), fill=h('9a6c37')) for y in (14, 23, 32)]; [d.rectangle((18, y, 25, y + 2), fill=h('6d4a24')) for y in (10, 18, 27)]; save(im, 'tobi')
    im, d = new(7, 5); d.ellipse((0, 1, 5, 4), fill=h('7fb274')); d.line((1, 3, 6, 1), fill=h('4d7d4c')); save(im, 'leaf')

# ---------- 図書館 ----------
BC = ['8f3b35', 'b5653a', 'c99a45', '3d6b5a', '2f5673', '5c4a78', '7a5236', 'd8c9a4', '4a6b86', 'a34a55']
def books(d, R, x0, x1, y, hh, dim=0):
    """棚の1段に本をならべる（y は棚板の上）"""
    x = x0
    while x < x1 - 2:
        w = R.choice([3, 3, 4, 4, 5, 6]); k = R.randint(hh - 8, hh - 3); c = mix(h(R.choice(BC)), (40, 26, 30, 255), dim); w = min(w, x1 - x); n = R.random()
        if n < .06: x += R.randint(3, 6); continue
        d.rectangle((x, y - k, x + w - 1, y - 1), fill=c); d.line((x, y - k, x, y - 1), fill=mix(c, (255, 240, 210, 255), .3)); w > 3 and d.line((x + w - 1, y - k, x + w - 1, y - 1), fill=mix(c, (0, 0, 0, 255), .35))
        if w > 3 and n > .35: d.line((x + 1, y - k + 3, x + w - 2, y - k + 3), fill=mix(h('f0d48a'), c, dim * .8)); n > .7 and d.line((x + 1, y - 4, x + w - 2, y - 4), fill=mix(h('f0d48a'), c, dim * .8))
        x += w
def case(n, w, hh, seed, dim=0):
    R = random.Random(seed); im, d = new(w, hh); wd, lt, dk = [mix(h(c), (40, 26, 30, 255), dim) for c in ('8a5a38', 'b98254', '553420')]
    d.rectangle((0, 0, w - 1, hh - 1), fill=wd); rows = max(1, (hh - 12) // 22); step = (hh - 12) / rows
    for r in range(rows):
        y0 = 7 + round(r * step); y1 = 7 + round((r + 1) * step) - 3; d.rectangle((4, y0, w - 5, y1), fill=mix(dk, (0, 0, 0, 255), .35)); m = [4] + ([w // 2 - 1] if w > 60 else []) + [w - 4]
        for a, b in zip(m, m[1:]): books(d, R, a + (2 if a > 4 else 0), b, y1 + 1, y1 - y0, dim)
        if w > 60: d.rectangle((w // 2 - 1, y0, w // 2 + 1, y1), fill=wd); d.line((w // 2 - 1, y0, w // 2 - 1, y1), fill=lt)
        d.rectangle((3, y1 + 1, w - 4, y1 + 3), fill=wd); d.line((3, y1 + 1, w - 4, y1 + 1), fill=lt)
    d.rectangle((0, 0, w - 1, 4), fill=wd); d.line((0, 0, w - 1, 0), fill=lt); d.line((0, 1, w - 1, 1), fill=mix(lt, wd, .5)); d.line((0, 5, w - 1, 5), fill=dk); d.line((0, 0, 0, hh), fill=lt); d.line((w - 1, 1, w - 1, hh), fill=dk); d.rectangle((0, hh - 5, w - 1, hh - 1), fill=dk); save(im, n)
def library():
    # 奥のかべ：高い窓と遠い本棚（横につながる）
    W, H = 240, 300; im, d = new(W, H); R = random.Random(9); wall = h('6e4f49')
    d.rectangle((0, 0, W, H), fill=wall)
    for x in range(0, W, 120): d.rectangle((x, 0, x + 9, H), fill=h('7d5b52')); d.line((x, 0, x, H), fill=h('93705f')); d.line((x + 9, 0, x + 9, H), fill=h('523835'))
    sky = grad(48, 150, [(0, '#f0a96b'), (.5, '#f7c98a'), (1, '#ffe6b0')])
    for x0 in (41, 161):
        y0 = 28; mk = Image.new('L', (48, 150), 0); q = ImageDraw.Draw(mk); q.pieslice((0, 0, 47, 47), 180, 360, fill=255); q.rectangle((0, 24, 47, 149), fill=255)
        fr = Image.new('L', (56, 158), 0); q = ImageDraw.Draw(fr); q.pieslice((0, 0, 55, 55), 180, 360, fill=255); q.rectangle((0, 28, 55, 157), fill=255); im.paste(h('a27a62'), (x0 - 4, y0 - 4), fr); im.paste(sky, (x0, y0), mk)
        for _ in range(9): cx, cy, r = R.randint(0, 47), 118 + R.randint(-6, 26), R.randint(5, 11); [d.point((x0 + i, y0 + j), fill=h('d98f5e')) for i in range(max(0, cx - r), min(48, cx + r)) for j in range(max(0, cy - r), min(150, cy + r)) if (i - cx) ** 2 + (j - cy) ** 2 < r * r]
        [d.line((x0 + i, y0 + (0 if i == 23 else 12), x0 + i, y0 + 149), fill=h('7d5b4c')) for i in (11, 23, 35)]; [d.line((x0, y0 + j, x0 + 47, y0 + j), fill=h('7d5b4c')) for j in (24, 56, 88, 120)]
        d.rectangle((x0 - 7, y0 + 150, x0 + 54, y0 + 154), fill=h('b98d6f')); d.line((x0 - 7, y0 + 154, x0 + 54, y0 + 154), fill=h('523835'))
    d.rectangle((0, 196, W, 199), fill=h('93705f')); d.line((0, 199, W, 199), fill=h('523835'))
    save(im, 'lib_wall')
    im, d = new(256, 96)
    for i, (x, w, hh) in enumerate(((0, 62, 88), (64, 62, 88), (150, 50, 70), (202, 50, 70))):
        case('_t', w, hh, 20 + i, .52); t = Image.open(OUT / '_t.webp').convert('RGBA'); im.alpha_composite(t, (x, 96 - hh))
    (OUT / '_t.webp').unlink(); save(im, 'lib_far')
    case('case_a', 84, 76, 1); case('case_b', 74, 122, 2); case('case_c', 70, 80, 3)
    # 床（寄せ木）
    R = random.Random(5); im, d = new(96, 90); d.rectangle((0, 0, 95, 89), fill=h('a06d42'))
    for r, (y0, y1) in enumerate(((0, 3), (4, 9), (10, 18), (19, 31), (32, 48), (49, 69), (70, 89))):
        st = 24 + r * 4
        for x in range(-(r % 2) * st // 2, 96, st):
            c = mix(h('a06d42'), h(R.choice(['b98252', '8a5a36', 'a9764a'])), .7); d.rectangle((x, y0, x + st - 1, y1), fill=c); d.line((x, y0, x + st - 1, y0), fill=mix(c, (255, 230, 190, 255), .22)); d.line((x + st - 1, y0, x + st - 1, y1), fill=h('6b4327'))
        d.line((0, y1, 95, y1), fill=h('74492b'))
    d.line((0, 0, 95, 0), fill=h('e0b07c')); save(im, 'lib_floor')
    # 開いた本（足場。0＝ふつう、1〜4＝ページがめくれる）
    fr = []
    for k in range(5):
        im, d = new(48, 40); y = 34; d.polygon([(2, y + 2), (22, y + 4), (25, y + 4), (45, y + 2), (45, y + 5), (2, y + 5)], fill=h('8f3b35')); d.line((2, y + 5, 45, y + 5), fill=h('5c221f'))
        for s, a in ((1, 0), (-1, 1)):
            for t in range(21):
                x = 23 - s * t - (0 if s > 0 else -1); top = y - round(5 * np.sin(min(1, t / 9) * 1.5708) - t * .06); d.line((x, top, x, y + 3 - (t > 17)), fill=h('f3e8cc')); d.point((x, top), fill=h('fffaf0')); t % 2 == 0 and 3 < t < 18 and d.point((x, top + 2), fill=h('b9a98a')); d.point((x, y + 2), fill=h('cdbf9e'))
        d.line((23, y - 1, 23, y + 3), fill=h('b9a98a')); d.line((24, y - 1, 24, y + 3), fill=h('dccfae'))
        if k:
            a = (.5, 1.1, 1.75, 2.5)[k - 1]
            for t in range(22):
                b = a + (t / 22) * (.5 if k < 3 else -.35); x = 24 + np.cos(b) * t; yy = y - 2 - np.sin(b) * t * 1.35; d.line((x, yy, x, yy + 2), fill=h('fffaf0')); d.point((x, yy + 2), fill=h('cdbf9e'))
        fr.append(np.asarray(im))
    save(Image.fromarray(np.concatenate(fr, 1)), 'book')
    # 動くはしご
    im, d = new(34, 170); w, l, k = h('c08a52'), h('e6b87e'), h('7a4f2a')
    for x in (3, 27): d.rectangle((x, 0, x + 3, 163), fill=w); d.line((x, 0, x, 163), fill=l); d.line((x + 3, 0, x + 3, 163), fill=k)
    [d.rectangle((6, y, 27, y + 2), fill=w) or d.line((6, y, 27, y), fill=l) or d.line((6, y + 3, 27, y + 3), fill=k) for y in range(8, 160, 14)]
    [d.ellipse((x, 162, x + 7, 169), fill=h('4a4038')) or d.point((x + 3, 165), fill=h('b9ae97')) for x in (1, 25)]; save(im, 'ladder')
    im, d = new(40, 9); d.rectangle((0, 0, 39, 7), fill=w); d.rectangle((0, 0, 39, 1), fill=l); d.line((0, 8, 39, 8), fill=k); [d.point((x, 4), fill=k) for x in (3, 36)]; d.line((8, 4, 31, 4), fill=mix(w, k, .4)); save(im, 'step')
    # はしごの道にある長い本棚（下段だけ）と、とび出した大きな本
    case('case_long', 128, 122, 7, .22)
    im, d = new(26, 26); c = h('3d6b5a'); L = mix(c, (255, 255, 255, 255), .35); d.rectangle((0, 0, 25, 25), fill=c); d.rectangle((0, 0, 25, 1), fill=L); d.line((0, 0, 0, 25), fill=L); d.line((25, 0, 25, 25), fill=h('1f3d33')); d.line((0, 25, 25, 25), fill=h('1f3d33')); d.rectangle((4, 4, 21, 21), outline=h('e0bd6a')); bulb(d, 8, 6); save(im, 'bigbook')
    # 机とランプ・つり下がる明かり
    im, d = new(84, 44); d.rectangle((0, 18, 83, 22), fill=h('a56b3f')); d.line((0, 18, 83, 18), fill=h('dca06a')); d.line((0, 23, 83, 23), fill=h('5c3820')); [d.rectangle((x, 24, x + 4, 43), fill=h('8a5733')) for x in (5, 74)]; d.rectangle((9, 30, 74, 31), fill=h('6b4327'))
    d.rectangle((22, 6, 23, 16), fill=h('c9a45a')); d.rectangle((17, 16, 28, 17), fill=h('c9a45a')); d.pieslice((12, 0, 34, 14), 180, 360, fill=h('2f7a5a')); d.line((12, 7, 34, 7), fill=h('7fd0a0')); d.rectangle((14, 8, 32, 8), fill=h('fff3c4'))
    [d.rectangle((50, 14 - i * 3, 68 - i * 2, 17 - i * 3), fill=h(c)) for i, c in enumerate(('2f5673', 'b5653a', 'd8c9a4'))]; save(im, 'desk')
    im, d = new(22, 20); d.rectangle((9, 0, 12, 4), fill=h('c9a45a')); d.rectangle((6, 4, 15, 5), fill=h('c9a45a')); d.ellipse((2, 5, 19, 19), fill=h('fff0c8')); d.arc((2, 5, 19, 19), 20, 120, fill=h('e0b878')); save(im, 'globe')

# ---------- お祭りの夜 ----------
def matsuri():
    save(grad(8, 320, [(0, '#0c0a26'), (.4, '#1e1a48'), (.7, '#46305f'), (1, '#8a4a5a')]), 'sky_f')
    # 遠くの山と、参道のちょうちんの列（横につながる）
    im, d = new(512, 120); R = random.Random(3)
    for x in range(512): y = 34 + 16 * np.sin(x / 512 * 6.283) + 9 * np.sin(x / 512 * 6.283 * 3 + 1); d.line((x, y, x, 119), fill=h('1b1a3e')); d.line((x, y + 34 + 6 * np.sin(x / 512 * 6.283 * 2), x, 119), fill=h('24204a'))
    for x in range(0, 512, 5): y = 66 + 6 * np.sin(x / 512 * 6.283 * 2); q = R.randint(2, 5); d.polygon([(x - q, y + 4), (x, y - q * 2), (x + q, y + 4)], fill=h('24204a'))
    for k in range(3):
        for x in range(4, 512, 12 + k * 4): y = 82 + k * 13 + 3 * np.sin(x / 512 * 6.283 * 4 + k); d.rectangle((x, y, x + 1, y + 2), fill=h(('c9583f', 'e88a4a', 'ffb45c')[k])); d.point((x, y), fill=h('ffe2a0'))
    save(im, 'yama')
    # ちょうちん（赤・白）
    for n, (c, dk, lt) in {'cho_a': ('e2503a', 'a02f28', 'ff9a6a'), 'cho_b': ('fff0d2', 'd8b98a', 'ffffff')}.items():
        im, d = new(22, 30); d.rectangle((7, 0, 14, 3), fill=h('2a1d1a')); d.ellipse((1, 3, 20, 25), fill=h(c)); d.arc((1, 3, 20, 25), 0, 360, fill=OL); [d.line((3, y, 18, y), fill=h(dk)) for y in (8, 12, 16, 20)]; d.ellipse((5, 6, 10, 20), fill=mix(h(c), h(lt), .7)); [d.line((5, y, 10, y), fill=mix(h(dk), h(lt), .4)) for y in (8, 12, 16, 20)]
        d.rectangle((7, 25, 14, 27), fill=h('2a1d1a')); d.line((9, 28, 9, 29), fill=h('c99a45')); d.line((12, 28, 12, 29), fill=h('c99a45')); bulb_ok = n == 'cho_a' and d.rectangle((12, 10, 15, 17), fill=h('fff0d2')); save(im, n)
    # 屋台（3つ：りんごあめ・金魚・かざぐるま）
    for k, (a, b) in enumerate((('d9503f', 'fff3dc'), ('2f6f9a', 'fff3dc'), ('e0953a', 'fff3dc'))):
        R = random.Random(30 + k); im, d = new(92, 76); W = 92
        d.rectangle((4, 22, 6, 75), fill=h('8a5a38')); d.rectangle((85, 22, 87, 75), fill=h('6b4327')); d.rectangle((7, 22, 84, 50), fill=h('ffe6ac')); d.rectangle((7, 22, 84, 27), fill=h('fff6da'))
        d.polygon([(8, 2), (83, 2), (91, 18), (0, 18)], fill=h(b))
        for i in range(0, 8, 2): d.polygon([(8 + i * 9.4, 2), (17 + i * 9.4, 2), (11.4 + i * 11.4, 18), (i * 11.4, 18)], fill=h(a))
        d.line((8, 2, 83, 2), fill=h('ffffff'))
        for i in range(8): d.pieslice((i * 11.4, 12, i * 11.4 + 11, 24), 0, 180, fill=h(a if i % 2 == 0 else b)); d.arc((i * 11.4, 12, i * 11.4 + 11, 24), 0, 180, fill=mix(h(a), OL, .5))
        if k == 0:
            for i in range(9): x = 12 + i * 8; d.line((x + 2, 38, x + 2, 50), fill=h('e9d5a8')); d.ellipse((x - 1, 31 + i % 2 * 3, x + 6, 38 + i % 2 * 3), fill=h('c22f2f')); d.point((x + 1, 33 + i % 2 * 3), fill=h('ffb0a0'))
        if k == 1:
            for i in range(6): x = 11 + i * 13; d.polygon([(x, 32), (x + 8, 32), (x + 9, 44), (x + 4, 48), (x - 1, 44)], fill=h('bfe4ec')); d.line((x, 32, x + 4, 27), fill=h('fffdf5')); d.line((x + 8, 32, x + 4, 27), fill=h('fffdf5')); d.rectangle((x + 2, 38, x + 5, 40), fill=h('e8623a')); d.point((x + 6, 39), fill=h('ffb08a'))
        if k == 2:
            for i in range(6):
                x, y = 15 + i * 12, 36 + i % 2 * 4; d.line((x, y, x, 50), fill=h('e9d5a8')); [d.polygon([(x, y), (x + p, y + q), (x + p2, y + q2)], fill=h(c)) for (p, q, p2, q2), c in zip(((0, -6, 5, -4), (6, 0, 4, 5), (0, 6, -5, 4), (-6, 0, -4, -5)), ('d9503f', '3f7fb0', 'f4d35e', '5aa469'))]; d.point((x, y), fill=OL)
        d.rectangle((2, 50, 89, 54), fill=h('b9804c')); d.line((2, 50, 89, 50), fill=h('e6b87e')); d.rectangle((5, 55, 86, 75), fill=h(a)); d.rectangle((5, 55, 86, 57), fill=mix(h(a), OL, .4)); [d.rectangle((x, 60, x + 9, 72), fill=mix(h(a), h(b), .82)) for x in (14, 41, 68)]; save(im, f'yatai{k}')
    # 鳥居
    im, d = new(120, 124); c, dk, lt = h('d2452f'), h('8f2a20'), h('f27a58')
    for x in (20, 90): d.rectangle((x, 22, x + 9, 123), fill=c); d.line((x, 22, x, 123), fill=lt); d.rectangle((x + 7, 22, x + 9, 123), fill=dk); d.rectangle((x - 2, 112, x + 11, 123), fill=h('2b2226'))
    d.polygon([(0, 2), (12, 6), (107, 6), (119, 2), (117, 13), (105, 16), (14, 16), (2, 13)], fill=c); d.line((12, 6, 107, 6), fill=h('2b2226'), width=3); d.line((0, 2, 12, 5), fill=h('2b2226'), width=3); d.line((119, 2, 107, 5), fill=h('2b2226'), width=3); d.line((14, 16, 105, 16), fill=dk)
    d.rectangle((10, 34, 109, 41), fill=c); d.line((10, 34, 109, 34), fill=lt); d.line((10, 41, 109, 41), fill=dk); d.rectangle((52, 16, 67, 34), fill=h('2b2226')); d.rectangle((54, 18, 65, 32), fill=h('e0bd6a')); save(im, 'torii')
    im, d = new(10, 168); d.rectangle((3, 0, 7, 167), fill=h('7a5236')); d.line((3, 0, 3, 167), fill=h('b98254')); d.line((7, 0, 7, 167), fill=h('4a3020')); d.rectangle((1, 6, 9, 9), fill=h('fff3dc')); d.rectangle((1, 150, 9, 167), fill=h('d2452f')); save(im, 'hashira')

# ---------- 始発の駅 ----------
def eki():
    save(grad(8, 320, [(0, '#1b2a5a'), (.35, '#4a5590'), (.6, '#a07a9e'), (.8, '#ee9f86'), (1, '#ffd49a')]), 'sky_e')
    # 電車（まん中の車両・先頭）
    for n in ('car', 'car_f'):
        im, d = new(120, 60); body, st, dk = h('f1ece0'), h('d9603f'), h('b7b0a0'); y0 = 6; f = n == 'car_f'
        d.rectangle((0, y0, 117, 47), fill=body); d.rectangle((0, y0, 117, y0 + 2), fill=h('c9c4ba')); d.line((0, y0, 117, y0), fill=h('ffffff')); d.rectangle((0, 32, 117, 38), fill=st); d.line((0, 32, 117, 32), fill=h('f08e6a')); d.rectangle((0, 44, 117, 47), fill=dk)
        for x in (26, 74): d.rectangle((x, 1, x + 22, y0 - 1), fill=h('a8a59d')); d.line((x, 1, x + 22, 1), fill=h('dedbd2')); [d.line((i, 3, i, 5), fill=h('7d7a73')) for i in range(x + 2, x + 22, 3)]
        for x in (8, 60, 106 if not f else 60): d.rectangle((x, 13, x + 10, 43), fill=h('ddd6c6')); d.rectangle((x + 2, 15, x + 8, 28), fill=h('ffe9b4')); d.line((x, 13, x, 43), fill=h('9f988a')); d.line((x + 10, 13, x + 10, 43), fill=h('9f988a'))
        for x in (22, 40, 74, 90): d.rectangle((x, 14, x + 13, 27), fill=h('8b8578')); d.rectangle((x + 1, 15, x + 12, 26), fill=h('ffe9b4')); d.rectangle((x + 1, 22, x + 12, 26), fill=h('3f6f8f')); d.line((x + 6, 15, x + 6, 19), fill=h('c9b98a'))
        if f:
            d.rectangle((104, y0, 119, 48), fill=(0, 0, 0, 0)); d.polygon([(104, y0), (111, y0), (118, 24), (118, 47), (104, 47)], fill=st); d.polygon([(106, 12), (111, 12), (116, 27), (106, 27)], fill=h('2f4658')); d.line((108, 25, 112, 14), fill=h('a9d3dc')); d.line((104, y0, 111, y0), fill=h('f08e6a')); d.rectangle((114, 34, 118, 38), fill=h('fff6cf')); d.rectangle((104, 44, 118, 47), fill=h('8a4030'))
        else: d.rectangle((118, 12, 119, 44), fill=h('55524c'))
        for x in (12, 80): d.rectangle((x, 48, x + 26, 51), fill=h('3b3a40')); [(d.ellipse((x + i, 48, x + i + 10, 58), fill=h('2a2930')), d.ellipse((x + i + 3, 51, x + i + 7, 55), fill=h('8f959a'))) for i in (0, 16)]
        d.rectangle((42, 48, 76, 52), fill=h('4a4850')); save(im, n)
    # 線路・土手・ホーム
    im, d = new(48, 60); R = random.Random(5); d.rectangle((0, 4, 47, 59), fill=h('7f7568'))
    for _ in range(420): d.point((R.randrange(48), R.randrange(5, 60)), fill=h(R.choice(['5f574c', '9a8f80', '6e655a', 'aba08f'])))
    [d.rectangle((x, 3, x + 7, 7), fill=h('5b4636')) or d.line((x, 3, x + 7, 3), fill=h('836650')) for x in range(2, 48, 12)]; d.rectangle((0, 0, 47, 2), fill=h('8f8a86')); d.line((0, 0, 47, 0), fill=h('e6e0d6')); save(im, 'track')
    im, d = new(64, 96); d.rectangle((0, 0, 63, 95), fill=h('9a8f7e')); d.rectangle((0, 0, 63, 3), fill=h('c9bda6')); d.line((0, 0, 63, 0), fill=h('ece0c8')); d.line((0, 4, 63, 4), fill=h('6d6558'))
    for r, y in enumerate(range(5, 96, 10)): d.line((0, y + 9, 63, y + 9), fill=h('7a7163')); [d.line((x, y, x, y + 9), fill=h('7a7163')) for x in range((r % 2) * 8, 64, 16)]; [d.rectangle((x + 2, y + 2, x + 9, y + 6), fill=h('a59a88')) for x in range((r % 2) * 8, 60, 32)]
    save(im, 'dote')
    im, d = new(96, 90); d.rectangle((0, 0, 95, 89), fill=h('bdb6a8')); d.line((0, 0, 95, 0), fill=h('ece6d8')); d.rectangle((0, 1, 95, 4), fill=h('c9c2b3')); d.rectangle((0, 5, 95, 9), fill=h('f0bc3c')); [d.rectangle((x, 6, x + 2, 8), fill=h('c8921f')) for x in range(1, 96, 5)]; d.rectangle((0, 10, 95, 15), fill=h('c9c2b3')); [d.line((x, 10, x, 15), fill=h('a39c8d')) for x in range(0, 96, 24)]; d.rectangle((0, 16, 95, 19), fill=h('e4dfd2')); d.line((0, 20, 95, 20), fill=h('7d776a'))
    d.rectangle((0, 21, 95, 89), fill=h('8f887a')); [d.line((0, y, 95, y), fill=h('7b7466')) for y in range(32, 90, 12)]; [d.line((x, 21, x, 89), fill=h('7b7466')) for x in (0, 48)]; save(im, 'home')
    # ホームの屋根と柱・時計・ベンチ
    im, d = new(220, 132); d.polygon([(0, 14), (12, 2), (207, 2), (219, 14)], fill=h('4f6a72')); d.line((12, 2, 207, 2), fill=h('8fb0b8')); d.rectangle((0, 14, 219, 18), fill=h('e8e0cc')); d.line((0, 18, 219, 18), fill=h('8f8670')); [d.line((x, 3, x - 6 + (x > 110) * 12, 13), fill=h('3d545b')) for x in range(20, 206, 15)]
    for x in (30, 184): d.rectangle((x, 19, x + 5, 131), fill=h('d8d0bc')); d.line((x, 19, x, 131), fill=h('f5efdf')); d.line((x + 5, 19, x + 5, 131), fill=h('9a917c')); d.rectangle((x - 2, 122, x + 7, 131), fill=h('4f6a72')); d.line((x + 2, 34, x - 10, 19), fill=h('b5ad98')); d.line((x + 3, 34, x + 15, 19), fill=h('b5ad98'))
    [d.rectangle((x, 19, x + 30, 21), fill=h('fff8dc')) for x in (52, 92, 132)]; d.rectangle((109, 19, 110, 28), fill=h('6b6658')); d.ellipse((99, 28, 120, 49), fill=h('3f4a50')); d.ellipse((101, 30, 118, 47), fill=h('fffaf0')); d.line((110, 38, 110, 32), fill=OL); d.line((110, 38, 113, 43), fill=OL)
    d.rectangle((60, 112, 96, 114), fill=h('c97f45')); d.rectangle((60, 104, 96, 107), fill=h('c97f45')); d.line((60, 104, 96, 104), fill=h('f0b078')); d.line((60, 112, 96, 112), fill=h('f0b078')); [d.rectangle((x, 104, x + 2, 131), fill=h('5d6468')) for x in (63, 91)]; save(im, 'yane')
    # 信号（よける物）・架線柱・トンネル
    im, d = new(18, 28); d.rectangle((0, 0, 17, 27), fill=h('2c3136')); d.line((0, 0, 17, 0), fill=h('6d757b')); d.line((0, 0, 0, 27), fill=h('6d757b')); d.ellipse((4, 3, 13, 12), fill=h('ff5a3c')); d.ellipse((6, 5, 8, 7), fill=h('ffd0b0')); d.ellipse((4, 15, 13, 24), fill=h('4a3a24')); d.arc((4, 15, 13, 24), 0, 360, fill=h('16181a')); save(im, 'shingo')
    im, d = new(60, 176); c, l, k = h('8d959b'), h('c9cfd3'), h('5d656b'); d.rectangle((4, 0, 8, 175), fill=c); d.line((4, 0, 4, 175), fill=l); d.line((8, 0, 8, 175), fill=k); d.line((8, 22, 54, 14), fill=c, width=2); d.line((8, 34, 44, 17), fill=k); d.rectangle((50, 12, 53, 22), fill=h('6d5a45')); d.rectangle((0, 164, 12, 175), fill=h('a59d8c')); save(im, 'kasen')


# ---------- 走りのための物（跳ね台・加速の床・箱・光・ゴールの箱） ----------
def gear():
    # 段ボール箱（走ってくだく）
    im, d = new(22, 20); d.rectangle((0, 0, 21, 19), fill=h('c99559')); d.rectangle((0, 0, 21, 3), fill=h('e2b478')); d.line((0, 0, 21, 0), fill=h('f4d09a')); d.rectangle((9, 0, 12, 19), fill=h('eadbb8')); d.rectangle((9, 0, 12, 3), fill=h('fff3d6')); d.rectangle((14, 11, 18, 15), fill=h('a8743f')); d.rectangle((0, 0, 21, 19), outline=h('7a4f2a')); save(im, 'hako')
    im, d = new(8, 8); d.rectangle((0, 1, 6, 7), fill=h('c99559')); d.line((0, 1, 6, 1), fill=h('f4d09a')); save(im, 'kakera')
    # 加速の床：光る矢じりが3コマで流れる
    fr = []
    for k in range(3):
        im, d = new(44, 9); d.rectangle((0, 3, 43, 8), fill=h('2f3a52')); d.line((0, 3, 43, 3), fill=h('8fa6cf')); d.line((0, 8, 43, 8), fill=h('1b2233'))
        for i in range(4): x = 3 + i * 11; c = h('fff3b8' if (i + 3 - k) % 3 == 0 else 'f0a63c'); [d.line((x + j, 4 + j, x + j + 3, 4 + j), fill=c) for j in range(2)]; [d.line((x + 1 - j, 6 + j, x + 4 - j, 6 + j), fill=c) for j in range(2)]
        fr.append(np.array(im))
    save(Image.fromarray(np.concatenate(fr, 1)), 'pad')
    # 光（2コマ）
    fr = []
    for k in range(2):
        im, d = new(9, 9); d.ellipse((1, 1, 7, 7), fill=h('ffc54a')); d.ellipse((2, 2, 5, 5), fill=h('fff0b0')); d.rectangle((3, 2, 4, 3), fill=h('ffffff'))
        if k: d.point([(4, 0), (4, 8), (0, 4), (8, 4)], fill=h('fff0b0'))
        fr.append(np.array(im))
    save(Image.fromarray(np.concatenate(fr, 1)), 'orb')
    # 跳ね台：ふくらんだ袋（コンビニ・町）／さかさの傘（雨）／太鼓（お祭り）／座席（駅）
    im, d = new(40, 24); d.ellipse((1, 5, 38, 30), fill=h('dfe6ea')); d.rectangle((0, 24, 39, 30), fill=(0, 0, 0, 0)); d.ellipse((6, 8, 20, 22), fill=h('f8fbfc')); d.arc((1, 5, 38, 30), 180, 360, fill=OL); d.line((3, 23, 36, 23), fill=OL); d.polygon([(16, 7), (23, 7), (27, 0), (20, 3), (12, 0)], fill=h('dfe6ea')); d.line((16, 7, 23, 7), fill=h('d9503f')); d.line((26, 12, 30, 20), fill=h('b3bfc6')); d.line((12, 14, 10, 21), fill=h('b3bfc6')); save(im, 'sp_bag')
    k = Image.open(OUT / 'kasa.webp').convert('RGBA').transpose(Image.FLIP_TOP_BOTTOM); im, d = new(44, 24); im.alpha_composite(k); save(im, 'sp_kasa')
    im, d = new(40, 26); d.rectangle((2, 5, 37, 22), fill=h('b8452f')); d.rectangle((4, 5, 9, 22), fill=h('dd6a4a')); d.rectangle((30, 5, 37, 22), fill=h('8a2f22')); d.ellipse((0, 0, 39, 9), fill=h('f4e4c0')); d.ellipse((6, 1, 33, 7), fill=h('fff6dd')); d.arc((0, 0, 39, 9), 0, 360, fill=OL); d.line((2, 5, 2, 22), fill=OL); d.line((37, 5, 37, 22), fill=OL); d.rectangle((1, 21, 38, 25), fill=h('6e2a1c')); [d.rectangle((x, 9, x + 1, 10), fill=h('ffe0a0')) for x in range(5, 36, 5)]; save(im, 'sp_taiko')
    im, d = new(44, 24); d.rounded_rectangle((0, 0, 43, 12), 4, fill=h('3f6fa0'), outline=OL); d.line((4, 2, 39, 2), fill=h('86b2da')); d.line((21, 2, 21, 11), fill=h('2b4f78')); d.rectangle((2, 12, 41, 17), fill=h('2b4f78')); [d.rectangle((x, 18, x + 3, 23), fill=h('8d959b')) for x in (4, 36)]; save(im, 'sp_seat')
    im, d = new(44, 9); d.rectangle((0, 0, 43, 6), fill=h('b07a4a')); d.line((0, 0, 43, 0), fill=h('e8bd88')); d.line((0, 6, 43, 6), fill=h('6b4327')); d.line((14, 1, 14, 5), fill=h('8a5a34')); d.line((30, 1, 30, 5), fill=h('8a5a34')); [d.rectangle((x, 7, x + 3, 8), fill=h('4a2f1c')) for x in (4, 36)]; save(im, 'ita')
    # ゴール：実物のアイデアBOX（段ボールに白い紙）
    im, d = new(72, 58); d.polygon([(0, 14), (9, 3), (62, 3), (71, 14)], fill=h('dcb584')); d.rectangle((20, 7, 51, 10), fill=h('2a1d14')); d.line((9, 3, 62, 3), fill=h('f0d0a4')); d.rectangle((0, 14, 71, 57), fill=h('c99c69')); d.line((0, 14, 71, 14), fill=h('e8c696')); d.rectangle((64, 15, 71, 57), fill=h('ad8252')); d.rectangle((0, 54, 71, 57), fill=h('a87d4e'))
    d.rectangle((7, 19, 60, 49), fill=h('fffdf5')); d.line((7, 50, 61, 50), fill=h('8f6a40')); G5 = {'B': ('1110', '1001', '1110', '1001', '1110'), 'O': ('0110', '1001', '1001', '1001', '0110'), 'X': ('10001', '01010', '00100', '01010', '10001'), 'ア': ('11111', '00001', '00110', '00100', '01000'), 'イ': ('00010', '00100', '01100', '10100', '00100'), 'デ': ('01110', '00000', '11111', '00100', '01000')}
    def word(t, x, y, k):
        for c in t:
            for r, row in enumerate(G5[c]):
                for q, v in enumerate(row):
                    if v == '1': d.rectangle((x + q * k, y + r * k, x + q * k + k - 1, y + r * k + k - 1), fill=OL)
            x += (len(G5[c][0]) + 1) * k
    word('アイデア', 11, 22, 2); word('BOX', 12, 35, 2)
    d.ellipse((46, 34, 56, 44), fill=h('ffcf5a'), outline=OL); d.rectangle((49, 45, 53, 46), fill=OL)
    d.line((0, 14, 0, 57), fill=OL); d.line((71, 14, 71, 57), fill=OL); d.line((0, 57, 71, 57), fill=OL); d.line((0, 14, 9, 3), fill=OL); d.line((71, 14, 62, 3), fill=OL); d.line((9, 2, 62, 2), fill=OL); save(im, 'goal')


def suizoku():
    """水族館：大きな窓の向こうの海・水そう・魚・ジンベエザメ・クラゲ"""
    import math
    save(grad(8, 320, [(0, '0b2f58'), (.4, '15608f'), (.75, '2f9cc0'), (1, '7fdbe0')]), 'sky_a')
    # 遠くの岩とサンゴ（横につながる）
    R = random.Random(5); im, d = new(256, 96)
    for lay, (c, hi, n) in enumerate([('2b86a8', 78, 9), ('1f6d92', 52, 13)]):
        for i in range(n):
            x = int((i + R.random() * .5) * 256 / n); w = R.randint(16, 34); t = 96 - R.randint(int(hi * .45), hi)
            for o in (-256, 0, 256):
                d.polygon([(x - w + o, 96), (x - w // 2 + o, t + 12), (x - w // 5 + o, t), (x + w // 4 + o, t + 3), (x + w // 2 + o, t + 16), (x + w + o, 96)], fill=h(c))
                if lay: [d.line((x + k * 5 + o, t + 14, x + k * 7 + o, t - 2 - (k % 2) * 5), fill=h('2f88ac'), width=2) for k in (-2, -1, 0, 1, 2)]
    save(im, 'aq_far')
    # 窓のわく
    im, d = new(26, 320); d.rectangle((0, 0, 25, 319), fill=h('1c2c44')); d.rectangle((2, 0, 6, 319), fill=h('33496b')); d.rectangle((20, 0, 25, 319), fill=h('121e31')); [d.rectangle((11, y, 13, y + 2), fill=h('6a83a8')) for y in range(12, 320, 38)]; save(im, 'aq_waku')
    # 床：水の光が落ちる青いタイル
    im, d = new(96, 90); d.rectangle((0, 0, 95, 89), fill=h('2c5a78')); d.rectangle((0, 0, 95, 2), fill=h('a9e6ee')); d.rectangle((0, 3, 95, 11), fill=h('4b8aa6')); d.line((0, 12, 95, 12), fill=h('1b3b55'))
    for r in range(4):
        y = 13 + r * 20
        for x in range(-24, 96, 32): X = x + (r % 2) * 16; d.rectangle((X, y, X + 30, y + 18), fill=h('326684' if (x // 32 + r) % 2 else '2d5d7b')); d.line((X, y, X + 30, y), fill=h('43809d'))
    save(im, 'aq_floor')
    # 水そうの底：砂とサンゴ
    R = random.Random(8); im, d = new(96, 90); d.rectangle((0, 4, 95, 89), fill=h('d9c795')); [d.rectangle((x, 1 + int(1.6 + 1.6 * math.sin(x / 96 * 6.283 * 2)), x, 6), fill=h('f3e6ba')) for x in range(96)]
    for _ in range(90): x, y = R.randrange(95), R.randrange(9, 88); d.rectangle((x, y, x + 1, y), fill=h(R.choice(['c4b07c', 'eedfb0', 'b79f6c'])))
    save(im, 'suna')
    im, d = new(192, 60)
    def coral(x, hh, c, c2):
        for k, (dx, q) in enumerate([(0, 1), (-7, .7), (7, .75), (-13, .45), (12, .5)]): t = 60 - int(hh * q); d.line((x + dx // 3, 59, x + dx, t + 4), fill=h(c), width=5); d.ellipse((x + dx - 3, t, x + dx + 3, t + 6), fill=h(c)); d.line((x + dx - 1, t + 2, x + dx // 3 - 1, 55), fill=h(c2))
    def kusa(x, hh):
        for k in range(4): d.line([(x + k * 5 + int(2.5 * math.sin((y + k * 9) / 6)), 59 - y) for y in range(0, hh - k * 5 % 14, 2)], fill=h('2f8f6a' if k % 2 else '49b283'), width=2)
    coral(22, 38, 'e8637c', 'ff9fae'); kusa(48, 52); coral(92, 30, 'f0a24a', 'ffd08a'); kusa(112, 34); coral(150, 44, 'b77be0', 'dcb4f6'); kusa(172, 44); save(im, 'sango')
    # 小さな魚：3しゅるい × 2コマ
    cells = []
    for a, b, e in [('ffd24a', 'fff0a8', 'e09a2e'), ('f47b4a', 'fff6ea', 'c9502a'), ('6fc8ff', 'e8fbff', '3a86d0')]:
        for k in range(2):
            im, d = new(14, 9); d.ellipse((3, 1, 12, 7), fill=h(a)); d.line((5, 5, 11, 5), fill=h(b)); d.line((7, 2, 7, 6), fill=h(b)); d.polygon([(4, 4), (0, 1 + k), (0, 7 - k)], fill=h(e)); d.point((10, 3), fill=OL); cells.append(np.array(im))
    save(Image.fromarray(np.concatenate(cells, 1)), 'sakana')
    # ジンベエザメ（頭が右）
    im, d = new(150, 56); B, T, W = h('3f6f94'), h('6d9fbd'), h('d6ecf0')
    top = lambda x: 20 - 13 * math.sin(max(0, min(1, (x - 14) / 134)) ** 1.35 * 3.1416 * .93); bot = lambda x: 24 + 17 * math.sin(max(0, min(1, (x - 14) / 134)) ** 1.5 * 3.1416 * .95)
    for x in range(14, 147):
        a, b = int(top(x)), int(bot(x)); d.line((x, a, x, b), fill=B); d.line((x, a, x, a + 1), fill=T); d.line((x, b - max(1, (b - a) // 3), x, b), fill=W)
    d.polygon([(16, 22), (0, 2), (8, 21), (2, 38), (18, 25)], fill=B); d.polygon([(58, 10), (50, 0), (70, 7)], fill=B); d.polygon([(98, 34), (76, 54), (88, 32)], fill=h('335d7e')); d.line((97, 34, 78, 52), fill=T)
    for x in range(26, 136, 9):
        for q in range(3): y = int(top(x)) + 5 + q * 6 + (x // 9 % 2) * 2; (y < int(bot(x)) - (int(bot(x)) - int(top(x))) // 3 - 1) and d.rectangle((x, y, x + 1, y + 1), fill=h('bfe0ea'))
    d.rectangle((134, 21, 136, 23), fill=OL); d.point((136, 21), fill=h('ffffff')); d.line((141, 27, 147, 26), fill=OL); save(im, 'jinbei')
    # クラゲ：2コマ
    cells = []
    for k in range(2):
        im, d = new(26, 34); w = 1 if k else 0; d.ellipse((1 + w, 0, 24 - w, 22 + k * 2), fill=h('f7c6e4')); d.rectangle((0, 13 + k, 25, 33), fill=(0, 0, 0, 0)); d.ellipse((5, 3, 14, 10), fill=h('fff0fa')); d.line((2 + w, 12 + k, 23 - w, 12 + k), fill=h('d98ac0')); d.arc((1 + w, 0, 24 - w, 22 + k * 2), 180, 360, fill=h('b35f9c'))
        for i, x in enumerate((4, 9, 13, 17, 21)): d.line([(x + int(1.8 * math.sin((y + k * 5 + i * 3) / 3)), 13 + k + y) for y in range(0, 16 - (i % 2) * 5)], fill=h('f0a9d4' if i % 2 else 'ffd9ee'))
        cells.append(np.array(im))
    save(Image.fromarray(np.concatenate(cells, 1)), 'kurage')
    # 屋根を走れる長い水そう
    im, d = new(200, 96); d.rectangle((0, 74, 199, 95), fill=h('31465f')); d.rectangle((0, 74, 199, 76), fill=h('5b7899')); [d.rectangle((x, 80, x + 28, 90), outline=h('22344a')) for x in range(8, 190, 38)]
    d.rectangle((0, 6, 199, 73), fill=h('2f9cc6')); d.rectangle((0, 12, 199, 16), fill=h('8fe3ee')); im.alpha_composite(Image.open(OUT / 'sango.webp').convert('RGBA').crop((0, 0, 192, 60)), (4, 14)); d.rectangle((0, 70, 199, 73), fill=h('efe0b0'))
    f = Image.open(OUT / 'sakana.webp').convert('RGBA'); [im.alpha_composite(f.crop((c * 14, 0, c * 14 + 14, 9)), p) for c, p in [(0, (30, 26)), (0, (48, 34)), (4, (84, 24)), (2, (120, 38)), (4, (140, 28)), (0, (168, 32))]]
    d.rectangle((0, 0, 199, 6), fill=h('48617f')); d.line((0, 0, 199, 0), fill=h('9db8d2')); [d.rectangle((x, 6, x + 3, 74), fill=h('3b536f')) for x in (0, 98, 196)]; d.line((14, 18, 34, 60), fill=h('b9f0f4')); d.line((112, 18, 132, 60), fill=h('b9f0f4')); save(im, 'suiso')
    # 円い水そう（クラゲ）
    im, d = new(46, 124); d.rectangle((0, 100, 45, 123), fill=h('31465f')); d.rectangle((0, 100, 45, 102), fill=h('6a88a8')); d.rectangle((3, 8, 42, 99), fill=h('3b7fc0')); d.rectangle((3, 8, 8, 99), fill=h('6fb8e4')); d.rectangle((38, 8, 42, 99), fill=h('2a5f98')); d.rectangle((0, 0, 45, 8), fill=h('48617f')); d.line((0, 0, 45, 0), fill=h('9db8d2'))
    q = Image.open(OUT / 'kurage.webp').convert('RGBA'); im.alpha_composite(q.crop((0, 0, 26, 34)), (8, 18)); im.alpha_composite(q.crop((26, 0, 52, 34)), (15, 58)); save(im, 'enchu')
    im, d = new(64, 22); d.rectangle((0, 4, 63, 11), fill=h('4f87a8')); d.line((0, 4, 63, 4), fill=h('a4d6e6')); d.rectangle((0, 12, 63, 13), fill=h('274a66')); [d.rectangle((x, 14, x + 4, 21), fill=h('8794a6')) for x in (6, 53)]; save(im, 'isu')
    # 「すべります」の黄色い立て札
    im, d = new(22, 28); d.polygon([(6, 0), (15, 0), (21, 27), (0, 27)], fill=h('f7c832'), outline=OL); d.rectangle((9, 7, 12, 15), fill=OL); d.rectangle((9, 18, 12, 21), fill=OL); d.line((7, 2, 3, 24), fill=h('ffe89a')); save(im, 'fuda')
    # 跳ね台：サンゴ色の丸いいす
    im, d = new(40, 24); d.ellipse((0, 0, 39, 17), fill=h('f0788c'), outline=OL); d.ellipse((5, 2, 28, 10), fill=h('ffb0ba')); d.rectangle((14, 17, 25, 21), fill=h('8794a6')); d.rectangle((8, 21, 31, 23), fill=h('5d6b80')); save(im, 'sp_isu')


if __name__ == '__main__':
    m = chars(); back(); ground(); store(); props(); rain(); library(); matsuri(); eki(); gear(); suizoku()
    m['door'] = DOOR; import bouken_tate; m['tate'] = bouken_tate.tate(); (OUT / 'atlas.json').write_text(json.dumps(m)); print('ok', sum(f.stat().st_size for f in OUT.iterdir()) // 1024, 'KB')
