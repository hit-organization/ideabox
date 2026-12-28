#!/usr/bin/env python3
"""町おこし冒険：ホーム（坂の町）の絵。小さな家・町の人・村長・題字・お店で買う物・船・月。
  python3 tools/bouken_oka.py   # games/bouken/img/{ie6,hito,logo,fune,tsuki,ki,orb,sonchou}.webp と m_*.webp（お店の物）
題字の形は tools/bouken_logo.png（黒＝字。Mochiy Pop One, OFL を小さくして2色にした物）。
"""
import math, random
from PIL import Image, ImageDraw
from bouken_art import new, save, h, mix, OL
from bouken_art import OUT
import pathlib
def ie():
    """坂の小さな家 6種。上の段＝明かりなし、下の段＝明かりあり"""
    W, H = 34, 30; im, d = new(W * 6, H * 2)
    WL = ['4b5078', '54557c', '474f72', '5a5880', '4a5a7c', '524c74']; RF = ['343a64', '3d3560', '2c4260', '463a5e', '31486a', '3a3a68']; SZ = [(26, 15, 8), (22, 19, 7), (30, 13, 9), (20, 22, 6), (28, 17, 7), (24, 14, 10)]
    for on in range(2):
        for i in range(6):
            w, hh, rf = SZ[i]; x = i * W + (W - w) // 2; y = H * (on + 1); c = h(WL[i]); c = mix(c, h('c99a78'), .3) if on else c; r = h(RF[i])
            d.rectangle((x, y - hh, x + w - 1, y - 1), fill=c); d.rectangle((x + w - 3, y - hh, x + w - 1, y - 1), fill=mix(c, (0, 0, 0, 255), .25)); d.line((x, y - hh, x, y - 1), fill=mix(c, (255, 255, 255, 255), .16))
            d.polygon([(x - 2, y - hh), (x + 4, y - hh - rf), (x + w - 5, y - hh - rf), (x + w + 1, y - hh)], fill=r); d.line((x + 4, y - hh - rf, x + w - 5, y - hh - rf), fill=mix(r, (180, 200, 255, 255), .35)); d.line((x - 2, y - hh, x + w + 1, y - hh), fill=mix(r, (0, 0, 0, 255), .35))
            for k in range(3, rf, 3): d.line((x + 4 - 4 * k // rf, y - hh - rf + k, x + w - 5 + 4 * k // rf, y - hh - rf + k), fill=mix(r, (0, 0, 0, 255), .16))
            n = 2 if w < 28 else 3
            for row in range(1 if hh < 19 else 2):
                for k in range(n):
                    wx = x + 4 + k * ((w - 10) // max(1, n - 1)) - (k == n - 1); wy = y - hh + 4 + row * 9
                    if on: d.rectangle((wx, wy, wx + 4, wy + 4), fill=h('ffd777')); d.line((wx, wy, wx + 4, wy), fill=h('fff2bd')); d.point((wx + 2, wy + 4), fill=h('e59a45'))
                    else: d.rectangle((wx, wy, wx + 4, wy + 4), fill=h('262b4e'))
    save(im, 'ie6')
def hito():
    """町の人 10人 × 4コマ（12×20）"""
    W, H = 14, 21; im, d = new(W * 4, H * 10); SK, S2 = 'f6cfa4', 'c98a5c'
    P = [('5a3a2a', 'ea5b5b', '3a4a7a', 0), ('2c2430', '5ab0e0', 'e8e0d0', 0), ('8a5a34', 'f7b53c', '6a4a7a', 1), ('d8d4dc', '7cc27a', '4a4a5a', 0), ('3a2a24', 'f2f2f2', '2a3a5a', 2), ('6a3a24', 'f08ab0', 'f08ab0', 1), ('2a2028', '9a7ae0', '3a3a4a', 0), ('c8743a', '4ac0a8', '7a5a3a', 1), ('4a3a34', 'ffd76a', '3a6a9a', 3), ('1e1a24', 'e8784a', '4a3a2a', 0)]
    for i, (hr, tp, bt, k) in enumerate(P):
        for f in range(4):
            x, y = f * W, i * H; b = f % 2; g = H - 1
            def r(a, c, w, hh, col): d.rectangle((x + a, y + c, x + a + w - 1, y + c + hh - 1), fill=h(col))
            L = [(4, 7), (5, 6), (6, 5), (5, 6)][f]
            r(L[0], g - 5, 2, 5, bt); r(L[1] + 1, g - 5, 2, 5, bt); r(L[0], g - 1, 3, 1, '1e1a24'); r(L[1] + 1, g - 1, 3, 1, '1e1a24')
            o = -b; r(4, 10 + o, 6, 6, tp); r(4, 10 + o, 1, 6, 'ffffff') if 0 else None; r(3 + (f == 0) * 1, 11 + o, 1, 4, tp); r(10 - (f == 2) * 1, 11 + o, 1, 4, tp); r(3 + (f == 0), 14 + o, 1, 1, SK); r(10 - (f == 2), 14 + o, 1, 1, SK)
            if k == 1: r(3, 14 + o, 8, 3, bt)
            r(3, 3 + o, 8, 7, SK); r(3, 2 + o, 8, 3, hr); r(3, 4 + o, 2, 4, hr); r(3, 9 + o, 8, 1, S2)
            if k == 1: r(2, 4 + o, 2, 7, hr)
            if k == 2: r(3, 1 + o, 8, 3, '3a5ab0'); r(9, 3 + o, 4, 1, '2a3a80')
            if k == 3: r(4, 0 + o, 6, 3, 'ea5b5b'); r(6, -0 + o, 2, 1, 'ffffff')
            r(7, 6 + o, 1, 2, '2a1a1a'); r(10, 6 + o, 1, 2, '2a1a1a'); r(8, 8 + o, 2, 1, 'd8604a')
    save(im, 'hito')
def logo():
    m = Image.open(pathlib.Path(__file__).parent / 'bouken_logo.png').convert('L'); w, hh = m.size; P = 5; im, d = new(w + P * 2 + 22, hh + P * 2 + 4); px = im.load(); q = m.load(); on = [(x, y) for y in range(hh) for x in range(w) if q[x, y] < 128]; s = set(on)
    for x, y in on:
        for a in range(-3, 4):
            for b in range(-3, 8):
                if a * a + min(0, b) ** 2 + max(0, b - 4) ** 2 <= 10: px[x + P + a, y + P + b] = h('1b1230')
    for x, y in on:
        for b in range(1, 4):
            if not any((x, y + b + k) in s for k in range(5)): px[x + P, y + P + b] = h('b8482e')
            elif (x, y + b) not in s: px[x + P, y + P + b] = h('5a2030')
    for x, y in on:
        t = y / 42 if y < 46 else (y - 49) / 62; c = mix(h('fff3c4'), h('ffb63c'), min(1, max(0, t + ((x + y) % 2) * .1))) if y >= 46 else mix(h('ffffff'), h('bfe6ff'), min(1, t + ((x + y) % 2) * .1))
        if (x, y - 1) not in s: c = h('ffffff')
        px[x + P, y + P] = c
    # 5円玉
    x, y = P + 128, P + 62
    d.ellipse((x - 3, y - 3, x + 38, y + 38), fill=h('1b1230')); d.ellipse((x, y, x + 35, y + 35), fill=h('c8701e')); d.ellipse((x, y, x + 35, y + 33), fill=h('ffc23c')); d.ellipse((x + 3, y + 3, x + 32, y + 30), fill=h('ffdf72')); d.arc((x + 4, y + 4, x + 31, y + 29), 180, 300, fill=h('fffbe0'), width=2); d.ellipse((x + 12, y + 11, x + 23, y + 22), fill=h('c8701e')); d.ellipse((x + 13, y + 13, x + 22, y + 22), fill=h('1b1230'))
    save(im.crop(im.getbbox()), 'logo'); print(im.getbbox())
def misc():
    im, d = new(44, 24); d.polygon([(1, 14), (43, 14), (37, 22), (7, 22)], fill=h('3a4478')); d.line((1, 14, 43, 14), fill=h('c8d0ee')); d.rectangle((14, 6, 28, 13), fill=h('8c94bc')); d.rectangle((17, 8, 19, 11), fill=h('ffd777')); d.rectangle((23, 8, 25, 11), fill=h('ffd777')); d.line((32, 1, 32, 13), fill=h('8c94bc')); d.rectangle((31, 0, 33, 2), fill=h('ff7a5a')); save(im, 'fune')
    im, d = new(40, 40); d.ellipse((1, 1, 38, 38), fill=h('f4e6bd')); d.ellipse((3, 2, 34, 33), fill=h('fff6d8')); [d.ellipse(b, fill=h('eedba8')) for b in ((9, 9, 15, 14), (22, 18, 30, 25), (12, 25, 17, 29), (25, 8, 28, 11))]; save(im, 'tsuki')
    R = random.Random(4); im, d = new(30 * 3, 34)
    for i in range(3):
        x = i * 30; d.rectangle((x + 13, 22, x + 16, 33), fill=h('2e2a44'))
        for c, o in (('16304a', 0), ('1f4256', -2), ('2c5762', -4)):
            for _ in range(9): a, b = x + 14 + R.randint(-8, 8), 14 + o + R.randint(-7, 7); r = R.randint(3, 6 + o // 2); d.ellipse((a - r, b - r, a + r, b + r), fill=h(c))
    save(im, 'ki')
def okane():
    """お金（道に落ちている5円玉）。2コマ"""
    im, d = new(18, 9)
    d.ellipse((0, 0, 8, 8), fill=h('b8641c')); d.ellipse((0, 0, 8, 7), fill=h('ffc83e')); d.line((2, 1, 5, 1), fill=h('fff6c0')); d.rectangle((3, 3, 5, 5), fill=h('6a3410'))
    d.ellipse((11, 0, 15, 8), fill=h('b8641c')); d.rectangle((12, 1, 13, 7), fill=h('ffd85e')); d.line((12, 1, 12, 5), fill=h('fff6c0')); save(im, 'orb')
def sonchou():
    """村長 3つの顔（ふつう・うれしい・大よろこび）"""
    im, d = new(34 * 3, 40)
    for i in range(3):
        X = i * 34; o = 0 if i == 2 else 2
        def r(a, b, w, hh, c): d.rectangle((X + a, b + o, X + a + w - 1, b + o + hh - 1), fill=h(c))
        def e(a, b, c, f, col): d.ellipse((X + a, b + o, X + c, f + o), fill=h(col))
        for a in (11, 18): d.rectangle((X + a, 35, X + a + 4, 39), fill=h('3a2a3a'))
        e(5, 21, 28, 38, '2f6d6a'); r(5, 30, 24, 6, '2f6d6a'); r(15, 22, 4, 14, 'fff2d8'); r(9, 23, 2, 13, '49948c'); r(23, 23, 2, 13, '1f4f50')
        if i < 2: r(2, 25, 4, 8, '2f6d6a'); r(28, 25, 4, 8, '2f6d6a'); r(2, 32, 4, 3, 'f3c69a'); r(28, 32, 4, 3, 'f3c69a')
        else: r(1, 13, 4, 12, '2f6d6a'); r(29, 13, 4, 12, '2f6d6a'); r(1, 10, 4, 4, 'f3c69a'); r(29, 10, 4, 4, 'f3c69a')
        e(5, 5, 28, 25, 'f3c69a'); e(3, 12, 7, 18, 'e0a878'); e(26, 12, 30, 18, 'e0a878')
        e(4, 15, 29, 32, 'ffffff'); e(9, 8, 24, 19, 'f3c69a'); r(6, 24, 22, 2, 'e4e2ee'); d.polygon([(X + 9, 28 + o), (X + 24, 28 + o), (X + 17, 35 + o)], fill=h('f4f2fa'))
        e(9, -1, 24, 12, 'e8bc5c'); e(11, 0, 19, 6, 'f6d684'); r(9, 4, 16, 3, 'c8463c'); r(2, 7, 30, 2, 'f0c868'); r(1, 8, 32, 1, 'a8742c')
        r(9, 10, 5, 2, 'ffffff'); r(20, 10, 5, 2, 'ffffff')
        if i == 0: r(11, 13, 2, 3, '2a1a2a'); r(21, 13, 2, 3, '2a1a2a'); r(14, 21, 6, 1, 'b05a48')
        else:
            for a in (10, 20): r(a, 14, 1, 1, '2a1a2a'); r(a + 1, 13, 2, 1, '2a1a2a'); r(a + 3, 14, 1, 1, '2a1a2a')
            r(13, 20, 8, 1, '8a3030'); r(14, 21, 6, 2 + i, 'c2453c')
        r(15, 15, 4, 3, 'e09a70'); r(8, 17, 3, 2, 'f0947c'); r(23, 17, 3, 2, 'f0947c')
    save(im, 'sonchou')
def blob(d, R, x, y, rx, ry, cols, n=12, s=5):
    for c, o in cols:
        for _ in range(n): a, b = x + R.randint(-rx, rx), y + o + R.randint(-ry, ry); q = R.randint(max(2, s - 2), s + o // 2 + 1) if s + o // 2 + 1 > s - 2 else 2; d.ellipse((a - q, b - q, a + q, b + q), fill=h(c))
def mono():
    """お店で買って置く物。明るい昼の色でかく（夜の色は game がかける）"""
    R = random.Random(9); D = lambda c, v=.25: mix(h(c), h('1a1030'), v); Lt = lambda c, v=.35: mix(h(c), h('ffffff'), v)
    # 花だん
    im, d = new(36, 16); d.rectangle((0, 9, 35, 15), fill=h('b87850')); d.rectangle((0, 9, 35, 10), fill=h('e0a878'))
    for a in range(0, 34, 8): d.line((a, 11, a, 15), fill=h('8a5236'))
    for i in range(6):
        a = 2 + i * 6; c = ['f0566a', 'ffd23e', 'ffffff', 'b58af0', 'ff9a4a', 'f58ac0'][i]; b = 3 + i % 2 * 2; d.line((a + 1, b, a + 1, 9), fill=h('4a9a50')); d.rectangle((a - 1, b - 1, a + 3, b + 1), fill=h(c)); d.rectangle((a, b - 2, a + 2, b + 2), fill=h(c)); d.point((a + 1, b), fill=h('fff2a0'))
    save(im, 'm_hana')
    # 鳥居
    im, d = new(66, 64); d.polygon([(0, 2), (5, 5), (60, 5), (65, 2), (63, 9), (2, 9)], fill=h('2e2430')); d.polygon([(2, 8), (63, 8), (61, 14), (4, 14)], fill=h('e2503a')); d.line((4, 9, 61, 9), fill=h('f58a66')); d.rectangle((7, 22, 58, 27), fill=h('e2503a')); d.line((7, 22, 58, 22), fill=h('f58a66')); d.rectangle((28, 13, 37, 23), fill=h('2e2430')); d.rectangle((30, 14, 35, 21), fill=h('ffd76a'))
    for x in (12, 47): d.rectangle((x, 14, x + 6, 59), fill=h('e2503a')); d.rectangle((x + 5, 14, x + 6, 59), fill=h('a8322c')); d.line((x, 14, x, 59), fill=h('f58a66')); d.rectangle((x - 1, 57, x + 7, 63), fill=h('2e2430'))
    save(im, 'm_torii')
    # 木・桜
    for n, w, hh, tr, cs in (('ki', 40, 50, '7a5236', (('2f7a4a', 0), ('46a05a', -3), ('74c46c', -6))), ('sakura', 58, 56, '6a4238', (('d8789a', 0), ('f5a6c0', -3), ('ffd3e0', -7)))):
        im, d = new(w, hh); m = w // 2; d.rectangle((m - 3, hh - 24, m + 2, hh - 1), fill=h(tr)); d.rectangle((m + 1, hh - 24, m + 2, hh - 1), fill=D(tr)); d.line((m - 2, hh - 20, m - 9, hh - 30), fill=h(tr), width=2); d.line((m + 1, hh - 22, m + 10, hh - 32), fill=h(tr), width=2)
        blob(d, R, m, 23, w // 2 - 11, 8, cs, 16, 8); save(im, 'm_' + n)
    # ベンチ
    im, d = new(30, 16); [d.rectangle((0, y, 29, y + 2), fill=h('c98a52')) for y in (0, 4, 9)]; [d.line((0, y, 29, y), fill=h('eab882')) for y in (0, 4, 9)]; [d.rectangle((x, 3, x + 2, 15), fill=h('4a4a62')) for x in (3, 24)]; save(im, 'm_bench')
    # 街灯
    im, d = new(16, 46); d.rectangle((7, 12, 8, 45), fill=h('3a4a62')); d.rectangle((5, 42, 10, 45), fill=h('2a364a')); d.rectangle((3, 3, 12, 12), fill=h('ffe9a0')); d.rectangle((5, 5, 8, 9), fill=h('fffbe0')); d.polygon([(1, 3), (14, 3), (10, 0), (5, 0)], fill=h('3a4a62')); d.rectangle((3, 12, 12, 13), fill=h('3a4a62')); save(im, 'm_akari')
    # ポスト
    im, d = new(16, 26); d.rectangle((2, 4, 13, 22), fill=h('e0463c')); d.ellipse((1, 0, 14, 9), fill=h('f0645a')); d.rectangle((0, 5, 15, 7), fill=h('c0322e')); d.rectangle((4, 10, 11, 12), fill=h('3a1a20')); d.rectangle((5, 15, 10, 19), fill=h('fff2e0')); d.rectangle((12, 8, 13, 22), fill=h('a82a2c')); d.rectangle((1, 22, 14, 25), fill=h('7a2028')); save(im, 'm_post')
    # 家 3色
    for n, wl, rf in (('ie1', 'fbe6c4', 'e2604a'), ('ie2', 'e4f0f4', '3f78b8'), ('ie3', 'ffe0d0', '4a9a78')):
        im, d = new(48, 46); d.rectangle((5, 20, 42, 45), fill=h(wl)); d.rectangle((38, 20, 42, 45), fill=D(wl, .2)); d.polygon([(0, 21), (9, 5), (38, 5), (47, 21)], fill=h(rf)); d.line((9, 5, 38, 5), fill=Lt(rf)); d.rectangle((0, 20, 47, 21), fill=D(rf, .4))
        for k in range(9, 20, 4): q = (k - 5) * 9 // 16; d.line((9 - q, k, 38 + q, k), fill=D(rf, .16))
        d.rectangle((32, 0, 36, 9), fill=h('a86a5a')); d.rectangle((31, 0, 37, 1), fill=h('d09a86')); d.rectangle((9, 26, 21, 36), fill=h('8a5a40')); d.rectangle((10, 27, 20, 35), fill=h('ffe08a')); d.line((15, 27, 15, 35), fill=h('8a5a40')); d.line((10, 31, 20, 31), fill=h('8a5a40')); d.rectangle((27, 28, 35, 45), fill=h('9a5a3a')); d.rectangle((28, 29, 34, 45), fill=h('c07a4c')); d.point((33, 38), fill=h('ffe08a')); save(im, 'm_' + n)
    # ちょうちん
    im, d = new(64, 40); [d.rectangle((x, 2, x + 2, 39), fill=h('8a5a3c')) for x in (0, 61)]
    for x in range(3, 61): d.point((x, 4 + round(5 * math.sin((x - 3) / 58 * math.pi))), fill=h('4a3030'))
    for i in range(5):
        x = 6 + i * 11; y = 7 + round(4 * math.sin((x + 2) / 58 * math.pi)); c = ['f0503e', 'ffb43c', 'f0503e', 'ffb43c', 'f0503e'][i]; d.ellipse((x, y, x + 8, y + 11), fill=h(c)); d.rectangle((x + 2, y + 3, x + 3, y + 8), fill=Lt(c, .55)); d.rectangle((x + 2, y - 1, x + 6, y), fill=h('3a2028')); d.rectangle((x + 2, y + 11, x + 6, y + 12), fill=h('3a2028'))
    save(im, 'm_chochin')
    # 噴水
    im, d = new(58, 44); d.ellipse((0, 28, 57, 42), fill=h('8f96b8')); d.rectangle((0, 34, 57, 40), fill=h('8f96b8')); d.ellipse((0, 27, 57, 39), fill=h('ccd2e8')); d.ellipse((4, 29, 53, 37), fill=h('58b4e0')); d.rectangle((26, 14, 31, 33), fill=h('a8aec8')); d.ellipse((17, 12, 40, 19), fill=h('ccd2e8')); d.ellipse((20, 13, 37, 17), fill=h('7cc8ec'))
    for s in (-1, 1):
        for k in range(18): a = 28 + s * k * .95; b = 4 + (k - 5) ** 2 * .17; d.rectangle((a, b, a + 1, b + 2), fill=h('bfeafa' if k % 3 else 'ffffff'))
    d.rectangle((27, 1, 30, 13), fill=h('e8faff')); d.rectangle((0, 40, 57, 43), fill=h('6c7296')); save(im, 'm_funsui')
    # 雪だるま・かまくら・温泉
    im, d = new(28, 36); d.ellipse((2, 15, 25, 35), fill=h('c4d4ee')); d.ellipse((2, 14, 23, 33), fill=h('ffffff')); d.ellipse((5, 4, 21, 20), fill=h('ffffff')); d.rectangle((8, 0, 18, 6), fill=h('3f6ab8')); d.rectangle((6, 6, 20, 7), fill=h('2a4a8a')); d.rectangle((9, 10, 10, 12), fill=h('2a2038')); d.rectangle((15, 10, 16, 12), fill=h('2a2038')); d.rectangle((12, 13, 16, 14), fill=h('ff8a3a')); d.rectangle((5, 18, 21, 20), fill=h('e2504a')); d.rectangle((17, 20, 20, 26), fill=h('e2504a')); d.point((12, 24), fill=h('2a2038')); d.point((12, 28), fill=h('2a2038')); save(im, 'm_yuki')
    im, d = new(62, 42); d.pieslice((0, 0, 61, 82), 180, 360, fill=h('d4e2f6')); d.pieslice((0, 0, 54, 80), 180, 360, fill=h('ffffff')); d.pieslice((18, 14, 42, 68), 180, 360, fill=h('8aa0cc')); d.pieslice((20, 16, 40, 66), 180, 360, fill=h('ffcf6a')); d.rectangle((26, 30, 34, 41), fill=h('b0603c')); d.ellipse((27, 24, 33, 31), fill=h('ffe9a0')); save(im, 'm_kamakura')
    im, d = new(92, 58); d.rectangle((6, 26, 60, 57), fill=h('c8925c')); [d.line((x, 26, x, 57), fill=h('a8703e')) for x in range(6, 61, 6)]; d.polygon([(0, 27), (12, 10), (54, 10), (66, 27)], fill=h('4a5a7c')); d.line((12, 10, 54, 10), fill=h('a0b0d0')); d.rectangle((0, 26, 66, 28), fill=h('2c3858')); d.rectangle((20, 34, 46, 57), fill=h('6a3a2a')); d.rectangle((20, 34, 46, 46), fill=h('2f62b0')); [d.line((x, 34, x, 46), fill=h('1f4688')) for x in (29, 37)]; d.arc((29, 36, 37, 43), 20, 160, fill=h('ffffff')); [d.line((x, 35, x, 39), fill=h('ffffff')) for x in (31, 33, 35)]
    d.ellipse((58, 44, 91, 57), fill=h('8a8ea8')); d.ellipse((61, 46, 88, 54), fill=h('8fe0e0')); [d.rectangle((x, y, x + 2, y + 5), fill=h('ffffffb0')) for x, y in ((67, 36), (74, 30), (80, 37), (70, 24))]; d.rectangle((10, 34, 16, 42), fill=h('ffe08a')); d.rectangle((50, 34, 56, 42), fill=h('ffe08a')); save(im, 'm_onsen')
    # 石どうろう・五重の塔
    im, d = new(22, 34); d.rectangle((3, 30, 18, 33), fill=h('7c8098')); d.rectangle((8, 19, 13, 30), fill=h('9a9eb4')); d.rectangle((4, 17, 17, 19), fill=h('b4b8cc')); d.rectangle((6, 9, 15, 17), fill=h('9a9eb4')); d.rectangle((8, 11, 13, 15), fill=h('ffd76a')); d.polygon([(0, 9), (5, 4), (16, 4), (21, 9)], fill=h('8a8ea6')); d.line((5, 4, 16, 4), fill=h('d4d8e8')); d.rectangle((9, 0, 12, 4), fill=h('b4b8cc')); save(im, 'm_toro')
    im, d = new(76, 132); d.rectangle((37, 0, 39, 20), fill=h('d8a83c')); [d.rectangle((34, y, 42, y + 1), fill=h('ffd45c')) for y in (4, 8, 12)]
    for i in range(5):
        w = 36 + i * 9; y = 16 + i * 23; x = (76 - w) // 2; b = w - 18; d.rectangle((38 - b // 2, y + 7, 37 + b // 2, y + 23), fill=h('fff0dc')); [d.rectangle((38 - b // 2 + k * (b - 3) // 3, y + 7, 40 - b // 2 + k * (b - 3) // 3, y + 23), fill=h('d2453a')) for k in range(4)]; d.rectangle((35, y + 10, 41, y + 17), fill=h('ffe08a')); d.polygon([(x, y + 8), (x + 7, y), (x + w - 8, y), (x + w - 1, y + 8)], fill=h('3f5a6e')); d.line((x + 7, y, x + w - 8, y), fill=h('9ab8c8')); d.rectangle((x, y + 8, x + w - 1, y + 9), fill=h('8e2e2e')); d.point((x, y + 7), fill=h('9ab8c8')); d.point((x + w - 1, y + 7), fill=h('9ab8c8'))
    save(im, 'm_tou')
    # ヤシ・海の家・灯台
    im, d = new(48, 62)
    for k in range(44): x = 22 + round(5 * math.sin(k / 44 * 1.6)); d.rectangle((x, 61 - k, x + 4, 61 - k), fill=h('b07a48') if k % 5 else h('7a4e2e')); d.point((x + 4, 61 - k), fill=h('8a5a34'))
    for a, c in ((-2.9, '2f8a56'), (-.25, '2f8a56'), (-2.45, '45aa64'), (-.7, '45aa64'), (-1.9, '6cc878'), (-1.2, '6cc878')):
        for k in range(22): x = 29 + math.cos(a) * k; y = 17 + math.sin(a) * k * .8 + k * k * .03; d.rectangle((x - 1, y, x + 1, y + 3 - k // 9), fill=h(c))
    d.ellipse((25, 17, 29, 21), fill=h('8a5230')); d.ellipse((30, 18, 34, 22), fill=h('8a5230')); save(im, 'm_yashi')
    im, d = new(92, 54); d.rectangle((6, 18, 86, 50), fill=h('f4d9a4')); [d.line((x, 18, x, 50), fill=h('d8b478')) for x in range(6, 87, 8)]; d.polygon([(0, 19), (8, 5), (84, 5), (92, 19)], fill=h('d8a850')); [d.line((8 - (y - 5) // 2, y, 84 + (y - 5) // 2, y), fill=h('b88838')) for y in range(8, 19, 3)]; d.rectangle((12, 24, 56, 38), fill=h('6a4432')); d.rectangle((13, 25, 55, 37), fill=h('ffe08a')); d.rectangle((10, 38, 58, 41), fill=h('c07a44')); [d.rectangle((x, 26, x + 6, 32), fill=h(c)) for x, c in ((16, 'f0566a'), (25, '4ab0d8'), (34, 'ffffff'), (43, '6cc878'))]; d.rectangle((64, 26, 78, 50), fill=h('3f9ac0')); [d.line((x, 26, x, 44), fill=h('ffffff')) for x in (67, 71, 75)]; [d.rectangle((x, 50, x + 3, 53), fill=h('8a5a34')) for x in (8, 44, 82)]; save(im, 'm_umi')
    im, d = new(48, 132)
    for y in range(34, 124): w = 10 + (y - 34) * 9 // 90; c = 'f2f4fa' if (y - 34) // 15 % 2 == 0 else 'e2504a'; d.line((24 - w, y, 23 + w, y), fill=h(c)); d.line((18 + w, y, 23 + w, y), fill=D(c, .2))
    d.rectangle((2, 124, 45, 131), fill=h('8a8ea8')); d.rectangle((2, 124, 45, 125), fill=h('c8ccdc')); d.rectangle((11, 30, 36, 34), fill=h('3a4a6a')); d.rectangle((15, 15, 32, 30), fill=h('ffe9a0')); d.rectangle((20, 17, 27, 28), fill=h('fffbe6')); d.rectangle((15, 15, 16, 30), fill=h('3a4a6a')); d.rectangle((31, 15, 32, 30), fill=h('3a4a6a')); d.polygon([(11, 15), (24, 3), (36, 15)], fill=h('e2504a')); d.rectangle((23, 0, 24, 4), fill=h('3a4a6a')); d.rectangle((20, 108, 28, 123), fill=h('4a5a8a')); d.rectangle((21, 70, 26, 77), fill=h('4a5a8a')); save(im, 'm_toudai')
if __name__ == '__main__': ie(); hito(); logo(); misc(); okane(); sonchou(); mono()
