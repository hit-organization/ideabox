"""段ボール工作の部品（工房の機械・ゲーム台・ボトル・AI部員の部屋・リアクションの札）→ img/craft/*.webp
   切った段ボールや色紙を下から1枚ずつ重ねる。位置と大きさは tools/line_art.py（元の絵）とそろえてある。
   python3 tools/craft_parts.py"""
import io, math, sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from line_art import curve, rd, ci
from playwright.sync_api import sync_playwright
INK = np.array([38, 33, 29], np.float32); RED = (207, 66, 50); BLUE = (62, 105, 172); YEL = (243, 199, 74); CREAM = (252, 249, 241); BLACK = (52, 48, 46); WOOD = (222, 192, 146)
PG = None
def mask(w, h, body): # SVGの形 → 0〜1
    PG.set_viewport_size({'width': w, 'height': h}); PG.set_content(f'<style>*{{margin:0}}svg{{display:block}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" fill="#fff" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')
    return np.asarray(Image.open(io.BytesIO(PG.screenshot(omit_background=True))).convert('RGBA'))[..., 3].astype(np.float32) / 255
P = lambda d: f'<path d="{d}"/>'
L = lambda pts, sw: f'<path d="{curve(pts)}" fill="none" stroke="#fff" stroke-width="{sw}"/>'
def box(x, y, w, h, j=3): # 手で切った四角
    q = lambda: rng.uniform(-j, j); return f'M{x + q():.1f} {y + q():.1f}L{x + w * .5:.1f} {y + q():.1f}L{x + w + q():.1f} {y + q():.1f}L{x + w + q():.1f} {y + h * .5:.1f}L{x + w + q():.1f} {y + h + q():.1f}L{x + w * .5:.1f} {y + h + q():.1f}L{x + q():.1f} {y + h + q():.1f}L{x + q():.1f} {y + h * .5:.1f}Z'
class Art:
    def __init__(s, w, h): s.w, s.h = w, h; s.c = np.zeros((h, w, 3), np.float32); s.a = np.zeros((h, w), np.float32)
    def m(s, body): return mask(s.w, s.h, body)
    def lay(s, m, face, t=4, wave=0, sh=.34): # 影 → 切り口 → 表
        bl = np.clip(blur1(shift(m, int(t * .4), int(t * 1.5) + 3), 4 + t * .9), 0, 1) * sh; dark = np.zeros_like(s.c); dark[:] = (48, 31, 14); s.c, s.a = over(s.c, s.a, dark, bl)
        side = m.copy()
        for k in range(1, t + 1): side = np.maximum(side, shift(m, 0, k))
        x = np.arange(s.w)
        ec = np.array([150, 119, 82], np.float32) * (.62 + .5 * (.5 + .5 * np.sin(x / wave * 2 * np.pi)))[None, :, None] * np.ones((s.h, 1, 1), np.float32) if wave else face * .74
        s.c, s.a = over(s.c, s.a, ec, side); hi = np.clip(m - shift(m, 0, 3), 0, 1)[..., None]; lo = np.clip(m - shift(m, 0, -3), 0, 1)[..., None]
        s.c, s.a = over(s.c, s.a, face + hi * 26 - lo * 18, m); return s
    def card(s, body, t=13, base=1.05, grad=.10): m = s.m(body); f = card(s.w, s.h, .95, KRAFT * base + 3) * (1.02 - grad * np.linspace(0, 1, s.h)[:, None, None] + noise(s.w, s.h, 240)[..., None] * .02); return s.lay(m, f, t, 19)
    def paper(s, body, col=CREAM, t=4): m = s.m(body); f = paperface(s.w, s.h, col) + G[np.ix_(np.arange(s.h) % 1024, np.arange(s.w) % 1024)] * .16; return s.lay(m, f, t)
    def hole(s, body, col=(34, 26, 19)): # くり抜いた穴（ふちの上側に影）
        m = s.m(body); d = np.zeros_like(s.c); d[:] = col; d += np.clip(1 - blur1(shift(m, 0, 16), 9), 0, 1)[..., None] * -14 + 6; s.c, s.a = over(s.c, s.a, d, m); e = np.clip(shift(m, 0, 4) - m, 0, 1); lip = np.zeros_like(s.c); lip[:] = (231, 210, 176); s.c, s.a = over(s.c, s.a, lip, e * .9); return s
    def pen(s, body, col=INK, k=.9): # マジック（少しかすれる）
        m = s.m(body) * np.clip(k + noise(s.w, s.h, 16) * .10, 0, 1); d = np.zeros_like(s.c); d[:] = col; s.c, s.a = over(s.c, s.a, d, m); return s
    def tape(s, x, y, w, h, rot=0):
        t, a = tapeimg(w, h); i = Image.fromarray(np.clip(np.dstack([t, a * 255]), 0, 255).astype(np.uint8), 'RGBA').rotate(rot, expand=True, resample=3); c = Image.new('RGBA', (s.w, s.h)); c.paste(i, (x, y)); q = np.asarray(c).astype(np.float32); al = q[..., 3] / 255
        d = np.zeros_like(s.c); d[:] = (48, 31, 14); s.c, s.a = over(s.c, s.a, d, blur1(shift(al, 0, 4), 4) * .25 * (s.a > .5)); s.c, s.a = over(s.c, s.a, q[..., :3], al); return s
    def cap(s, x, y, r, col, ry=None): # ペットボトルのふた・色紙の丸
        s.paper(P(ci(x, y, r, ry)), tuple(c * .86 for c in col), max(4, int(r * .2))); return s.paper(P(ci(x, y - 1, r * .76, (ry or r) * .76)), col, 2)
    def out(s, n, q=84): save(n, s.c, s.a, q)
def ticks(x, y, r, n, big): return ''.join(L([(x + r * .95 * math.sin(a), y - r * .95 * math.cos(a)), (x + r * (.80 if i % big == 0 else .87) * math.sin(a), y - r * (.80 if i % big == 0 else .87) * math.cos(a))], 8 if i % big == 0 else 5) for i in range(n) for a in [i / n * math.tau])

def lab():
    A = Art(900, 1200)
    for x in (170, 730): A.paper(P(box(x - 8, 200, 16, 200, 1)), WOOD, 3).cap(x, 195, 40, YEL)
    A.card(P(box(398, 322, 104, 84, 3)), 6)
    bulb = curve([(410, 335), (400, 290), (352, 235), (338, 170), (366, 95), (450, 62), (534, 95), (562, 170), (548, 235), (500, 290), (490, 335)]); A.paper(P(bulb), YEL, 6).pen(L([(428, 330), (424, 250), (405, 205), (432, 222), (450, 196), (468, 222), (495, 205), (476, 250), (472, 330)], 8))
    for a, c in (((288, 120), (248, 104)), ((280, 190), (236, 194)), ((612, 120), (652, 104)), ((620, 190), (664, 194))): A.paper(L([a, c], 13), YEL, 2)
    A.card(P('M60 396L98 366H868L838 400V1140L868 1108V372Z'), 6, .84).card(P(box(60, 392, 780, 750, 5)), 16)
    A.tape(20, 846, 250, 74, 0).tape(640, 850, 220, 74, 0)
    for x in (72, 637): A.paper(P(box(x, 464, 194, 116, 3)), CREAM, 4).hole(P(rd(x + 22, 504, 150, 34, 6)))
    A.paper(P(ci(450, 585, 150)), CREAM, 6).pen(ticks(450, 585, 138, 24, 2))
    A.cap(347, 796, 60, RED).cap(553, 796, 60, BLUE); A.paper(P(box(416, 778, 68, 36, 2)), YEL, 4)
    A.hole(P(box(262, 912, 376, 120, 3))).paper(P('M322 964L578 960L606 1112L294 1114Z'), CREAM, 4).pen(L([(352, 1010), (450, 1004), (546, 1010)], 7) + L([(346, 1050), (500, 1046)], 7))
    for x in (106, 726): A.card(P(box(x, 1140, 70, 40, 2)), 8, .72)
    A.out('lab')
    for n, w, y, x in (('lev_up', 310, 150, 165), ('lev_dn', 340, 470, 175)):
        A = Art(w, 700); A.card(P(box(72, 392, 166, 226, 3)), 8, 1.12).hole(P(rd(136, 414, 38, 182, 8))).paper(L([(155, 505), (x, y)], 24), WOOD, 5).cap(x, y, 72 if n == 'lev_up' else 66, RED); A.out(n)
    A = Art(151, 600); A.paper(P('M72 24L79 24L93 380H57Z'), RED, 4).cap(75, 378, 32, (190, 160, 90)); A.out('needle')
def cab():
    A = Art(1024, 1536); A.card(P(box(110, 215, 804, 1262, 5)), 18, 1.0, .16).tape(70, 1420, 250, 80, 3).tape(720, 1010, 240, 76, -2)
    A.card(P(box(40, 24, 944, 196, 5)), 16, 1.1, .4).paper(P(box(108, 48, 808, 148, 4)), CREAM, 4).tape(70, 26, 120, 52, 38).tape(838, 22, 120, 52, -38)
    A.paper(P(box(150, 268, 724, 520, 4)), BLACK, 8).hole(P(box(186, 300, 652, 456, 2)), (22, 20, 19))
    A.card(P('M98 804L926 806L974 1000L50 1002Z'), 6, 1.13).card(P(box(50, 996, 924, 44, 3)), 10, 1.02)
    A.hole(P(ci(300, 940, 50, 15))).paper(L([(300, 936), (292, 850)], 20), WOOD, 5).cap(288, 832, 42, RED)
    for i, c in enumerate((RED, YEL, BLUE)): A.cap(560 + i * 92, 866, 31, c, 27).cap(546 + i * 98, 944, 34, c, 30)
    A.card(P(box(352, 1096, 320, 300, 4)), 8, 1.14, .25).paper(P(box(462, 1130, 100, 140, 3)), CREAM, 4).hole(P(rd(504, 1158, 16, 86, 6))).hole(P(box(432, 1316, 160, 44, 2)))
    A.out('cab', 80)
def birth():
    A = Art(1024, 1536); g = curve([(296, 1090), (290, 700), (292, 380), (330, 240), (430, 176), (594, 176), (694, 240), (732, 380), (734, 700), (728, 1090)]) + 'Z'
    A.card(P(ci(512, 1092, 246, 38)), 8, .9)
    m = A.m(P(g)); e = np.clip(m - blur1(m, 22) * m, 0, 1) * 1.9; Y, X = np.mgrid[0:1536, 0:1024].astype(np.float32); c = np.zeros_like(A.c); c[:] = (246, 250, 250); rib = sum(np.exp(-((Y - y) / 5) ** 2) for y in range(420, 1080, 110)) # ペットボトル：ふちが濃く、横の段と縦の光
    gl = np.exp(-((X - 356 - np.sin(Y / 150) * 5) / 13) ** 2) * (Y > 300) * (Y < 1010) + .5 * np.exp(-((X - 662) / 8) ** 2) * (Y > 340) * (Y < 900); c -= (np.clip(e, 0, 1)[..., None] * np.array([92, 74, 62])) + (rib * .8)[..., None] * np.array([30, 24, 18]); c += gl[..., None] * 60
    A.c, A.a = over(A.c, A.a, c, m * np.clip(.26 + e * .5 + rib * .14 + gl * .6, 0, .94))
    A.paper(P(box(424, 104, 176, 78, 3)), BLUE, 7)
    for i in range(9): A.pen(L([(440 + i * 18, 118), (440 + i * 18, 168)], 3), np.array([34, 62, 112]), .6)
    A.card(P(box(252, 1092, 520, 70, 3)), 9, 1.1).card(P(box(196, 1160, 632, 262, 5)), 16).paper(P(ci(350, 1290, 62)), CREAM, 5).pen(ticks(350, 1290, 56, 12, 3)).pen(L([(350, 1290), (378, 1252)], 11), np.array(RED, np.float32)).paper(P(box(446, 1226, 330, 134, 3)), CREAM, 4).pen(L([(476, 1264), (610, 1260), (742, 1264)], 9) + L([(476, 1296), (742, 1294)], 9) + L([(476, 1328), (640, 1326)], 9)).tape(150, 1372, 210, 66, -4)
    A.out('capsule')
    A = Art(420, 398); A.card(P(ci(210, 262, 186, 114)), 14, 1.05).paper(P('M82 176V226Q98 296 210 298Q322 296 338 226V176Z'), tuple(c * .78 for c in RED), 5).paper(P(ci(210, 170, 132, 82)), RED, 3); m = A.m(L([(124, 158), (142, 128), (188, 108)], 13)); w = np.zeros_like(A.c); w[:] = (255, 226, 214); A.c, A.a = over(A.c, A.a, w, m * .75); A.out('lab_btn')
    A = Art(1200, 377); A.card(P(box(24, 26, 1152, 270, 4)), 5, .76, -.1)
    for x in (192, 400, 600, 792, 984): A.paper(P(ci(x, 278, 68, 18)), CREAM, 4)
    A.card(P(box(12, 292, 1176, 60, 4)), 12, 1.1); A.out('ui_shelf')
def mroom(): # AI部員の部屋：奥の壁に窓・本棚・机を切り抜いて貼った部屋
    W, H = 1200, 700
    for night in (0, 1):
        A = Art(W, H); A.a[:] = 1; fl = 430; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); A.c = card(W, H, .9) * np.where(Y < fl, .98 - .10 * np.exp(-(fl - Y) / 30), 1.05 - .15 * np.exp(-(Y - fl) / 40))[..., None]; A.c *= (1 - .3 * np.exp(-((Y - fl) / 2.4) ** 2))[..., None]
        A.card(P(box(478, 66, 244, 232, 4)), 9, 1.12).paper(P(box(500, 88, 200, 188, 2)), (38, 52, 92) if night else (172, 211, 226), 2)
        if night: A.paper(P(ci(650, 134, 24)), YEL, 2); [A.paper(P(ci(x, y, 5)), CREAM, 1) for x, y in ((532, 122), (576, 164), (612, 112), (548, 214), (668, 208))]
        else: A.paper(P(curve([(518, 236), (530, 208), (562, 206), (582, 186), (618, 204), (650, 208), (660, 236)]) + 'Z'), CREAM, 3).paper(P(ci(654, 128, 24)), YEL, 2)
        A.card(P(box(592, 84, 16, 196, 1)), 4, 1.1).card(P(box(496, 172, 208, 14, 1)), 4, 1.1)
        for sy in (170, 280): # 棚
            x = 112
            for i in range(9):
                bw, bh = int(rng.integers(20, 34)), int(rng.integers(52, 78)); 
                if x + bw > 372: break
                A.paper(P(box(x, sy - bh, bw, bh, 1.5)), [RED, YEL, BLUE, CREAM, (122, 150, 108)][int(rng.integers(5))], 3); x += bw + 4
            A.card(P(box(94, sy, 296, 20, 2)), 7, 1.1)
        for i, (x, y, c) in enumerate(((850, 100, YEL), (948, 88, CREAM), (1036, 116, (250, 214, 222)), (884, 196, CREAM), (990, 204, YEL))): A.paper(P(box(x, y, 78, 74, 4)), c, 3).pen(L([(x + 14, y + 26), (x + 40, y + 23), (x + 62, y + 27)], 4) + L([(x + 14, y + 44), (x + 46, y + 42)], 4)).tape(x + 16, y - 12, 46, 24, 4)
        A.card(P(box(846, 366, 290, 24, 3)), 8, 1.1).card(P(box(872, 392, 28, 92, 2)), 5, .95).card(P(box(1082, 392, 28, 92, 2)), 5, .95).paper(P('M1018 366L1030 300H1070L1082 366Z'), (122, 150, 108), 4).paper(P(box(908, 312, 74, 52, 2)), CREAM, 5)
        A.a[:] = 1
        if night: g = np.exp(-(((X - 610) / 420) ** 2 + ((Y - 330) / 330) ** 2)); A.c = A.c * (np.array([.50, .50, .62]) + g[..., None] * np.array([.24, .22, .16]))
        save('mroom_night' if night else 'mroom_day', A.c, q=80)
def stickers():
    I = dict(like=(RED, '<path d="M12 20s-7-4.5-7-10a4 4 0 017-2.6A4 4 0 0119 10c0 5.5-7 10-7 10z"/>'), spark=((226, 164, 30), '<path d="M12 3a6 6 0 00-3.5 10.9V16h7v-2.1A6 6 0 0012 3z"/><path d="M9 17.4h6v1.6H9zM10 20.2h4v1.4h-4z"/>'), genius=((128, 88, 172), '<path d="M4 18h16l-1.5-9-4.5 4-2-6-2 6-4.5-4z"/>'), same=((92, 146, 84), '<path d="M5 12l4 4 10-10" fill="none" stroke="#fff" stroke-width="3.6"/>'), want=(BLUE, '<path d="M6 8h12l-1 12H7z"/><path d="M9 8a3 3 0 016 0" fill="none" stroke="#fff" stroke-width="1.8"/>'), lol=((232, 126, 48), '<circle cx="8.4" cy="9.6" r="1.7"/><circle cx="15.6" cy="9.6" r="1.7"/><path d="M6.4 13.4Q12 21 17.6 13.4Z"/>'))
    for n, (c, p) in I.items(): A = Art(120, 120); A.paper(P(ci(60, 57, 49)), c, 3); A.paper(f'<g transform="translate(24 21) scale(3)">{p}</g>', CREAM, 1); A.out('stk_' + n, 88)
def meter(): # ひらめき度のメーター（針は画面側で動く。中心 51%,60.7%）
    A = Art(232, 240); cx, cy = 118, 146; A.card(P(ci(116, 118, 106)), 9, 1.05).paper(P(ci(116, 118, 84)), CREAM, 3)
    A.pen(''.join(L([(cx + 74 * math.sin(a), cy - 74 * math.cos(a)), (cx + (58 if i % 2 else 52) * math.sin(a), cy - (58 if i % 2 else 52) * math.cos(a))], 6 if i % 2 else 8) for i in range(7) for a in [math.radians(-60 + i * 20)])); A.out('meter')
def shop(): # 部品屋：棚・値札・敷き紙・ベル・メダル・商人（位置は line_art.py の merchant と同じ）
    A = Art(1100, 189)
    for x in (110, 930): A.card(P(f'M{x} 84H{x + 60}V96L{x + 34} 160H{x + 26}L{x} 96Z'), 6, .84)
    A.card(P(box(16, 34, 1068, 58, 3)), 13, 1.08); A.out('shop_shelf')
    A = Art(360, 197); A.paper(P('M84 14L346 18L343 178L86 180L16 108L17 86Z'), CREAM, 4).hole(P(ci(62, 98, 12)), (120, 92, 60)); A.out('shop_tag')
    A = Art(360, 189); A.paper(P(ci(180, 108, 158, 44)), CREAM, 5); A.out('shop_cushion')
    A = Art(420, 349); A.card(P(ci(210, 292, 178, 32)), 10, 1.05).paper(P('M54 276Q58 112 210 108Q362 112 366 276Q210 306 54 276Z'), YEL, 6).cap(210, 78, 34, RED); m = A.m(L([(104, 214), (122, 164), (164, 138)], 13)); w = np.zeros_like(A.c); w[:] = (255, 243, 205); A.c, A.a = over(A.c, A.a, w, m * .8); A.out('bell')
    A = Art(100, 100); A.paper(P(ci(50, 47, 42)), YEL, 5).pen(L([(50, 30), (50, 64)], 10)); A.out('coin', 88)
    for n, e in (('merchant', 'open'), ('merchant_c', 'shut'), ('merchant_g', 'grin')): # 3枚で紙の形がずれないよう、毎回おなじ乱数
        import craft; craft.rng = globals()['rng'] = np.random.default_rng(11); A = Art(900, 1380)
        A.paper(P(curve([(48, 1210), (66, 1010), (112, 850), (176, 740), (214, 640), (206, 480), (232, 320), (290, 190), (364, 112), (450, 84), (536, 112), (610, 190), (668, 320), (694, 480), (686, 640), (724, 740), (788, 850), (834, 1010), (852, 1210)]) + 'Z'), BLUE, 7)
        A.paper(P(curve([(306, 560), (286, 450), (318, 350), (384, 296), (450, 280), (516, 296), (582, 350), (614, 450), (594, 560), (450, 600)], True)), BLACK, 5)
        for x in (392, 508):
            if e == 'open': A.paper(P(ci(x, 440, 19, 27)), YEL, 2)
            else: A.paper(L([(x - 25, 442), (x, 450), (x + 25, 442)] if e == 'shut' else [(x - 26, 454), (x, 424), (x + 26, 454)], 12), YEL, 2)
        A.paper(P(curve([(290, 506), (370, 528), (450, 516), (530, 528), (610, 506), (640, 640), (622, 760), (540, 838), (450, 858), (360, 838), (278, 760), (260, 640)], True)), CREAM, 7)
        A.pen(L([(320, 610), (400, 642), (510, 632), (580, 604)], 8) + L([(320, 700), (400, 736), (490, 732)], 8))
        A.paper(L([(230, 306), (330, 234), (450, 216), (570, 234), (670, 306)], 34), BLACK, 4)
        for x in (376, 524): A.cap(x, 226, 62, (226, 222, 212)); A.paper(P(ci(x, 224, 40)), (172, 211, 226), 1)
        A.pen(L([(450, 880), (444, 1010), (452, 1190)], 7), np.array([34, 62, 112]), .7)
        A.paper(f'<circle cx="566" cy="932" r="26" fill="none" stroke="#fff" stroke-width="15"/>' + L([(566, 962), (566, 1064), (598, 1064)], 16), YEL, 3)
        A.card(P(box(18, 1200, 864, 142, 4)), 16, 1.06)
        A.paper(P(curve([(146, 1070), (222, 1050), (300, 1084), (372, 1106), (440, 1112), (452, 1134), (424, 1150), (372, 1156), (446, 1168), (452, 1194), (420, 1212), (300, 1222), (200, 1218), (140, 1160)], True)), BLACK, 5)
        A.out(n, 82)
def season(): # 季節の切り紙（部品屋の見本と、部屋の天井からつるす飾りに使う）
    st = lambda x, y, r, k=.46, n=5: 'M' + 'L'.join(f'{x + (r if i % 2 == 0 else r * k) * math.sin(i * math.pi / n):.1f} {y - (r if i % 2 == 0 else r * k) * math.cos(i * math.pi / n):.1f}' for i in range(n * 2)) + 'Z'
    GR = (92, 146, 84); PK = (244, 176, 192); OR = (232, 126, 48); NV = (58, 74, 122); BR = (150, 108, 70); new = lambda: Art(240, 240); c = lambda pts: P(curve(pts, True))
    def ball(): new().paper(P(rd(106, 28, 28, 30, 4)), YEL, 3).paper(P(ci(120, 132, 78)), RED, 5).paper(P('M44 118Q120 146 196 118V146Q120 174 44 146Z'), CREAM, 2).out('d_xmas1')
    def flower(A, x, y, r, col): 
        for i in range(5): a = i * math.tau / 5; A.paper(P(ci(x + r * .56 * math.sin(a), y - r * .56 * math.cos(a), r * .46)), col, 3)
        return A.paper(P(ci(x, y, r * .24)), YEL, 2)
    new().paper(P('M106 176H134V222H106Z'), BR, 4).paper(P('M120 84L204 190H36Z'), GR, 5).paper(P('M120 40L184 128H56Z'), GR, 5).paper(P(st(120, 40, 26)), YEL, 3).cap(92, 162, 9, RED).cap(150, 156, 9, YEL).cap(118, 108, 9, RED).out('d_xmas0'); ball(); new().paper(P(st(120, 124, 92)), YEL, 5).out('d_xmas2')
    new().paper(P(ci(120, 178, 88, 42)), CREAM, 5).paper(P(ci(120, 122, 62, 34)), CREAM, 5).paper(P('M70 88Q50 70 34 84Q56 96 88 98Z') + P('M170 88Q190 70 206 84Q184 96 152 98Z'), GR, 2).paper(P(ci(120, 74, 34, 28)), OR, 4).out('d_ny0'); new().paper(P('M120 30L206 70L190 196L50 196L34 70Z'), RED, 5).paper(P(ci(120, 126, 46)), CREAM, 3).out('d_ny1'); flower(new(), 120, 122, 92, RED).out('d_ny2')
    flower(new(), 120, 124, 96, PK).out('d_sakura0'); new().paper(P('M120 34Q196 96 120 206Q44 96 120 34Z'), PK, 5).out('d_sakura1'); flower(new(), 120, 124, 82, (252, 222, 228)).out('d_sakura2')
    new().paper(P(rd(82, 26, 76, 24, 4)), BLACK, 3).paper(P(ci(120, 122, 74, 80)), RED, 5).pen(''.join(L([(50 + abs(y - 122) * .12, y), (120, y + 10), (190 - abs(y - 122) * .12, y)], 4) for y in (86, 116, 146)), np.array([130, 32, 24]), .7).paper(P(rd(82, 190, 76, 22, 4)), BLACK, 3).out('d_natsu0'); new().paper(L([(120, 150), (120, 220)], 14), WOOD, 3).paper(P(ci(120, 100, 82, 74)), (172, 211, 226), 5).paper(P(ci(120, 100, 26)), RED, 3).out('d_natsu1'); new().paper(P('M160 124L224 76L214 172Z'), OR, 4).paper(P(ci(104, 124, 74, 50)), OR, 5).cap(66, 112, 8, (52, 48, 46)).out('d_natsu2')
    new().paper(P(rd(108, 30, 24, 46, 6)), GR, 4).paper(P(ci(74, 136, 52, 66)) + P(ci(166, 136, 52, 66)), OR, 5).paper(P(ci(120, 138, 54, 72)), OR, 4).paper(P('M66 126L88 92L110 126Z') + P('M130 126L152 92L174 126Z') + P('M62 150Q120 172 178 150Q160 196 120 194Q80 196 62 150Z'), BLACK, 1).out('d_hallo0'); new().paper(P('M120 96L134 74L142 100Q184 62 226 88Q196 106 198 142Q172 126 156 150Q136 142 120 172Q104 142 84 150Q68 126 42 142Q44 106 14 88Q56 62 98 100L106 74Z'), BLACK, 5).cap(108, 116, 6, YEL).cap(132, 116, 6, YEL).out('d_hallo1'); new().paper(P('M48 208V104Q54 34 120 32Q186 34 192 104V208L156 184L120 208L84 184Z'), CREAM, 5).paper(P(ci(96, 104, 12, 18)) + P(ci(144, 104, 12, 18)), BLACK, 1).out('d_hallo2')
    new().paper(P('M150 34A92 92 0 1 0 206 170A76 76 0 0 1 150 34Z'), YEL, 5).out('d_star0'); new().paper(P(st(120, 124, 92)), CREAM, 5).out('d_star1'); new().paper(P(ci(120, 120, 70)), NV, 5).paper(L([(20, 146), (120, 132), (220, 94)], 15), YEL, 3).out('d_star2')
def kake(): # 「ことばのかけら」の世界（games/kakera/img/c_*.webp）。1マス16 → 48ドット
    import craft; keep = craft.OUT; craft.OUT = os.path.dirname(keep.rstrip('/')).replace('/img', '') + '/games/kakera/img/'
    try:
        # 空・雲・丘（横につなぎ目なし。1920×1152＝画面の640×384）
        W, H = 1920, 1152; A = Art(W * 3, H)
        big = lambda f: ''.join(f'<g transform="translate({W * k} 0)">{f}</g>' for k in range(3)); rep = lambda c: np.concatenate([c] * 3, 1)
        A.c[:] = rep(paperface(W, H, (190, 216, 222)) * (1.03 - .05 * np.linspace(0, 1, H)[:, None, None])); A.a[:] = 1
        def hills(y, amp, col, seed, t, step=6):
            q = np.random.default_rng(seed); ph = q.uniform(0, 6.28, 3); f = lambda x: y - amp * (.6 * math.sin(x / W * math.tau * 2 + ph[0]) + .4 * math.sin(x / W * math.tau * 5 + ph[1]) + .12 * math.sin(x / W * math.tau * 13 + ph[2]))
            A.paper(P('M0 1152' + ''.join(f'L{x} {f(x):.1f}' for x in range(0, W * 3 + 1, step * 4)) + f'L{W * 3} 1152Z'), col, t)
        cloud = lambda x, y, s: P(ci(x, y, 62 * s, 40 * s)) + P(ci(x - 58 * s, y + 14 * s, 44 * s, 28 * s)) + P(ci(x + 60 * s, y + 12 * s, 48 * s, 30 * s))
        for x, y, z in ((250, 590, 1), (640, 270, .8), (820, 500, .8), (1290, 640, 1.15), (1560, 330, .9), (1700, 530, .7)): A.pen(big(L([(x, 0), (x, y - 30)], 3)), np.array([120, 140, 146]), .55).paper(big(cloud(x, y, z)), CREAM, 5)
        x, y = 1040, 540; A.pen(big(L([(x, 0), (x, y - 60)], 3)), np.array([120, 140, 146]), .55).paper(big(P(ci(x, y, 62))), YEL, 6)
        hills(904, 62, (170, 196, 178), 3, 6); hills(984, 48, (206, 194, 160), 8, 7); hills(1060, 30, (158, 184, 136), 5, 7)
        save('c_bg', A.c[:, W:W * 2], q=80)
        class S(Art): # 小さい絵：影が四角く切れないように、ふちで消す
            def out(z, n, q=88):
                y, x = np.mgrid[0:z.h, 0:z.w]; e = np.minimum(np.minimum(x, z.w - 1 - x), np.minimum(y, z.h - 1 - y)); z.a = z.a * np.clip(e / 6, 0, 1).reshape(z.a.shape if z.a.ndim == 2 else (z.h, z.w, 1)); super().out(n, q)
        t = lambda w, h: S(w, h)
        t(96, 96).paper(P(box(8, 5, 80, 80, 1.5)), YEL, 6).paper(L([(35, 34), (38, 23), (50, 20), (61, 28), (57, 42), (48, 52)], 9), RED, 0).paper(P(ci(48, 67, 6)), RED, 0).out('c_boxq', 88)
        t(96, 96).card(P(box(8, 5, 80, 80, 1.5)), 6, .86).out('c_boxe', 88)
        # 紙の筒
        A = t(120, 60); A.card(P('M12 10H108V60H12Z'), 0, 1.0); X = np.linspace(-1, 1, 120)[None, :, None]; A.c *= 1.12 - .42 * np.abs(X + .25) ** 2; save('c_tube', A.c, A.a, 86)
        A = t(120, 60); A.card(P('M4 8H116V46H4Z'), 6, 1.12); A.c *= 1.10 - .34 * np.abs(X + .25) ** 2; save('c_tubetop', A.c, A.a, 86)
        A = t(100, 100); A.paper(P(ci(50, 47, 40)), YEL, 6).paper(P(ci(50, 46, 27)), (250, 218, 120), 0).pen(L([(50, 33), (50, 60)], 9)); A.out('c_coin', 88)
        for n, k in (('c_flag0', CREAM), ('c_flag1', RED)): t(108, 192).paper(L([(26, 186), (26, 16)], 9), WOOD, 4).paper(P('M30 18L98 44L30 74Z'), k, 4).out(n, 88)
        # ゴール：本物のアイデアBOX
        i = Image.new('RGB', (300, 330)); B = R + '/img/box/'; a = Image.open(B + 'top.jpg').convert('RGB').resize((300, 116), 1); b = Image.open(B + 'front.jpg').convert('RGB').resize((300, 214), 1); i.paste(a, (0, 0)); i.paste(b, (0, 116))
        A = Art(330, 352); m = np.zeros((352, 330), np.float32); m[8:338, 15:315] = 1; mm = shape(330, 352, [(30, 8), (300, 8), (315, 124), (315, 338), (15, 338), (15, 124)]); f = np.zeros((352, 330, 3), np.float32); f[8:338, 15:315] = arr(i) * 1.06; f[338:] = f[336]; A.lay(m * mm, f, 6); A.out('c_goal', 86)
        # 地面の面と、段ボールの切り口
        save('c_card', card(512, 512, .9, KRAFT * 1.0), q=80)
        # 走る部員：1コマずつ白いふちをつけて、印刷して切り抜いた紙に
        G_ = R + '/games/kakera/img/'
        for n, k in (('gear', 8), ('memo', 8), ('radio', 8), ('mendo', 4)):
            src = Image.open(G_ + f'spr_{n}.webp').convert('RGBA'); fw = src.width / k; cw, chh = int(fw) + 14, src.height + 12; o = Image.new('RGBA', (cw * k, chh))
            for j in range(k):
                fr = src.crop((round(j * fw), 0, round((j + 1) * fw), src.height)); c = Image.new('RGBA', (cw, chh)); c.paste(fr, ((cw - fr.width) // 2, 6)); al = np.asarray(c)[..., 3] > 90; d = al.copy()
                for dx in range(-4, 5):
                    for dy in range(-4, 5):
                        if dx * dx + dy * dy <= 18: d |= np.roll(np.roll(al, dx, 1), dy, 0)
                rim = np.zeros((chh, cw, 4), np.uint8); rim[..., :3] = 253, 250, 243; rim[..., 3] = d * 255; q = Image.fromarray(rim); q.alpha_composite(c); o.paste(q, (j * cw, 0))
            o.save(G_ + f'c_{n}.webp', quality=88, method=6); print(n, o.size)
    finally: craft.OUT = keep
def tc(): # 出勤カードの打刻機（時計の中心 335,212 は line_art.py と同じ。針は画面側で動く）
    A = Art(700, 1064); A.card(P('M590 372L640 344V976L590 1006Z'), 6, .80).card(P(box(136, 34, 398, 340, 5)), 12, 1.1).card(P(box(58, 362, 544, 640, 5)), 16)
    A.paper(P(ci(335, 212, 138)), CREAM, 6).pen(ticks(335, 212, 128, 12, 3))
    A.paper(P(box(132, 520, 398, 180, 4)), RED, 6).hole(P(rd(176, 586, 310, 40, 6))).paper(P('M222 432L440 428L438 610H226Z'), CREAM, 4).pen(L([(254, 476), (330, 470), (406, 474)], 7) + L([(254, 520), (360, 516)], 7))
    A.tape(28, 800, 210, 72, -3).cap(430, 846, 34, YEL).cap(516, 846, 34, BLUE)
    for x in (104, 482): A.card(P(box(x, 1002, 76, 34, 2)), 7, .72)
    A.out('tc_rec')
def goods(): # 部品屋の道具・家具・封ろう（季節の飾りと同じ切り紙）
    GR = (92, 146, 84); GD = (70, 118, 72); PK = (244, 176, 192); OR = (232, 126, 48); BR = (150, 108, 70); SKY = (172, 211, 226)
    new = lambda: Art(240, 240); c = lambda pts: P(curve(pts, True))
    pol = lambda x, y, r, k, n: 'M' + 'L'.join(f'{x + (r if i % 2 == 0 else r * k) * math.sin(i * math.pi / n):.1f} {y - (r if i % 2 == 0 else r * k) * math.cos(i * math.pi / n):.1f}' for i in range(n * 2)) + 'Z'
    # 家具
    A = new().card(P(box(48, 164, 128, 54, 3)), 8, 1.02).paper(P(ci(112, 158, 66, 15)), BLACK, 3).paper(P(ci(112, 156, 17, 5)), RED, 1).paper(L([(166, 152), (182, 128), (160, 110)], 11), BLACK, 3)
    A.paper(P(curve([(168, 118), (150, 124), (112, 112), (52, 108), (38, 62), (66, 20), (110, 44), (150, 88)], True)), YEL, 5).paper(P(curve([(48, 104), (38, 62), (62, 22), (76, 60), (70, 98)], True)), (206, 150, 40), 2).paper(P(ci(112, 194, 9)), CREAM, 2).out('fu_gramo')
    A = new().card(P(box(66, 200, 108, 22, 2)), 6).paper(P('M78 40H162L170 62A84 80 0 1 1 70 62Z'), (222, 238, 243), 4).paper(P('M41 118H199A80 78 0 0 1 41 118Z'), (116, 178, 208), 1).paper(L([(76, 188), (70, 160), (80, 140)], 8), GR, 1)
    A.paper(P(curve([(88, 146), (112, 128), (138, 132), (150, 146), (138, 160), (112, 164)], True)), OR, 3).paper(P('M146 146L176 126L172 146L176 168Z'), OR, 3).paper(P(ci(106, 143, 4)), BLACK, 1).paper(P(box(72, 36, 96, 14, 2)), CREAM, 3).out('fu_fish')
    g = 'M' + 'L'.join(f'{120 + r * math.cos(a):.1f} {112 + r * math.sin(a):.1f}' for i in range(8) for d, r in ((-.27, 48), (-.17, 68), (.17, 68), (.27, 48)) for a in [i * math.tau / 8 + d]) + 'Z'
    new().card(P(box(64, 178, 20, 42, 2)), 6, .9).card(P(box(156, 178, 20, 42, 2)), 6, .9).card(P(box(26, 26, 188, 164, 4)), 10, 1.05).paper(P(box(38, 38, 164, 140, 3)), BLACK, 3).paper(P(g), YEL, 4).paper(P(ci(120, 112, 21)), BLACK, 1).out('fu_neon')
    A = new().card(P(box(40, 136, 22, 84, 2)), 6, .86).card(P(box(178, 136, 22, 84, 2)), 6, .86).card(P(box(22, 118, 196, 24, 3)), 9, 1.1)
    for x, y, w, h, k in ((40, 96, 84, 22, RED), (48, 74, 74, 22, BLUE), (42, 52, 78, 22, YEL)): A.paper(P(box(x, y, w, h, 2)), k, 3).paper(P(box(x + w - 14, y + 5, 12, h - 9, 1)), CREAM, 1)
    A.paper(L([(176, 114), (184, 84), (166, 62)], 9), BLACK, 3).paper(P(ci(178, 116, 22, 7)), BLACK, 3).paper(P('M134 78L150 38L186 52L178 92Z'), GR, 4).out('fu_desk')
    A = new()
    for d, k in (((120, 150, 58, 60), GD), ((120, 150, 186, 58), GD), ((120, 150, 120, 26), GR), ((120, 150, 30, 112), GR), ((120, 150, 212, 110), GR)):
        x0, y0, x1, y1 = d; n = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / n, (y1 - y0) / n; f = lambda t, s: (x0 + (x1 - x0) * t - uy * s, y0 + (y1 - y0) * t + ux * s)
        A.paper(P(curve([f(0, 4), f(.35, 20), f(.7, 22), f(1, 0), f(.7, -22), f(.35, -20), f(0, -4)], True)), k, 4).pen(L([f(.15, 0), f(.8, 0)], 3), np.array([44, 84, 48], np.float32), .6)
    A.paper(P('M76 156H164L152 222H88Z'), RED, 6).paper(P(box(68, 144, 104, 22, 2)), (222, 92, 74), 4).out('fu_plant')
    A = new().card(P('M58 40L172 40L178 128L196 146V220H48V146L62 128Z'), 9, 1.04).paper(P(box(62, 24, 112, 28, 3)), RED, 4).paper(P(box(72, 62, 92, 66, 3)), BLACK, 3).paper(P(ci(100, 95, 11)), YEL, 1).paper(P(box(124, 88, 24, 10, 1)), CREAM, 1)
    A.paper(L([(84, 164), (80, 146)], 6), WOOD, 2).cap(79, 142, 9, RED).cap(124, 158, 8, YEL).cap(146, 158, 8, BLUE).cap(168, 158, 8, RED).hole(P(box(104, 184, 34, 10, 1))).out('fu_arcade')
    A = new().paper(L([(30, 218), (30, 46)], 15), BR, 5).paper(L([(210, 218), (210, 46)], 15), BR, 5)
    for y in (108, 122, 136): A.pen(L([(30, 74), (66, y)], 3.5) + L([(210, 74), (174, y)], 3.5), CREAM)
    A.paper(P(curve([(70, 118), (92, 108), (112, 118), (108, 142), (82, 146), (66, 136)], True)), YEL, 5).paper(P('M60 104C74 176 166 176 180 104L186 112C176 202 64 202 54 112Z'), BLUE, 6).out('fu_hammock')
    new().paper(P(ci(150, 214, 50, 11)), BLACK, 4).paper(L([(150, 210), (154, 70), (120, 28), (84, 46)], 10), BLACK, 4).pen(L([(84, 46), (84, 74)], 4)).paper(P(pol(84, 116, 52, .48, 5)), YEL, 5).out('fu_star')
    # 道具
    A = new()
    for x, y, k in ((74, 84, YEL), (164, 98, BLUE), (112, 168, RED)): A.paper(P(f'M{x - 26} {y}L{x - 60} {y - 24}L{x - 56} {y + 26}Z') + P(f'M{x + 26} {y}L{x + 60} {y - 24}L{x + 56} {y + 26}Z'), CREAM, 3).paper(P(ci(x, y, 33)), k, 5).paper(L([(x - 14, y - 12), (x - 3, y - 18)], 6), CREAM, 0)
    A.out('tl_gift')
    tk = lambda x, y, w, h: f'M{x} {y}H{x + w}V{y + h * .34:.0f}A{h * .16:.0f} {h * .16:.0f} 0 0 0 {x + w} {y + h * .66:.0f}V{y + h}H{x}V{y + h * .66:.0f}A{h * .16:.0f} {h * .16:.0f} 0 0 0 {x} {y + h * .34:.0f}Z'
    new().paper(f'<g transform="rotate(-14 120 100)">{P(tk(30, 50, 176, 92))}</g>', YEL, 5).paper(f'<g transform="rotate(6 120 140)">{P(tk(32, 94, 180, 94))}</g>', RED, 6).paper(f'<g transform="rotate(6 120 140)">{P(pol(108, 141, 28, .46, 5))}{"".join(P(box(170, y, 6, 11, 0)) for y in (104, 124, 144, 164))}</g>', CREAM, 2).out('tl_ticket')
    a0 = 'M162 76A62 62 0 1 0 182 128'; new().paper(P(box(44, 22, 152, 194, 3)), CREAM, 5).paper(f'<path d="{a0}" transform="translate(12 24) scale(.9)" fill="none" stroke="#fff" stroke-width="20"/>' + P('M182 60L186 120L132 104Z'), RED, 3).out('tl_redraw')
    new().paper(P(box(52, 44, 136, 156, 2)), CREAM, 4).paper(P(rd(36, 26, 168, 28, 13)), WOOD, 5).paper(P(rd(36, 186, 168, 28, 13)), WOOD, 5).paper(L([(98, 98), (104, 78), (128, 76), (142, 94), (126, 114), (120, 134)], 15), RED, 2).paper(P(ci(120, 160, 10)), RED, 2).out('tl_odai')
    A = new()
    for x, y in ((86, 96), (152, 88), (120, 136)):
        A.paper(P(ci(x, y, 44)), (214, 160, 92), 6)
        for dx, dy in ((-16, -12), (12, -18), (18, 10), (-8, 14)): A.paper(P(ci(x + dx, y + dy, 6)), (92, 58, 38), 1)
    A.paper(P(ci(120, 186, 98, 24)), CREAM, 7).paper(P(ci(120, 183, 70, 13)), (232, 226, 212), 1).out('tl_aff')
    # 封ろう（本物と同じ、まるくて縁がゆがんだ形）
    for n, k in dict(red=RED, blue=BLUE, green=GD, black=BLACK, gold=(214, 162, 48)).items():
        import craft; craft.rng = globals()['rng'] = np.random.default_rng(5); A = Art(128, 128); e = curve([(64 + r * math.cos(i * math.tau / 12), 60 + r * math.sin(i * math.tau / 12)) for i, r in enumerate((54, 51, 54, 50, 53, 55, 51, 54, 50, 54, 52, 50))], True)
        A.paper(P(e), k, 5).paper(P(ci(64, 61, 37)), tuple(v * .82 for v in k), 0).paper(P(pol(64, 62, 25, .48, 5)), tuple(min(255, v * 1.12 + 22) for v in k), 2).out('seal_' + n, 88)
if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(); PG = b.new_page(); which = sys.argv[1:] or ['lab', 'cab', 'birth', 'mroom', 'stickers', 'meter', 'shop', 'season', 'goods', 'tc', 'kake']
        for w in which: globals()[w]()
        b.close()
