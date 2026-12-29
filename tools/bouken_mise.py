#!/usr/bin/env python3
"""町おこし大冒険：お店で買う物（2つ目の束）。明るい昼の色でかく。夜の色と明かりは oka.js / game.js がかける。
  python3 tools/bouken_mise.py   # games/bouken/img/m_*.webp と、atlas.json の mono（明るい面 lit・明かりの高さ hi）
動く物は横にコマをならべる（コマの数は mati.js の f）。
"""
import json, math, random
from PIL import Image
from bouken_art import new, save, h, mix, OUT
D = lambda c, v=.25: mix(h(c), h('1a1030'), v)
L = lambda c, v=.35: mix(h(c), h('ffffff'), v)
LIT = {}
WIN = 'ffe08a'
def fin(im, n, lit=(), hi=None):
    save(im, 'm_' + n)
    if lit or hi: LIT[n] = dict(lit=[list(map(int, q)) for q in lit], hi=hi if hi is not None else -im.height // 2)
def R(d, x, y, w, hh, c):
    if w > 0 and hh > 0: d.rectangle((x, y, x + w - 1, y + hh - 1), fill=c if isinstance(c, tuple) else h(c))
def win(d, x, y, w, hh, fr='6a4432', n=2):
    R(d, x, y, w, hh, fr); R(d, x + 1, y + 1, w - 2, hh - 2, WIN); R(d, x + 1, y + 1, w - 2, 2, 'fff2bd')
    for k in range(1, n): R(d, x + k * w // n, y + 1, 1, hh - 2, fr)
def aw(d, x, y, w, a, b, hh=9):
    """しま模様の日よけ"""
    for i in range(0, w, 8):
        c = a if i // 8 % 2 == 0 else b; q = min(8, w - i); R(d, x + i, y, q, hh, c); R(d, x + i + 1, y + hh, q - 2, 2, c); R(d, x + i, y + hh - 2, q, 1, D(c, .16))
    R(d, x, y, w, 1, L(a, .5))
def kawara(d, x, y, w, hh, c, up=1):
    """かわら屋根"""
    for k in range(hh): e = round((hh - k) * .8); R(d, x + e, y + k, w - 2 * e, 1, D(c, .18) if k % 3 == 2 else c)
    for a in range(x + hh, x + w - hh + 2, 5): d.line((a, y + 2, a + (a - x - w / 2) * .12, y + hh - 2), fill=D(c, .22))
    R(d, x + round(hh * .8), y, w - 2 * round(hh * .8), 2, L(c)); R(d, x, y + hh, w, 2, D(c, .45))
    if up: R(d, x - 1, y + hh - 2, 3, 2, L(c, .2)); R(d, x + w - 2, y + hh - 2, 3, 2, L(c, .2))
def mise(n, w, hh, wl, rf, st, a, b, icon, goods, fl=1, sg='fff6e2'):
    """通りの店：壁・屋根(st)・看板の絵・日よけ・明るい窓・戸"""
    im, d = new(w, hh); x0, x1 = 4, w - 5; top = {'flat': 5, 'kawara': 15, 'gable': 17}[st]; bw = x1 - x0 + 1; lit = []
    R(d, x0, top, bw, hh - top, wl); R(d, x1 - 3, top, 4, hh - top, D(wl, .18)); R(d, x0, top, 1, hh - top, L(wl))
    if st == 'flat': R(d, 1, 0, w - 2, 5, rf); R(d, 1, 0, w - 2, 1, L(rf)); R(d, 2, 5, w - 4, 2, D(rf, .4))
    elif st == 'kawara': kawara(d, 1, 0, w - 2, 14, rf)
    else:
        for k in range(17): e = round((17 - k) * .55); R(d, e, k, w - 2 * e, 1, D(rf, .16) if k % 4 == 3 else rf)
        R(d, 9, 0, w - 18, 1, L(rf)); R(d, 0, 17, w, 2, D(rf, .4))
    ay = hh - 34; sy = max(top + 3, ay - 16)
    if fl > 1:
        for q in range(3): win(d, x0 + 5 + q * (bw - 20) // 2, top + 5, 10, 11, D(wl, .5), 2); lit.append((x0 + 6 + q * (bw - 20) // 2, top + 6 - hh, 8, 9))
    sw = 26; sx = w // 2 - sw // 2; R(d, sx, sy, sw, 14, D(rf, .35)); R(d, sx + 1, sy + 1, sw - 2, 12, sg); icon(d, w // 2, sy + 7)
    aw(d, 1, ay, w - 2, a, b); dw = 14; ww = bw - dw - 12
    win(d, x0 + 4, hh - 21, ww, 14, '6a4432', 1); goods(d, x0 + 6, hh - 9, ww - 4); R(d, x0 + 2, hh - 7, ww + 4, 2, 'c07a44'); R(d, x0 + 4, hh - 5, ww, 5, D(wl, .3))
    dx = x1 - dw - 2; R(d, dx, hh - 22, dw, 22, '7a4a32'); R(d, dx + 1, hh - 21, dw - 2, 21, 'a8683e'); R(d, dx + 3, hh - 19, dw - 6, 9, WIN); R(d, dx + dw - 4, hh - 8, 2, 2, 'ffe9a0')
    lit += [(x0 + 5, -20, ww - 2, 12), (dx + 3, -19, dw - 6, 9)]; fin(im, n, lit, -16)
def row(cs, s=5, f=None):
    def g(d, x, y, w):
        for i in range(w // (s + 1)):
            c = cs[i % len(cs)]
            if f: f(d, x + i * (s + 1), y, c)
            else: R(d, x + i * (s + 1), y - 3, s, 4, c); R(d, x + i * (s + 1) + 1, y - 4, s - 2, 1, L(c))
    return g
def omise():
    def pan(d, x, y): d.ellipse((x - 8, y - 4, x + 8, y + 4), fill=h('c87a34')); d.ellipse((x - 8, y - 5, x + 8, y + 2), fill=h('eaa85c')); [d.line((x - 4 + k, y - 4, x - 6 + k, y), fill=h('a85c24')) for k in (0, 5, 10)]
    mise('pan', 78, 72, 'fbe6c4', 'c8643c', 'gable', 'e2604a', 'fff4e0', pan, row(['e0a050', 'c87a34', 'f0c070'], 6))
    def hana(d, x, y):
        for a in range(6): q = a / 6 * 6.283; R(d, round(x + math.cos(q) * 4) - 1, round(y + math.sin(q) * 4) - 1, 3, 3, 'f0668a')
        R(d, x - 1, y - 1, 3, 3, 'ffd23e')
    def fl(d, x, y, c): R(d, x + 2, y - 2, 1, 3, '4a9a50'); R(d, x + 1, y - 5, 3, 3, c); R(d, x, y - 4, 5, 1, c); R(d, x + 2, y - 4, 1, 1, 'fff2a0')
    mise('hanaya', 74, 60, 'e4f2e4', '4a9a78', 'flat', '58b07a', 'fff6e8', hana, row(['f0566a', 'ffd23e', 'ffffff', 'b58af0'], 5, fl))
    def cup(d, x, y): R(d, x - 5, y - 2, 9, 6, '7a4a32'); R(d, x + 4, y - 1, 3, 3, '7a4a32'); R(d, x + 4, y, 2, 1, 'fff6e2'); R(d, x - 3, y - 5, 1, 2, 'b0a090'); R(d, x + 1, y - 6, 1, 3, 'b0a090')
    mise('kissa', 78, 76, 'c98a62', '6a3f34', 'flat', '3f6a5c', 'f4ead2', cup, row(['7a4a32', 'fff4e0', '7a4a32'], 6), 2)
    def dango(d, x, y): R(d, x - 9, y, 19, 1, 'a8743c'); [d.ellipse((x - 7 + k * 5, y - 3, x - 2 + k * 5, y + 2), fill=h(c)) for k, c in enumerate(('f58ab0', 'fffaf0', '8ac46a'))]
    mise('dango', 78, 69, 'f2dcb4', '4a5a7c', 'kawara', 'd2453a', 'fff4e4', dango, row(['f58ab0', 'ffffff', '8ac46a'], 5))
    def men(d, x, y): R(d, x - 7, y, 15, 2, 'e2503a'); R(d, x - 6, y + 2, 13, 2, 'c0382c'); R(d, x - 4, y + 4, 9, 1, 'c0382c'); R(d, x - 5, y - 2, 11, 2, 'ffd76a'); R(d, x + 2, y - 6, 1, 5, '8a5a34'); R(d, x + 5, y - 6, 1, 5, '8a5a34')
    mise('ramen', 76, 69, 'e8b078', '8e2e2e', 'kawara', 'd2342c', 'd2342c', men, row(['fff4e0', 'e2503a'], 7))
    def soba(d, x, y): R(d, x - 7, y - 3, 15, 7, '7a4a32'); R(d, x - 6, y - 2, 13, 5, 'd8c4a0'); [R(d, x - 5 + k * 3, y - 2, 1, 5, '9a8260') for k in range(5)]
    mise('soba', 84, 70, 'dcc49a', '5a4a44', 'kawara', '2f4f86', '2f4f86', soba, row(['8a5a34', 'd8c4a0'], 7))
    def kori(d, x, y): d.polygon([(x - 5, y + 1), (x, y - 6), (x + 5, y + 1)], fill=h('58b4e8')); R(d, x - 5, y + 1, 11, 3, 'ffffff'); R(d, x - 3, y + 4, 7, 2, '9ad0e8')
    mise('kori', 72, 60, 'e8f6fa', '3f9ac0', 'flat', '3f8ed8', 'ffffff', kori, row(['f0566a', '6cc878', 'ffd23e', '58b4e8'], 5))
    # 銭湯
    im, d = new(108, 92); R(d, 86, 0, 10, 60, 'b0a8a8'); R(d, 93, 0, 3, 60, '8a8288'); R(d, 85, 0, 12, 3, 'c8504a'); R(d, 86, 14, 10, 3, 'c8504a'); R(d, 6, 46, 96, 46, 'f0e2c8'); R(d, 98, 46, 4, 46, D('f0e2c8', .2)); kawara(d, 1, 32, 106, 14, '4a5a7c'); kawara(d, 24, 14, 60, 18, '4a5a7c'); d.polygon([(38, 32), (54, 20), (70, 32)], fill=h('f0e2c8')); d.arc((48, 24, 60, 32), 20, 160, fill=h('e2503a'), width=2)
    R(d, 34, 56, 40, 36, '6a3a2a'); R(d, 36, 58, 36, 34, WIN); R(d, 36, 58, 17, 15, '2f62b0'); R(d, 55, 58, 17, 15, 'd2453a'); [(d.arc((c - 5, 62, c + 5, 71), 0, 180, fill=h('ffffff')), [R(d, c + o, 60 + abs(o) // 3, 1, 7 - abs(o) // 2, 'ffffff') for o in (-3, 0, 3)]) for c in (44, 63)]; R(d, 52, 58, 3, 34, '6a3a2a'); win(d, 11, 60, 18, 14, '6a4432', 3); win(d, 79, 60, 18, 14, '6a4432', 3); R(d, 6, 84, 28, 8, 'b8a088'); R(d, 74, 84, 28, 8, 'b8a088')
    fin(im, 'sento', [(12, -31, 16, 12), (80, -31, 16, 12), (36, -19, 16, 19), (55, -19, 17, 19)], -24)
    # 映画館
    im, d = new(110, 96); R(d, 4, 18, 102, 78, '6a4a7a'); R(d, 100, 18, 6, 78, D('6a4a7a')); R(d, 2, 14, 106, 5, 'f0c060'); R(d, 2, 14, 106, 1, 'fff0c0'); d.polygon([(34, 14), (42, 3), (68, 3), (76, 14)], fill=h('f0c060')); d.polygon([(38, 13), (44, 5), (66, 5), (72, 13)], fill=h('8e2e4a')); d.polygon([(52, 6), (52, 12), (60, 9)], fill=h('ffe9a0'))
    for i, (a, b) in enumerate((('2a4a8a', 'f7b53c'), ('d2503a', 'ffe9c0'), ('2f7a6a', 'f58ab0'))): x = 10 + i * 31; R(d, x, 24, 28, 24, 'fff6e2'); R(d, x + 1, 25, 26, 22, a); d.ellipse((x + 8, 28, x + 19, 39), fill=h(b)); R(d, x + 4, 41, 20, 3, L(a, .5))
    R(d, 0, 52, 110, 9, 'f0c060'); [R(d, 3 + k * 7, 55, 3, 3, 'fffbe0' if k % 2 else 'e2503a') for k in range(15)]; R(d, 10, 66, 24, 30, WIN); R(d, 76, 66, 24, 30, WIN); R(d, 21, 66, 2, 30, '4a3050'); R(d, 87, 66, 2, 30, '4a3050'); R(d, 42, 68, 26, 28, '8e2e4a'); R(d, 44, 70, 22, 12, WIN); R(d, 40, 82, 30, 4, 'f0c060')
    fin(im, 'eiga', [(10, -30, 24, 30), (76, -30, 24, 30), (0, -44, 110, 9), (10, -72, 90, 24)], -36)
    # 時計台
    im, d = new(44, 118); R(d, 8, 34, 28, 84, 'e8dcc8'); R(d, 31, 34, 5, 84, D('e8dcc8', .2)); R(d, 4, 104, 36, 14, 'c8b498'); R(d, 4, 104, 36, 2, 'fff6e2'); R(d, 5, 32, 34, 4, 'b8734a'); R(d, 5, 62, 34, 3, 'b8734a')
    for k in range(26): e = round(k * .62); R(d, 22 - e - 1, 6 + k, 2 * e + 2, 1, D('4a8a7a', .16) if k % 5 == 4 else '4a8a7a')
    R(d, 21, 0, 2, 8, 'ffd76a'); d.ellipse((11, 38, 32, 59), fill=h('6a4a3a')); d.ellipse((13, 40, 30, 57), fill=h('fffbe8')); R(d, 21, 42, 2, 7, '3a2a3a'); R(d, 21, 48, 6, 2, '3a2a3a'); [R(d, a, b, 1, 1, '3a2a3a') for a, b in ((21, 41), (21, 55), (14, 48), (28, 48))]; win(d, 17, 72, 10, 16, '6a4432'); R(d, 16, 100, 12, 18, '7a4a32'); R(d, 17, 102, 10, 16, 'a8683e'); fin(im, 'tokei', [(13, -78, 18, 18), (18, -45, 8, 14)], -68)
def machi1():
    # ねこ（2コマ）
    im, d = new(44, 18)
    for f in range(2):
        x = f * 22; R(d, x + 5, 7, 11, 11, 'f2a24a'); d.ellipse((x + 4, 5, x + 16, 17), fill=h('f2a24a')); d.ellipse((x + 9, 1, x + 19, 10), fill=h('f2a24a')); d.polygon([(x + 10, 3), (x + 10, -1), (x + 13, 2)], fill=h('f2a24a')); d.polygon([(x + 15, 2), (x + 18, -1), (x + 18, 4)], fill=h('f2a24a')); R(d, x + 11, 13, 5, 5, 'fff4e0'); R(d, x + 12, 5, 1, 2 - f, '2a1a2a'); R(d, x + 16, 5, 1, 2 - f, '2a1a2a'); R(d, x + 14, 7, 1, 1, 'd8604a'); [R(d, x + 5 + k * 3, 6, 1, 3, 'c8742a') for k in range(2)]
        for k in range(8): R(d, x + 4 - (k > 5) - f * (k > 3), 15 - k, 2, 2, 'd88432')
    fin(im, 'neko')
    # バス停・電話ボックス・ブランコ
    im, d = new(34, 38); R(d, 5, 4, 2, 34, '6a7288'); d.ellipse((0, 0, 12, 12), fill=h('e2503a')); d.ellipse((2, 2, 10, 10), fill=h('ffffff')); R(d, 3, 5, 7, 3, '3f6ab8'); R(d, 1, 14, 11, 9, 'fff6e2'); [R(d, 3, 16 + k * 2, 7, 1, '8a92a8') for k in range(3)]; R(d, 14, 26, 20, 3, 'c98a52'); R(d, 14, 26, 20, 1, 'eab882'); R(d, 14, 20, 20, 2, 'c98a52'); [R(d, a, 20, 2, 18, '4a4a62') for a in (16, 30)]; fin(im, 'basu')
    im, d = new(24, 50); R(d, 1, 3, 22, 47, 'd2342c'); R(d, 1, 0, 22, 5, 'e8564a'); R(d, 20, 3, 3, 47, 'a8242a'); R(d, 4, 7, 14, 3, 'fff6e2'); R(d, 4, 12, 14, 32, 'ffe9a8'); [R(d, 4, 12 + k * 8, 14, 1, 'd2342c') for k in range(1, 4)]; [R(d, a, 12, 1, 32, 'd2342c') for a in (8, 13)]; R(d, 14, 24, 4, 8, '3a3a4a'); fin(im, 'denwa', [(4, -38, 14, 32), (4, -43, 14, 3)], -28)
    im, d = new(58 * 4, 46)
    for f in range(4):
        x = f * 58; q = [-.34, 0, .34, 0][f]
        for a, b in ((8, 2), (50, 56)): d.line((x + a, 2, x + b, 45), fill=h('e2604a'), width=2)
        d.line((x + 8, 2, x + (14), 45), fill=h('c04838'), width=2); d.line((x + 50, 2, x + 44, 45), fill=h('c04838'), width=2); R(d, x + 6, 0, 46, 3, '4a90c8'); R(d, x + 6, 0, 46, 1, '9ad0f0')
        for k, s in ((21, 1), (37, .55)):
            ex = x + k + math.sin(q * s) * 32; ey = 2 + math.cos(q) * 32; [d.line((x + k + o, 3, ex + o, ey), fill=h('b8bcc8')) for o in (-3, 3)]; R(d, round(ex) - 5, round(ey), 11, 2, 'f7b53c')
    fin(im, 'buranko')
def machi2():
    # 大きなツリー（2コマ：明かりがまたたく）
    im, d = new(64 * 2, 86)
    for f in range(2):
        x = f * 64; R(d, x + 28, 74, 8, 12, '7a5236'); rr = random.Random(5)
        for k, (y, w, hh) in enumerate(((52, 58, 24), (34, 46, 24), (18, 34, 22), (6, 20, 18))):
            for j in range(hh): e = round(w / 2 * (j + 2) / hh); R(d, x + 32 - e, y + j, 2 * e, 1, '2f7a4a' if j < hh - 4 else '246040'); R(d, x + 32 - e, y + j, max(1, e // 3), 1, '4a9a5c')
            for a in range(-w // 2 + 3, w // 2 - 2, 4): R(d, x + 32 + a, y + hh - 3 + round(math.sin(a) * 1), 3, 3, 'f4f8ff')
        for i in range(26): b = rr.randint(14, 70); w = (b - 4) * .34; a = 32 + rr.uniform(-w, w); c = ['ffd23e', 'f0566a', '6cc8f0', 'ffffff'][i % 4]; R(d, x + round(a), b, 2, 2, c if (i + f) % 2 else D(c, .4))
        d.polygon([(x + 32, 0), (x + 34, 5), (x + 39, 5), (x + 35, 8), (x + 37, 13), (x + 32, 10), (x + 27, 13), (x + 29, 8), (x + 25, 5), (x + 30, 5)], fill=h('ffd23e'))
    fin(im, 'tree', [(10, -80, 44, 66)], -40)
    im, d = new(22, 14); d.ellipse((2, 4, 20, 14), fill=h('ffffff')); d.ellipse((1, 5, 10, 13), fill=h('ffffff')); R(d, 5, 0, 2, 6, '4a9a50'); R(d, 8, 0, 2, 6, '4a9a50'); R(d, 4, 8, 2, 2, 'd2343a'); R(d, 6, 13, 14, 1, 'c4d4ee'); fin(im, 'usagi')
    # 氷の白鳥
    im, d = new(46, 40); R(d, 4, 33, 38, 7, 'a8d0ec'); R(d, 4, 33, 38, 2, 'e8f8ff'); d.ellipse((8, 18, 38, 34), fill=h('b8e2f8')); d.polygon([(18, 24), (40, 10), (36, 28)], fill=h('d8f2ff')); d.polygon([(22, 26), (43, 17), (36, 30)], fill=h('9ccdec')); d.arc((8, 4, 20, 26), 90, 290, fill=h('d8f2ff'), width=4); d.ellipse((12, 2, 20, 9), fill=h('d8f2ff')); R(d, 19, 5, 4, 2, '8abce0'); R(d, 12, 20, 12, 2, 'ffffff'); fin(im, 'hyou', [(8, -36, 32, 30)], -20)
    # もみの木
    im, d = new(34, 52); R(d, 14, 42, 6, 10, '7a5236')
    for y, w, hh in ((26, 32, 18), (14, 26, 17), (3, 18, 16)):
        for j in range(hh): e = round(w / 2 * (j + 1) / hh); R(d, 17 - e, y + j, 2 * e, 1, '2c6a50'); R(d, 17 - e, y + j, max(1, e // 2), 1, 'f2f8ff' if j < hh * .6 else '46866a')
    fin(im, 'momi')
    # ロッジ
    im, d = new(104, 78); R(d, 12, 40, 80, 38, 'b07a4a'); [R(d, 12, y, 80, 1, '8a5a34') for y in range(44, 78, 5)]; d.polygon([(0, 46), (52, 4), (104, 46), (98, 52), (52, 14), (6, 52)], fill=h('ffffff')); d.polygon([(12, 48), (52, 15), (92, 48)], fill=h('c08a58')); d.line((6, 52, 52, 14), fill=h('7a4a34'), width=2); d.line((98, 52, 52, 14), fill=h('7a4a34'), width=2); R(d, 76, 6, 9, 22, '9a8a88'); R(d, 75, 4, 11, 4, 'ffffff'); win(d, 45, 28, 14, 13, '6a4432'); win(d, 20, 52, 20, 14, '6a4432'); win(d, 66, 52, 20, 14, '6a4432'); R(d, 45, 54, 14, 24, '7a4a32'); R(d, 47, 56, 10, 22, 'd2604a'); R(d, 0, 74, 104, 4, 'e8f0ff'); fin(im, 'lodge', [(46, -49, 12, 11), (21, -25, 18, 12), (67, -25, 18, 12)], -24)
def machi3():
    im, d = new(78, 34)
    for a in range(74): y = 18 - round(12 * math.sin(a / 73 * math.pi)); R(d, a + 2, y + 6, 1, 5, 'd2453a'); R(d, a + 2, y + 5, 1, 1, 'f58a66'); R(d, a + 2, y - 4, 1, 2, 'e2604a')
    for a in range(4, 76, 10): y = 18 - round(12 * math.sin((a - 2) / 73 * math.pi)); R(d, a, y - 6, 3, 12, 'd2453a'); R(d, a, y - 8, 3, 2, 'ffd76a')
    [R(d, a, 20, 4, 14, 'a8322c') for a in (14, 60)]; fin(im, 'hashi')
    # こいのぼり（3コマ）
    im, d = new(62 * 3, 84)
    for f in range(3):
        x = f * 62; R(d, x + 4, 2, 2, 82, '9a7a52'); d.ellipse((x + 1, 0, x + 8, 6), fill=h('ffd76a'))
        for k, (c, w) in enumerate((('3a4a7a', 52), ('d2453a', 44), ('4a9ad0', 34))):
            y = 12 + k * 17
            for a in range(w):
                o = round(math.sin(a * .16 - f * 2.1 + k) * a * .055); t = a / w; q = 6 if t < .78 else 4 + round((t - .78) * 18)
                R(d, x + 7 + a, y + o - q, 1, 2 * q, c); R(d, x + 7 + a, y + o + q - 3, 1, 3, 'fff4e4')
                if t > .92: R(d, x + 7 + a, y + o - 1, 1, 3, (0, 0, 0, 0))
                elif a > 14 and a % 7 < 2: R(d, x + 7 + a, y + o - q + 2, 1, q, L(c, .45))
            R(d, x + 11, y - 3, 5, 5, 'ffffff'); R(d, x + 13, y - 2, 2, 3, '1a1a2a'); R(d, x + 7, y - 6, 2, 12, 'fff4e4')
    fin(im, 'koi')
    # お城
    im, d = new(140, 146); [R(d, 6 + k, 146 - 34 + (30 - k * 2 if k < 15 else 0), 128 - 2 * k, 4, 'a8a4b4') for k in range(15)]
    for k in range(34): e = round((34 - k) ** 1.25 * .2); R(d, 4 + e, 112 + k, 132 - 2 * e, 1, 'b4b0c0' if k % 7 else '8a869a')
    for k in range(5):
        for a in range(14 + k % 2 * 6, 126, 13): R(d, a, 113 + k * 7, 1, 6, '8a869a')
    lit = []
    for w, y, hh in ((104, 82, 30), (80, 54, 28), (54, 27, 27)):
        x = 70 - w // 2; R(d, x, y, w, hh, 'fffaf0'); R(d, x + w - 5, y, 5, hh, 'd8d2dc'); R(d, x, y + hh - 5, w, 3, '8a7a70')
        for a in range(x + 9, x + w - 12, 15): R(d, a, y + 13, 7, 8, '5a4a4a'); R(d, a + 1, y + 14, 5, 6, WIN); lit.append((a + 1, y + 14 - 146, 5, 6))
        kawara(d, x - 9, y - 6, w + 18, 11, '3f5a7e')
    kawara(d, 38, 8, 64, 16, '3f5a7e'); d.polygon([(56, 24), (70, 10), (84, 24)], fill=h('fffaf0')); d.line((54, 25, 70, 9), fill=h('2f4668'), width=2); d.line((86, 25, 70, 9), fill=h('2f4668'), width=2); R(d, 67, 17, 6, 5, 'ffd76a')
    for s in (-1, 1): x = 70 + s * 19; R(d, x - 1, 3, 3, 5, 'ffd23e'); R(d, x - 1 + s * 1, 0, 2, 4, 'ffd23e')
    fin(im, 'shiro', lit, -80)
def machi4():
    im, d = new(46, 42); d.pieslice((1, 0, 44, 44), 180, 360, fill=h('f0566a'))
    for a, b in ((204, 228), (252, 288), (312, 336)): d.pieslice((1, 0, 44, 44), a, b, fill=h('fff6e8'))
    R(d, 1, 21, 44, 1, 'c03a50'); R(d, 22, 20, 2, 22, 'e8dcc8'); R(d, 4, 35, 16, 3, '4ab0d8'); R(d, 4, 38, 2, 4, 'c98a52'); R(d, 17, 38, 2, 4, 'c98a52'); d.line((4, 35, 0, 28), fill=h('4ab0d8'), width=3); fin(im, 'para')
    im, d = new(64, 70); d.polygon([(33, 4), (33, 52), (60, 52)], fill=h('ffffff')); d.polygon([(33, 30), (33, 52), (60, 52), (48, 30)], fill=h('f0566a')); d.polygon([(29, 10), (29, 52), (6, 52)], fill=h('e8f2fa')); R(d, 30, 0, 3, 56, 'b07a48'); d.polygon([(2, 55), (63, 55), (54, 66), (10, 66)], fill=h('3f8ed8')); R(d, 2, 55, 62, 2, 'ffffff'); R(d, 12, 66, 40, 4, 'c98a52'); fin(im, 'yacht')
    im, d = new(40 * 2, 20)
    for f in range(2):
        x = f * 40; [R(d, x + a, 14 + (f + i) % 2, 6, 4, '7cc08a') for i, a in enumerate((6, 24))]; d.pieslice((x + 4, 0, x + 32, 30), 180, 360, fill=h('3f8a6a')); [R(d, x + a, b, 5, 3, '6cb888') for a, b in ((10, 7), (17, 4), (17, 10), (24, 8))]; R(d, x + 4, 14, 29, 2, 'e8d49a'); d.ellipse((x + 30, 5 + f, x + 39, 14 + f), fill=h('7cc08a')); R(d, x + 36, 8 + f, 1, 2, '1a2a2a')
    fin(im, 'kame')
    im, d = new(70, 34); [R(d, a, 4, 3, 30, 'a8743c') for a in (3, 64)]
    for a in range(56): y = 10 + round(14 * math.sin(a / 55 * math.pi)); R(d, 7 + a, y, 1, 4, ['f0566a', 'fff6e8', '4ab0d8', 'ffd23e'][a // 4 % 4])
    fin(im, 'hammock')
    im, d = new(130, 134); lit = []; R(d, 8, 20, 114, 114, 'fdf6ec'); R(d, 112, 20, 10, 114, 'd8d0d4'); R(d, 4, 14, 122, 7, '3f9ac0'); R(d, 4, 14, 122, 2, 'b8e6f4'); R(d, 40, 2, 50, 12, 'f0566a'); R(d, 40, 2, 50, 2, 'ff9aa8'); [R(d, 46 + k * 10, 6, 6, 5, 'fff6e2') for k in range(4)]
    for r in range(4):
        y = 26 + r * 21; R(d, 8, y + 16, 114, 2, 'b8b0bc')
        for c in range(5): x = 14 + c * 20; R(d, x, y, 13, 14, '4a7a98'); R(d, x + 1, y + 1, 11, 12, WIN if (r * 3 + c) % 4 else '8ac8dc'); R(d, x + 6, y, 1, 14, '4a7a98'); R(d, x - 1, y + 11, 15, 1, 'ffffff'); lit += [(x + 1, y + 1 - 134, 11, 12)] if (r * 3 + c) % 4 else []
    R(d, 8, 110, 104, 24, 'e8dccc'); R(d, 14, 112, 34, 22, WIN); R(d, 74, 112, 34, 22, WIN); [R(d, a, 112, 1, 22, '4a7a98') for a in (25, 36, 85, 96)]; R(d, 52, 110, 18, 24, '3f8ab0'); R(d, 54, 112, 14, 22, WIN); R(d, 46, 104, 30, 5, 'f0566a'); lit += [(14, -22, 34, 22), (74, -22, 34, 22), (54, -22, 14, 22)]; fin(im, 'hotel', lit, -50)
def machi5():
    rr = random.Random(3)
    for n, tr, cs in (('momiji', '5a3a34', (('b83a2c', 0), ('e2582e', -3), ('f7a03c', -7))), ('kaki', '5a4034', (('5a7a3a', 0), ('86a048', -3), ('a8bc5c', -6)))):
        im, d = new(58, 56); m = 29; R(d, m - 3, 30, 6, 26, tr); R(d, m + 1, 30, 2, 26, D(tr)); d.line((m - 2, 38, m - 10, 26), fill=h(tr), width=2); d.line((m + 1, 36, m + 11, 24), fill=h(tr), width=2)
        for c, o in cs:
            for _ in range(17): a, b = m + rr.randint(-18, 18), 22 + o + rr.randint(-9, 9); q = rr.randint(4, 8 + o // 2); d.ellipse((a - q, b - q, a + q, b + q), fill=h(c))
        if n == 'kaki':
            for _ in range(13): a, b = m + rr.randint(-20, 20), rr.randint(8, 34); d.ellipse((a, b, a + 4, b + 4), fill=h('f07a24')); R(d, a + 1, b, 2, 1, '3f5a2a')
        fin(im, n)
    im, d = new(38, 46); R(d, 18, 14, 3, 32, '8a5a34'); R(d, 1, 19, 36, 3, '8a5a34'); R(d, 6, 17, 27, 6, '3f6ab8'); R(d, 12, 17, 15, 16, '3f6ab8'); [R(d, a, 17, 2, 16, 'e8dcc8') for a in (15, 22)]; R(d, 2, 18, 4, 5, 'ffe0a0'); R(d, 33, 18, 4, 5, 'ffe0a0'); d.ellipse((13, 5, 26, 17), fill=h('fff0d0')); d.polygon([(7, 8), (19, -2), (32, 8)], fill=h('e0b050')); R(d, 7, 8, 26, 1, 'a87a30'); R(d, 16, 10, 2, 2, '2a1a2a'); R(d, 21, 10, 2, 2, '2a1a2a'); R(d, 18, 14, 3, 1, 'c04a3a'); fin(im, 'kakashi')
    im, d = new(40, 30)
    for x, y in ((0, 6), (14, 0), (27, 7)):
        for k in range(30 - y): e = 2 + round(k * .19); R(d, x + 6 - e, y + k, 2 * e, 1, 'e8bc50' if k % 5 else 'c89838')
        R(d, x + 2, y + 10, 8, 2, 'a8742c'); R(d, x + 3, y + 1, 2, 28 - y, 'f8dc88')
    fin(im, 'wara')
    def kaya(d, x, y, w, hh):
        for k in range(hh): e = round((hh - k) * .72); R(d, x + e, y + k, w - 2 * e, 1, ['a8824e', 'b8925c', '9a7644'][k % 3])
        for a in range(x + 4, x + w - 4, 4): R(d, a, y + hh - 5 + a % 3, 1, 5, '7a5c34')
        R(d, x + round(hh * .72) - 2, y - 2, w - 2 * round(hh * .72) + 4, 4, '6a4c30'); [R(d, a, y - 4, 2, 7, '8a6840') for a in range(x + round(hh * .72) + 2, x + w - round(hh * .72) - 2, 9)]; R(d, x + 1, y + hh, w - 2, 2, '5a3e28')
    im, d = new(112, 74); R(d, 12, 42, 88, 32, 'e8d4ac'); [R(d, a, 42, 3, 32, '6a4a34') for a in (12, 40, 69, 97)]; kaya(d, 0, 6, 112, 38); R(d, 17, 50, 21, 18, WIN); [R(d, a, 50, 1, 18, '8a6a4a') for a in (22, 27, 32)]; [R(d, 17, b, 21, 1, '8a6a4a') for b in (56, 62)]; R(d, 45, 50, 22, 24, '8a5a3a'); R(d, 47, 52, 18, 13, WIN); R(d, 74, 50, 21, 18, WIN); [R(d, a, 50, 1, 18, '8a6a4a') for a in (79, 84, 89)]; [R(d, 74, b, 21, 1, '8a6a4a') for b in (56, 62)]; R(d, 10, 70, 92, 4, 'a8784a'); fin(im, 'kaya', [(17, -24, 21, 18), (74, -24, 21, 18), (47, -22, 18, 13)], -20)
    im, d = new(104 * 4, 80)
    for f in range(4):
        x = f * 104; R(d, x + 34, 40, 62, 36, 'c89a68'); [R(d, x + 34, y, 62, 1, 'a87a4c') for y in range(44, 76, 6)]; [R(d, x + a, 40, 3, 36, '6a4a34') for a in (34, 63, 93)]; kaya(d, x + 24, 12, 80, 30); win(d, x + 70, 50, 18, 14, '6a4432', 3); R(d, x + 44, 48, 14, 28, '8a5a3a'); R(d, x, 74, 104, 6, '58a8d0'); R(d, x, 74, 104, 1, 'c8f0fa'); cx, cy, r = x + 26, 50, 25
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=h('7a4e30'), width=4); d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=h('5a3824'))
        for k in range(8): q = (k + f / 4) / 8 * 6.283; a, b = math.cos(q), math.sin(q); d.line((cx, cy, cx + a * r, cy + b * r), fill=h('96643c'), width=2); d.line((cx + a * (r - 3) - b * 5, cy + b * (r - 3) + a * 5, cx + a * (r + 1) + b * 5, cy + b * (r + 1) - a * 5), fill=h('b88450'), width=3)
        [R(d, x + 4 + (k * 13 + f * 5) % 40, 71 + k % 2 * 3, 3, 2, 'ffffff') for k in range(4)]
    fin(im, 'suisha', [(71, -29, 16, 12)], -22)
def machi6():
    # 高いビル
    im, d = new(64, 148); lit = []; R(d, 6, 14, 52, 134, '6a86b8'); R(d, 48, 14, 10, 134, '4a628e'); R(d, 6, 14, 2, 134, 'a8c4e8'); R(d, 3, 10, 58, 5, '8aa4d0'); R(d, 22, 2, 20, 8, '5a729c'); R(d, 31, 0, 2, 4, 'f0564a')
    for r in range(12):
        for c in range(4): x = 12 + c * 9; y = 20 + r * 9; on = (r * 5 + c * 3) % 7 < 5; R(d, x, y, 6, 5, WIN if on else '3a5078'); lit += [(x, y - 148, 6, 5)] if on else []
    R(d, 6, 130, 52, 18, '3a4a70'); R(d, 12, 133, 16, 15, WIN); R(d, 34, 133, 18, 15, WIN); R(d, 8, 128, 48, 3, 'c8d8f0'); lit += [(12, -15, 16, 15), (34, -15, 18, 15)]; fin(im, 'biru', lit, -60)
    # ネオンの看板（2コマ）
    im, d = new(34 * 2, 60)
    for f in range(2):
        x = f * 34; R(d, x + 15, 40, 4, 20, '4a4a62'); R(d, x + 2, 2, 30, 40, '1e2040'); d.rectangle((x + 2, 2, x + 31, 41), outline=h('ff5a9a' if f else '58e0f0')); d.rectangle((x + 4, 4, x + 29, 39), outline=h('58e0f0' if f else 'ff5a9a'))
        d.polygon([(x + 17, 8), (x + 20, 14), (x + 26, 15), (x + 21, 19), (x + 23, 26), (x + 17, 22), (x + 11, 26), (x + 13, 19), (x + 8, 15), (x + 14, 14)], fill=h('ffe04a' if f else 'fff6b0')); [R(d, x + 8 + k * 4, 31, 3, 3, ['ff5a9a', '58e0f0', '8af07a'][(k + f) % 3]) for k in range(5)]
    fin(im, 'neon', [(2, -58, 30, 40)], -38)
    im, d = new(46, 22); R(d, 1, 9, 44, 9, 'f7b53c'); d.polygon([(10, 10), (15, 2), (33, 2), (38, 10)], fill=h('f7b53c')); d.polygon([(13, 9), (17, 4), (23, 4), (23, 9)], fill=h('bfe6f4')); d.polygon([(25, 9), (25, 4), (31, 4), (35, 9)], fill=h('bfe6f4')); R(d, 20, 0, 8, 2, 'fff6d0'); R(d, 1, 13, 44, 2, '3a3a4a'); [R(d, 3 + k * 4, 13, 2, 2, 'ffffff') for k in range(11)]; R(d, 43, 10, 3, 3, 'fffbe0'); R(d, 0, 10, 2, 3, 'e2404a')
    for a in (7, 31): d.ellipse((a, 13, a + 8, 21), fill=h('2a2a38')); R(d, a + 3, 16, 3, 3, 'b8bcc8')
    fin(im, 'taxi', [(43, -12, 3, 3), (20, -22, 8, 2)], -10)
    im, d = new(78, 46); R(d, 1, 1, 76, 40, 'd2342c'); R(d, 1, 1, 76, 2, 'f0746a'); R(d, 1, 20, 76, 3, 'ffe9c0'); lit = []
    for r in range(2):
        for k in range(6 - r): x = 5 + k * 12; R(d, x, 6 + r * 19, 10, 9, 'ffe9a8'); lit.append((x, 6 + r * 19 - 46, 10, 9))
    R(d, 66, 24, 9, 17, '3a4a62'); R(d, 67, 25, 7, 15, 'ffe9a8'); R(d, 1, 38, 76, 4, 'a8242a')
    for a in (11, 53): d.ellipse((a, 35, a + 11, 45), fill=h('2a2a38')); R(d, a + 4, 39, 4, 4, 'b8bcc8')
    fin(im, 'bus', lit, -22)
    # 光る木（2コマ）
    im, d = new(52 * 2, 60)
    for f in range(2):
        x = f * 52; rr = random.Random(8); R(d, x + 23, 34, 5, 26, '4a3a4a'); [d.line((x + 25, 40, x + 25 + a, 20 - abs(a) // 4), fill=h('4a3a4a'), width=2) for a in (-14, -6, 5, 14)]
        for i in range(110): q = rr.random() * 6.283; r = math.sqrt(rr.random()); a = x + 25 + math.cos(q) * r * 23; b = 21 + math.sin(q) * r * 19; c = ['8ad8ff', 'ffffff', '58a8ff', 'c8a8ff'][i % 4]; R(d, round(a), round(b), 2, 2, c if (i + f) % 3 else D(c, .45))
    fin(im, 'ilumi', [(0, -58, 52, 58)], -38)
    # 観覧車（16コマで半回転。4色なので、つなぎ目で色が変わらない）
    W, H = 132, 146; im, d = new(W * 16, H); CO = ['f0566a', 'f7b53c', '6cc878', '4ab0e0']; lit = [(4, -146, 124, 134)]
    for f in range(16):
        x = f * W; cx, cy, r = x + 66, 66, 54
        for a in (-30, 30): d.line((cx, cy, cx + a, 138), fill=h('8a94c0'), width=4); d.line((cx - 1, cy, cx + a - 1, 138), fill=h('c8d0f0'))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=h('e8ecff'), width=2); d.ellipse((cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8), outline=h('8a9ad8'))
        for k in range(8):
            q = (k + f / 4) / 8 * 6.283; a, b = cx + math.cos(q) * r, cy + math.sin(q) * r; d.line((cx, cy, a, b), fill=h('a8b4e8'))
            for j in range(2, 8): R(d, round(cx + math.cos(q) * r * j / 8), round(cy + math.sin(q) * r * j / 8), 2, 2, ['ffe98a', 'ff8ac0', '8ae0ff'][(j + f + k) % 3])
        for k in range(8):
            q = (k + f / 4) / 8 * 6.283; a, b = round(cx + math.cos(q) * r), round(cy + math.sin(q) * r); c = CO[k % 4]; R(d, a - 6, b, 13, 5, c); R(d, a - 6, b + 5, 13, 5, WIN); R(d, a - 6, b + 10, 13, 3, D(c, .2)); R(d, a - 4, b - 1, 9, 1, L(c)); R(d, a, b + 5, 1, 5, D(c, .3))
        d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=h('ffd76a')); d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=h('fff6d0')); R(d, x + 26, 137, 80, 9, '5a6498'); R(d, x + 26, 137, 80, 2, 'b8c0e8'); R(d, x + 58, 128, 16, 10, 'f0566a'); R(d, x + 60, 131, 12, 7, WIN)
    fin(im, 'kanran', lit, -80)
    # 電波塔
    im, d = new(76, 176); R(d, 36, 0, 4, 40, 'f4f6fc'); R(d, 36, 8, 4, 8, 'f0563a'); R(d, 36, 24, 4, 8, 'f0563a'); R(d, 37, 0, 2, 3, 'ffe04a')
    for y in range(40, 172):
        t = (y - 40) / 132; e = 4 + 30 * t ** 2.1; c = 'f0563a' if int(t * 7) % 2 == 0 else 'f4f6fc'; w = 3 if t < .5 else 5; a, b = round(38 - e), round(38 + e)
        R(d, a, y, w, 1, c); R(d, b - w, y, w, 1, D(c, .15))
        if t < .8 and b - a > 2 * w:
            k = (y - 40) % 14 / 14; p = round(a + w + (b - a - 2 * w - 1) * k); R(d, p, y, 2, 1, D(c, .2)); R(d, a + b - p - 1, y, 2, 1, c)
        if (y - 40) % 14 == 0: R(d, a, y, b - a, 2, c)
    R(d, 26, 74, 25, 9, 'f4f6fc'); R(d, 27, 76, 23, 4, WIN); R(d, 18, 122, 41, 11, 'f4f6fc'); R(d, 20, 124, 37, 5, WIN); R(d, 24, 71, 29, 3, 'c8d0e8'); R(d, 0, 170, 14, 6, '8a94b8'); R(d, 62, 170, 14, 6, '8a94b8'); fin(im, 'denpa', [(27, -100, 23, 4), (20, -52, 37, 5), (37, -176, 2, 3)], -100)
if __name__ == '__main__':
    omise(); machi1(); machi2(); machi3(); machi4(); machi5(); machi6(); p = OUT / 'atlas.json'; m = json.loads(p.read_text()); m['mono'] = LIT; p.write_text(json.dumps(m))
