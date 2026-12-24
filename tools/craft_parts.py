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
if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(); PG = b.new_page(); which = sys.argv[1:] or ['lab', 'cab', 'birth', 'mroom', 'stickers', 'meter']
        for w in which: globals()[w]()
        b.close()
