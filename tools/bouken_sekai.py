#!/usr/bin/env python3
"""町おこし大冒険：2つ目からの町で開くステージ（雪山・桜の川・南の海・紅葉の谷・夜の遊園地）の絵と、夜の都のビル。
  python3 tools/bouken_sekai.py   # games/bouken/img/{sky_,b_,fl_,hit,r_,p_,sp_}*.webp ほか
絵は明るい所の色。暗さと明かりはゲームがかける。b_ は横につながる遠くの景色（下が地面）。
"""
import math, random
from PIL import Image
from bouken_art import new, save, h, mix, grad
from bouken_mise import R, D, L, kawara, win, WIN
import pathlib
from bouken_art import OUT
T = 6.28318
im_ = lambda n: Image.open(OUT / f'{n}.webp').convert('RGBA')
def sora():
    for n, st in dict(y=[(0, '16245c'), (.45, '3a5a9e'), (.8, '93b4e0'), (1, 'd8e6f6')], s=[(0, '7c9ae0'), (.5, 'b9b6ea'), (.8, 'f8c8d8'), (1, 'ffe8dc')], u=[(0, '1f78d8'), (.5, '4ab0f0'), (.85, 'b0e6f8'), (1, 'e8faf6')], m=[(0, '4a4486'), (.4, 'b0628a'), (.75, 'f49a5c'), (1, 'ffd884')], p=[(0, '0c0a2c'), (.5, '241a58'), (.85, '5a2f7c'), (1, '9a4a88')]).items(): save(grad(8, 320, st), 'sky_' + n)
def nami(W, k): return lambda a: sum(v * math.sin(a / W * T * f + p) for v, f, p in k)
def haikei():
    W = 512; rr = random.Random(11)
    # 雪山：するどい山に雪。手前はもみの森
    im, d = new(W, 170)
    def yama(ps, c, sn, base):
        for x0, y0, w in ps:
            for a in range(-w, w + 1):
                y = y0 + abs(a) * (base - y0) / w + math.sin(a * .35 + x0) * 2.5 + math.sin(a * .9) * 1.2; X = (x0 + a) % W; R(d, X, round(y), 1, 170 - round(y), c if a < 0 else D(c, .16)); t = 26 + 7 * math.sin(a * .55) + 4 * math.sin(a * 1.3)
                if y < y0 + t: R(d, X, round(y), 1, max(1, round(y0 + t - y)), sn if a < 0 else D(sn, .16))
    yama([(60, 26, 110), (250, 8, 130), (420, 34, 100)], '6f8cc4', 'ffffff', 130); yama([(150, 66, 90), (340, 58, 100), (490, 74, 80)], '8aa6d6', 'f4f8ff', 150)
    for l in range(2):
        for i in range(46):
            x = rr.randint(0, W); H = rr.randint(22, 36) + l * 6; b = 158 + l * 12
            for j in range(H): e = round((j % (H // 3 + 1) + 2 + j * .22) * .55); R(d, x - e, b - H + j, 2 * e, 1, ['3f6a94', '2a4f74'][l] if j % (H // 3 + 1) > 3 else 'dce8fa')
    save(im, 'b_yuki')
    # 桜の川：丘・遠くの城・桜なみ木
    im, d = new(W, 150); f = nami(W, [(9, 2, 0), (5, 5, 1)]); g = nami(W, [(5, 3, 2), (3, 7, 0)])
    for a in range(W): R(d, a, round(70 + f(a)), 1, 100, 'a9a4d0')
    c = im_('m_shiro'); c = c.resize((93, 97), Image.LANCZOS); px = c.load()
    for y in range(c.height):
        for x in range(c.width):
            q = px[x, y]; px[x, y] = mix(q[:3] + (255,), h('c8bce0'), .42) if q[3] > 120 else (0, 0, 0, 0)
    im.alpha_composite(c, (300, 0))
    for a in range(W): R(d, a, round(96 + g(a)), 1, 60, '8fb089'); R(d, a, round(96 + g(a)), 1, 2, 'c2d8a4')
    for l, (y, n) in enumerate(((98, 22), (120, 20))):
        for i in range(n):
            x = i * W // n + rr.randint(-6, 6); H = 20 + l * 8; R(d, x - 1, y - 2, 3 + l, 30, '7a5a5a')
            for cc, o in ((('e092b0', 0), ('f8b8d0', -3), ('ffdce8', -6)) if l else (('d8a0c0', 0), ('eebcd4', -3), ('f8d4e2', -5))):
                for _ in range(8): a, b = x + rr.randint(-H // 2, H // 2), y - 8 + o + rr.randint(-6, 6); q = rr.randint(4, 7 + l); [d.ellipse((a - q + s, b - q, a + q + s, b + q), fill=h(cc)) for s in (-W, 0, W)]
    save(im, 'b_sakura')
    # 南の海：入道雲・水平線・島
    im, d = new(W, 170)
    for x, s in ((90, 1.2), (330, 1.5), (470, .8)):
        for cc, o in (('d4ecfa', 3), ('ffffff', 0)):
            for i in range(16): a = x + (i - 8) * 6 * s; b = 92 - math.sin((i + .5) / 16 * 3.14) * 44 * s * (.7 + .3 * math.sin(i * 2.3 + x)); q = 12 * s; [d.ellipse((a - q + w, b - q + o, a + q + w, b + q + o), fill=h(cc)) for w in (-W, 0, W)]
    R(d, 0, 92, W, 80, '2a9ad8')
    for y in range(92, 170): R(d, 0, y, W, 1, mix(h('2388cc'), h('6ce0dc'), (y - 92) / 78))
    for x, w, H in ((200, 60, 26), (430, 40, 16)):
        for a in range(-w, w): y = H * (1 - (a / w) ** 2); R(d, x + a, round(94 - y), 1, round(y) + 1, '3f9a78' if a < w * .3 else '2f8068'); R(d, x + a, 93, 1, 2, 'f8e4b0')
    for _ in range(130): y = rr.randint(96, 168); R(d, rr.randint(0, W), y, 3 + (y - 92) // 8, 1, 'd8fbf8' if rr.random() < .5 else '1f84c4')
    save(im, 'b_umi')
    # 紅葉の谷：重なる山
    im, d = new(W, 180)
    for l, (y, c, ks) in enumerate(((38, 'a8749a', [(22, 1, 0), (9, 3, 2)]), (72, 'c06a5e', [(16, 2, 1), (7, 5, 0)]), (108, 'b04a34', [(11, 3, 3), (5, 7, 1)]))):
        f = nami(W, ks)
        for a in range(W): b = round(y + f(a)); R(d, a, b, 1, 180, c)
        if l:
            for i in range(260 * l):
                a = rr.randint(0, W); b = y + f(a) + rr.randint(-2, 74); q = rr.randint(2, 3 + l); cc = [['d8805a', 'e09a5c', 'b85a54', 'c8a05c'], ['e8602c', 'f7a03c', 'c83a2c', 'ffc84a', '8a8a3c']][l - 1][i % (4 + l - 1)]; [d.ellipse((a - q + w, b - q, a + q + w, b + q), fill=h(cc)) for w in (-W, 0, W)]
    v = Image.new('RGBA', im.size, h('b86a58')); im = Image.composite(Image.blend(im, v, .34), im, im.getchannel('A').point(lambda q: 255 if q > 120 else 0))  # 走る人が埋もれないよう、うすく
    save(im, 'b_momiji')
    # 夜の遊園地：観覧車・コースター・テントの明かり
    im, d = new(W, 190); wh = im_('m_kanran').crop((0, 0, 132, 146)); px = wh.load()
    for y in range(146):
        for x in range(132):
            q = px[x, y]
            if q[3]: px[x, y] = mix(q, h('4a3a8a'), .34 if max(q[:3]) > 220 else .55)
    im.alpha_composite(wh.resize((158, 175), Image.NEAREST), (40, 12)); f = nami(W, [(30, 2, 1.2), (16, 3, 0)])
    for a in range(W):
        y = round(98 + f(a)); R(d, a, y, 1, 2, 'ff9ac8'); R(d, a, y + 5, 1, 1, '8a5ab8')
        if a % 16 == 0: R(d, a, y + 6, 1, 190, '5a4498'); d.line((a, y + 26, a + 16, y + 60), fill=h('4a3a86'))
        if a % 8 == 0: R(d, a, y - 2, 2, 2, 'ffe98a')
    for x, w, a, b in ((250, 74, 'c83a6a', 'e8d8f0'), (350, 60, '3a78c8', 'e8d8f0'), (440, 78, 'c8842c', 'e8d8f0'), (10, 60, '6a3ac0', 'e8d8f0')):
        for k in range(26): e = round(w / 2 * (k + 1) / 26); [R(d, x + w // 2 - e + j * 2 * e // 6, 132 + k, max(1, 2 * e // 6), 1, D(a if j % 2 else b, .25)) for j in range(6)]
        R(d, x + 4, 158, w - 8, 32, '3a2a6a'); [R(d, x + 8 + j * 12, 164, 7, 12, 'ffd070') for j in range((w - 12) // 12)]; [R(d, x + j * 6, 157, 2, 2, 'fff0b0') for j in range(w // 6)]; R(d, x + w // 2, 126, 1, 7, 'e8d8f0'); R(d, x + w // 2 + 1, 126, 5, 3, a)
    save(im, 'b_yuen')
def yuka():
    """地面（96×90。横につながる）"""
    def base(top, edge, a, b, c): im, d = new(96, 90); R(d, 0, 0, 96, 90, a); R(d, 0, 0, 96, 9, top); R(d, 0, 0, 96, 1, L(top, .6)); R(d, 0, 9, 96, 2, edge); return im, d
    rr = random.Random(2)
    im, d = base('f4f8ff', 'c0d2ee', '9ab2dc', 0, 0)
    for a in range(96): R(d, a, 9, 1, 3 + round(3 * math.sin(a / 96 * T * 4) + 2 * math.sin(a / 96 * T * 9)) + 4, 'e4eefc')
    for i in range(26): x, y = rr.randint(0, 90), rr.randint(22, 86); R(d, x, y, 5 + i % 4, 3, ['8aa2d0', 'aac0e6'][i % 2]); R(d, x, y, 5 + i % 4, 1, 'c4d6f2')
    save(im, 'fl_yuki')
    im, d = base('e8d8c4', 'a89484', 'b8a698', 0, 0)
    for r in range(8):
        for k in range(5): x = k * 20 + r % 2 * 10; R(d, x - 10, 12 + r * 10, 19, 9, ['c4b4a6', 'b4a294', 'cabbae'][(k * 2 + r) % 3]); R(d, x - 10, 12 + r * 10, 19, 1, 'dccfc2')
    for i in range(20): R(d, rr.randint(0, 94), rr.randint(1, 8), 2, 1, 'f8a8c4')
    save(im, 'fl_sakura')
    im, d = base('ffe9b4', 'e0b878', 'ecc98a', 0, 0)
    for i in range(60): R(d, rr.randint(0, 94), rr.randint(12, 88), 2 + i % 3, 1, ['d8ae6c', 'f8dca4'][i % 2])
    for x, y, c in ((14, 30, 'ff9a8a'), (60, 52, 'ffffff'), (36, 74, 'ffc0a8'), (80, 26, 'ffffff')): d.pieslice((x, y, x + 8, y + 8), 180, 360, fill=h(c)); R(d, x + 4, y, 1, 4, 'd89a80')
    save(im, 'fl_umi')
    im, d = base('b8703c', '7a4630', '8a5a40', 0, 0)
    for i in range(46): R(d, rr.randint(0, 93), rr.randint(0, 7), 3, 2, ['e8602c', 'f7a03c', 'c83a2c', 'ffc84a'][i % 4])
    for i in range(30): x, y = rr.randint(0, 88), rr.randint(14, 86); R(d, x, y, 6, 4, ['a07050', '744a36'][i % 2]); R(d, x, y, 6, 1, 'b88a64')
    save(im, 'fl_momiji')
    im, d = base('e8c0f0', '7a4a9a', '5a3a86', 0, 0)
    for a in range(0, 96, 16): R(d, a, 1, 8, 4, 'ff8ac0'); R(d, a + 8, 5, 8, 4, 'ff8ac0')
    for r in range(5):
        for k in range(6): R(d, k * 16 + r % 2 * 8, 14 + r * 16, 8, 8, '6a4898')
    for a in range(4, 96, 12): R(d, a, 10, 3, 3, 'ffe98a')
    save(im, 'fl_yuen')
def buhin():
    K = '241828'
    # じゃまな物（当たる形は worlds.js の HIT）
    im, d = new(26, 26); d.ellipse((0, 0, 25, 25), fill=h('5a78b0')); d.ellipse((1, 1, 24, 24), fill=h('c8daf4')); d.ellipse((1, 1, 21, 20), fill=h('ffffff')); R(d, 13, 17, 5, 2, 'a8c0e6'); R(d, 6, 13, 4, 2, 'dce8fa'); R(d, 15, 7, 4, 2, 'dce8fa'); save(im, 'dama')
    im, d = new(24, 28); d.rounded_rectangle((0, 0, 23, 27), 5, fill=h(K)); d.rounded_rectangle((1, 1, 22, 26), 4, fill=h('b87a48')); [R(d, a, 2, 1, 24, '8a5630') for a in (6, 11, 16)]; R(d, 2, 2, 3, 24, 'd89a60'); [R(d, 0, y, 24, 3, 'f0c860') for y in (5, 20)]; [R(d, 0, y + 2, 24, 1, 'b8883a') for y in (5, 20)]; save(im, 'taru')
    im, d = new(32, 20); [R(d, a, 15, 2, 5, 'b83428') for a in (6, 10, 20, 24)]; d.ellipse((4, 5, 27, 18), fill=h(K)); d.ellipse((5, 6, 26, 17), fill=h('f0563c')); R(d, 9, 7, 12, 2, 'ff9a7a'); [d.ellipse(b, fill=h('f0563c')) for b in ((0, 1, 8, 9), (23, 1, 31, 9))]; R(d, 3, 1, 2, 4, K); R(d, 26, 1, 2, 4, K); [R(d, a, 2, 3, 5, 'ffffff') for a in (11, 17)]; [R(d, a + 1, 4, 2, 2, K) for a in (11, 17)]; save(im, 'kani')
    im, d = new(28, 22); R(d, 3, 4, 22, 18, K); d.polygon([(4, 5), (23, 5), (27, 21), (0, 21)], fill=h('8a5a3c')); [R(d, a, 7, 1, 14, '6a4030') for a in (8, 14, 20)]; d.ellipse((3, 0, 24, 9), fill=h('e8c088')); d.ellipse((7, 2, 20, 7), outline=h('b8884c')); R(d, 12, 4, 4, 1, 'b8884c'); save(im, 'kiri')
    im, d = new(32, 26); [R(d, a, 4, 4, 22, '4a3a78') for a in (3, 25)]; R(d, 0, 6, 32, 9, K)
    for a in range(32):
        for b in range(7, 14): R(d, a, b, 1, 1, 'ffcf4a' if (a + b) // 5 % 2 else 'e2407a')
    [d.ellipse((a, 0, a + 5, 5), fill=h('fff0a0')) for a in (2, 24)]; save(im, 'saku')
    # 足場
    im, d = new(50, 14); d.rounded_rectangle((0, 0, 49, 9), 4, fill=h('ffffff')); [R(d, 4 + k * 9, 7, 4, 4 + k % 3 * 2, 'd4e4fa') for k in range(5)]; R(d, 2, 5, 46, 3, 'c4d8f4'); save(im, 'p_yuki')
    im, d = new(62, 22); d.polygon([(0, 0), (61, 0), (53, 17), (8, 17)], fill=h('8a4a34')); R(d, 0, 0, 62, 3, 'd88a54'); R(d, 0, 0, 62, 1, 'f8c08a'); d.line((4, 8, 57, 8), fill=h('6a3628')); [d.ellipse((a, 12, a + 5, 16), fill=h(['f8a8c4', 'ffd8e6'][a // 7 % 2])) for a in range(9, 50, 7)]; save(im, 'p_fune')
    im, d = new(58, 10); d.rounded_rectangle((0, 0, 57, 8), 4, fill=h('1f7aa8')); d.rounded_rectangle((0, 0, 57, 6), 3, fill=h('fff6e0')); R(d, 12, 0, 6, 7, 'f0566a'); R(d, 21, 0, 3, 7, 'ffc84a'); R(d, 40, 0, 8, 7, '4ac0c8'); save(im, 'p_sap')
    im, d = new(26, 10); R(d, 0, 0, 26, 7, '7a4a30'); R(d, 0, 0, 25, 5, 'c08a54'); R(d, 0, 0, 25, 1, 'e8bc84'); R(d, 3, 3, 14, 1, '9a6a3c'); save(im, 'p_ita')
    im, d = new(48, 24); d.pieslice((4, -16, 43, 18), 0, 180, fill=h('f0569a')); R(d, 0, 0, 48, 3, 'ffd0e6'); d.arc((36, 2, 47, 13), 270, 90, fill=h('f0569a'), width=3); [d.ellipse((a, 6, a + 5, 11), fill=h('ffe98a')) for a in (12, 21, 30)]; d.ellipse((8, 18, 39, 23), fill=h('fff0f8')); save(im, 'p_cup')
    # 跳ねる物
    im, d = new(48, 22); d.pieslice((0, 0, 47, 42), 180, 360, fill=h('b8cef0')); d.pieslice((0, 0, 42, 40), 180, 360, fill=h('ffffff')); [R(d, a, b, 5, 1, 'c8daf4') for a, b in ((10, 12), (24, 8), (30, 16))]; save(im, 'sp_yuki')
    im, d = new(46, 22); [d.ellipse((a, b, a + 21, b + 14), fill=h(c)) for a, b, c in ((0, 8, 'f8a8c4'), (24, 8, 'a8d47c'), (12, 0, 'fffaf0'))]; [R(d, a, b, 6, 2, 'ffffff') for a, b in ((4, 10), (28, 10))]; save(im, 'sp_mochi')
    im, d = new(52, 26)
    for k in range(8): d.pieslice((0, 0, 51, 44), 180 + k * 22.5, 203 + k * 22.5, fill=h('f7b53c' if k % 2 else 'fff6e8'))
    R(d, 24, 20, 4, 6, 'c98a52'); R(d, 0, 21, 52, 1, 'c8842c'); save(im, 'sp_para')
    im, d = new(50, 24); rr = random.Random(6)
    for i in range(120): a = rr.random() * 2 - 1; b = rr.random() * (1 - a * a); R(d, round(25 + a * 23) - 2, round(22 - b * 20), 4, 3, ['e8602c', 'f7a03c', 'c83a2c', 'ffc84a'][i % 4])
    save(im, 'sp_ochi')
    im, d = new(48, 26); [d.ellipse((a, b, a + 15, b + 15), fill=h(c)) for a, b, c in ((0, 10, 'f0566a'), (16, 11, '4ab0e0'), (32, 10, '6cc878'), (8, 0, 'f7b53c'), (24, 0, 'a884f0'))]; [R(d, a, b, 3, 3, 'ffffff') for a, b in ((3, 13), (19, 14), (35, 13), (11, 3), (27, 3))]; save(im, 'sp_ball')
    # 屋根を走れる建物
    im, d = new(186, 92); R(d, 14, 34, 158, 58, 'a8703e'); [R(d, 14, y, 158, 1, '84522e') for y in range(38, 92, 6)]; d.rounded_rectangle((0, 6, 185, 34), 8, fill=h('dce8fa')); d.rounded_rectangle((0, 0, 185, 26), 8, fill=h('ffffff')); [R(d, a, 32, 6, 5 + a % 5 * 2, 'ffffff') for a in range(8, 176, 13)]; [win(d, a, 48, 28, 22, '5a3828', 3) for a in (26, 66, 132)]; R(d, 104, 46, 20, 46, '5a3828'); R(d, 106, 48, 16, 44, 'd2604a'); R(d, 109, 52, 10, 10, WIN); save(im, 'r_yuki')
    im, d = new(210, 96); R(d, 10, 26, 190, 70, 'fffaf0'); R(d, 10, 66, 190, 30, '6a4a3e'); [R(d, a, 66, 2, 30, '4a3028') for a in range(16, 198, 9)]; kawara(d, 1, 0, 208, 14, '3f5a7e'); R(d, 3, 16, 204, 10, '34507a'); [R(d, a, 16, 1, 10, '26405f') for a in range(6, 206, 6)]; R(d, 1, 26, 208, 3, '22344e'); [win(d, a, 38, 20, 16, '5a4a4a', 3) for a in (24, 58, 132, 166)]; R(d, 90, 36, 30, 60, '4a3028'); R(d, 93, 40, 24, 56, '8a5a3e'); R(d, 104, 40, 2, 56, '4a3028'); save(im, 'r_sakura')
    im, d = new(200, 90); [R(d, a, 60, 5, 30, '9a6a42') for a in range(8, 198, 30)]; R(d, 8, 24, 184, 50, 'fff0d0'); [R(d, a, 24, 1, 50, 'e4cc9c') for a in range(14, 192, 8)]; R(d, 0, 0, 200, 8, 'f0c878'); [R(d, a, 8, 5, 6 + a % 4 * 3, 'd8a850') for a in range(0, 200, 5)]; [win(d, a, 36, 34, 20, '3f8ab0', 3) for a in (18, 62, 148)]; R(d, 108, 32, 28, 42, '3f8ab0'); R(d, 111, 35, 22, 39, WIN); R(d, 4, 72, 192, 5, 'c98a52'); R(d, 4, 72, 192, 1, 'f0bc84'); save(im, 'r_umi')
    im, d = new(200, 100); R(d, 14, 40, 172, 60, 'e4cda0'); [R(d, a, 40, 4, 60, '5a3c2c') for a in (14, 56, 98, 140, 182)]
    for k in range(42): e = round((42 - k) * .16); R(d, e, k, 200 - 2 * e, 1, ['a8824e', 'b8925c', '9a7644'][k % 3])
    [R(d, a, 34 + a % 3, 1, 8, '6e5230') for a in range(3, 197, 3)]; R(d, 4, 0, 192, 3, '6a4c30'); [win(d, a, 52, 30, 24, '5a3c2c', 4) for a in (22, 64, 148)]; R(d, 106, 50, 30, 50, '7a4e34'); R(d, 109, 53, 24, 20, WIN); R(d, 10, 94, 180, 6, 'a8784a'); [R(d, 30 + i * 21, 2 - i % 2, 4, 2, ['e8602c', 'ffc84a'][i % 2]) for i in range(8)]; save(im, 'r_momiji')
    im, d = new(194, 104)
    for k in range(28): [R(d, 2 + j * 19, k, 19, 1, D('e2407a' if j % 2 else 'fff0f8', .12 * (k / 28))) for j in range(10)]
    for j in range(10): d.pieslice((2 + j * 19, 20, 20 + j * 19, 38), 0, 180, fill=h('c8306a' if j % 2 else 'e8d0e8'))
    [R(d, 8 + j * 9, 26, 3, 3, 'ffe98a') for j in range(20)]; R(d, 6, 92, 182, 12, '6a3ac0'); R(d, 6, 92, 182, 2, 'c8a0ff'); [R(d, a, 38, 4, 54, 'f0c860') for a in (10, 54, 96, 138, 180)]; R(d, 14, 38, 166, 54, '3a2468')
    for i, c in enumerate(('ffffff', 'f7b53c', '8ad0f0', 'f58ab0')): x = 24 + i * 42; y = 58 + i % 2 * 8; R(d, x + 9, 38, 2, 54, 'ffe9a0'); d.ellipse((x, y, x + 22, y + 11), fill=h(c)); R(d, x + 18, y - 7, 6, 11, c); R(d, x + 22, y - 6, 6, 5, c); R(d, x + 3, y + 9, 2, 8, c); R(d, x + 17, y + 9, 2, 8, c); R(d, x + 7, y - 1, 8, 4, 'e2407a')
    [R(d, a, 38, 4, 54, 'f0c860') for a in (10, 54, 96, 138, 180)]; save(im, 'r_yuen')
    # イルカ・コースターの車
    im, d = new(50 * 2, 34)
    for f in range(2):
        x = f * 50; o = f
        for a in range(40):
            t = a / 39; y = 17 - math.sin(t * 3.1) * 8; w = 1.5 + 7.5 * math.sin(min(1, t * 1.25) * 2.6) ** .8 if t < .98 else 2; R(d, x + 5 + a, round(y - w), 1, round(2 * w), '4a8ad8'); R(d, x + 5 + a, round(y + w * .25), 1, round(w * .75), 'e4f2fc'); R(d, x + 5 + a, round(y - w), 1, 1, '8ac0f4')
        d.polygon([(x + 21, 5), (x + 17, -1), (x + 28, 4)], fill=h('3a74c0')); d.polygon([(x + 7, 16), (x + 0, 10 + 5 * o), (x + 1, 24 + 3 * o)], fill=h('3a74c0')); d.polygon([(x + 26, 16), (x + 20, 25), (x + 30, 18)], fill=h('3a74c0')); R(d, x + 41, 13, 8, 3, '4a8ad8'); R(d, x + 41, 16, 7, 1, 'e4f2fc'); R(d, x + 37, 11, 2, 2, '1a2038')
    save(im, 'iruka')
    im, d = new(46, 26); d.polygon([(2, 6), (40, 6), (45, 14), (43, 21), (3, 21)], fill=h('e2407a')); R(d, 2, 6, 38, 2, 'ff9ac0'); R(d, 0, 12, 45, 3, 'ffe04a'); R(d, 0, 2, 5, 12, 'b82a5e'); R(d, 40, 13, 5, 4, 'fffbd0'); [d.ellipse((a, 17, a + 8, 25), fill=h('3a3a5a')) for a in (7, 30)]; [R(d, a + 3, 20, 3, 3, 'c8d0f0') for a in (7, 30)]; save(im, 'kuruma')
def biru6():
    """夜の都のビル 6種（34×62）。上＝明かりなし、下＝明かりあり"""
    im, d = new(34 * 6, 124); rr = random.Random(12)
    for on in range(2):
        for i in range(6):
            w = [24, 18, 28, 20, 26, 16][i]; H = [44, 58, 34, 50, 40, 60][i]; x = i * 34 + (34 - w) // 2; y = 62 * (on + 1); c = ['3a4478', '443f78', '324a7a', '4a4684', '3a3f70', '3f5086'][i]; R(d, x, y - H, w, H, L(c, .1) if on else c); R(d, x + w - 4, y - H, 4, H, D(c, .3)); R(d, x, y - H, w, 1, L(c, .4)); R(d, x + 4, y - H - 2, w // 3, 2, c)
            for a in range(x + 3, x + w - 6, 5):
                for b in range(y - H + 4, y - 4, 6): q = rr.random(); R(d, a, b, 3, 3, ('ffd777' if q < .5 else 'ffeeb0' if q < .7 else 'a8d8ff' if q < .78 else '2a2f58') if on else '2a2f58')
            if i in (1, 5): R(d, x + w // 2, y - H - 3, 1, 3, 'ff6a5a')
    save(im, 'biru6')
def kishi():
    """岸の石がき。世界の色にそめる"""
    for n, a, b in (('yuki', '4a6aa8', 'e0ecff'), ('umi', 'b88a50', 'ffe6b0'), ('momiji', '3e2430', '8a5a50'), ('yuen', '2c1c5c', '9a70d0')):
        for k in ('bank', 'far_bank'):
            im = im_(k); px = im.load()
            for y in range(im.height):
                for x in range(im.width):
                    q = px[x, y]
                    if q[3]: px[x, y] = mix(h(a), h(b), max(0, min(1, (q[0] - 90) / 126)))
            save(im, f'{k}_{n}')
if __name__ == '__main__': sora(); haikei(); yuka(); buhin(); biru6(); kishi()
