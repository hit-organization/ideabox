#!/usr/bin/env python3
"""アイデア大冒険：自分で建てる建物（8つ × 3段階）と、建てると走る道に出てくる物の絵。
  python3 tools/bouken_tate.py   # games/bouken/img/t_{名前}{1..3}.webp ほか。atlas.json の tate に大きさと明るい面を書く
絵は「明るい所で見た色」。明るい面（窓・看板）は LIT に四角で覚えておき、夜はゲーム側でそこだけ明るくする。
"""
import json, math, random
import numpy as np
from PIL import Image
from bouken_art import new, save, h, mix, OL, OUT
WH, BK = h('ffffff'), (0, 0, 0, 255)
LIT = {}
class T:
    """下から積む建物。y は地面が0で上がマイナス"""
    def __init__(s, n, w, hh): s.n, s.w, s.h = n, w, hh; s.im, s.d = new(w, hh); s.lit = []
    def r(s, x, y, w, hh, c, lit=0):
        s.d.rectangle((x, s.h + y, x + w - 1, s.h + y + hh - 1), fill=h(c) if isinstance(c, str) else c)
        if lit: s.lit.append([x, y, w, hh])
    def p(s, pts, c, ol=None): s.d.polygon([(x, s.h + y) for x, y in pts], fill=h(c), outline=ol)
    def e(s, x, y, w, hh, c, ol=None): s.d.ellipse((x, s.h + y, x + w - 1, s.h + y + hh - 1), fill=h(c), outline=ol)
    def l(s, x, y, x1, y1, c, w=1): s.d.line((x, s.h + y, x1, s.h + y1), fill=h(c) if isinstance(c, str) else c, width=w)
    def wall(s, x, y, w, hh, c, step=0):
        """壁：左に光、右に影、横板か、れんが"""
        a = h(c); s.r(x, y, w, hh, a); s.r(x, y, 2, hh, mix(a, WH, .35)); s.r(x + w - 4, y, 4, hh, mix(a, BK, .22))
        if step:
            for k in range(step, hh, step): s.l(x + 2, y + k, x + w - 5, y + k, mix(a, BK, .12))
        s.l(x, y + hh - 1, x + w - 1, y + hh - 1, mix(a, BK, .35))
    def win(s, x, y, w, hh, c='ffe9ac', fr='f7efdc', bar=1):
        s.r(x - 2, y - 2, w + 4, hh + 4, fr); s.r(x - 2, y + hh + 1, w + 4, 2, mix(h(fr), BK, .3)); s.r(x, y, w, hh, c, 1); s.l(x + 1, y + hh - 2, x + w // 2, y + 1, mix(h(c), WH, .6))
        if bar: s.r(x + w // 2 - 1, y, 1, hh, fr); s.r(x, y + hh // 2, w, 1, fr)
    def roof(s, x, y, w, hh, c, over=5):
        a = h(c); s.p([(x - over, y), (x + hh // 2, y - hh), (x + w - hh // 2, y - hh), (x + w + over, y)], c)
        for k in range(4, hh, 5): t = k / hh; s.l(x - over + (hh // 2 + over) * (1 - t), y - hh + k, x + w + over - (hh // 2 + over) * (1 - t), y - hh + k, mix(a, BK, .2))
        s.l(x + hh // 2, y - hh, x + w - hh // 2, y - hh, mix(a, WH, .5)); s.r(x - over, y, w + over * 2, 3, mix(a, BK, .38))
    def awn(s, x, y, w, a, b, hh=11):
        """しま模様の日よけ"""
        n = max(3, w // 11); q = w / n
        for i in range(n): c = a if i % 2 == 0 else b; X = x + i * q; s.p([(X, y), (X + q, y), (X + q, y + hh - 3), (X, y + hh - 3)], c); s.d.pieslice((X, s.h + y + hh - 8, X + q - 1, s.h + y + hh + 1), 0, 180, fill=h(c))
        s.l(x, y, x + w - 1, y, mix(h(a), WH, .55)); s.r(x, y + hh + 1, w, 2, (20, 14, 20, 70))
    def door(s, x, w=14, hh=28, c='8a5a3a'):
        s.r(x - 2, -hh - 2, w + 4, hh + 2, 'f7efdc'); s.r(x, -hh, w, hh, c); s.r(x + 2, -hh + 3, w - 4, hh // 2 - 3, 'ffe9ac', 1); s.r(x + w - 4, -hh // 2 + 2, 2, 2, 'ffd76a')
    def end(s): save(s.im, 't_' + s.n); LIT[s.n] = dict(w=s.w, h=s.h, lit=s.lit)

def face(s, x, y, c, b):
    """窓から顔を出す犬"""
    s.p([(x, y + 5), (x + 2, y - 2), (x + 6, y + 2)], c); s.p([(x + 15, y + 5), (x + 13, y - 2), (x + 9, y + 2)], c); s.r(x + 1, y + 1, 14, 12, c); s.r(x + 3, y + 7, 10, 6, b); s.r(x + 4, y + 4, 2, 3, OL); s.r(x + 10, y + 4, 2, 3, OL); s.r(x + 7, y + 7, 3, 2, OL); s.r(x + 7, y + 10, 3, 3, 'e8637c')
DOG = [('d98f45', 'fff0d6'), ('f1e8dc', 'ffffff'), ('4a3d44', 'e8c49a')]
def inu(L):
    s = T(f'inu{L}', 86, [56, 94, 132][L - 1]); WL = ['f0c987', '9fd0c8', 'f2a99a']; RF = 'c9503c'
    for i in range(L):
        y = -i * 38; s.wall(9 + i * 3, y - 38, 68 - i * 6, 38, WL[i], 7); s.r(24, y - 28, 38, 28 if i == 0 else 22, 'f7efdc'); s.r(26, y - 26, 34, 26 if i == 0 else 18, '4a3428'); s.r(26, y - 26, 34, 5, '6b4a36')
        s.lit.append([26, y - 26, 34, 18]); face(s, 35, y - 22, *DOG[i]); i and s.r(22, y - 4, 42, 4, 'b9804c')
    s.roof(9 + (L - 1) * 3, -38 * L, 68 - (L - 1) * 6, 15, RF, 6)
    x, y = 43, -38 * L - 9; s.e(x - 4, y, 9, 7, 'fff6df'); [s.e(x - 6 + k * 4, y - 3 - (k in (1, 2)), 3, 4, 'fff6df') for k in range(4)]; s.end()
def wheel(s, cx, cy, r, c='3a4a5c', sp='c9d3da'):
    for k in range(6): a = k * math.pi / 6 + .2; s.l(cx - math.cos(a) * r, cy - math.sin(a) * r, cx + math.cos(a) * r, cy + math.sin(a) * r, sp)
    for w in range(max(2, r // 7)): s.d.ellipse((cx - r + w, s.h + cy - r + w, cx + r - w, s.h + cy + r - w), outline=h(c if w else '222a36'))
    s.e(cx - 2, cy - 2, 5, 5, 'f0a63a')
def bike(s, x, y, c):
    wheel(s, x + 7, y - 7, 6); wheel(s, x + 29, y - 7, 6); s.l(x + 7, y - 7, x + 13, y - 16, c, 2); s.l(x + 13, y - 16, x + 25, y - 16, c, 2); s.l(x + 25, y - 16, x + 17, y - 6, c, 2); s.l(x + 17, y - 6, x + 7, y - 7, c, 2); s.l(x + 24, y - 21, x + 29, y - 7, c, 2); s.r(x + 10, y - 18, 7, 2, OL); s.r(x + 22, y - 22, 6, 2, OL)
def chari(L):
    s = T(f'chari{L}', 104, [66, 104, 142][L - 1]); s.wall(6, -54, 92, 54, 'e8dcc4', 9); s.r(12, -34, 56, 30, 'f7efdc'); s.r(14, -32, 52, 26, 'ffedb8', 1); bike(s, 20, -7, 'd9503f'); s.door(76); s.awn(8, -48, 88, '2f7f8f', 'fff6df')
    if L > 1: s.wall(12, -92, 80, 38, 'f2b56a', 8); s.win(22, -84, 16, 18); s.win(66, -84, 16, 18); wheel(s, 52, -75, 10)
    if L < 3: s.roof(6 + (L > 1) * 6, -54 if L == 1 else -92, 92 - (L > 1) * 12, 12, '3f5f78')
    if L == 1: wheel(s, 52, -58, 8)
    if L == 3: s.r(10, -96, 84, 5, '3f5f78'); s.r(10, -96, 84, 1, '8fb0c8'); s.r(49, -112, 6, 17, '6b7885'); wheel(s, 52, -118, 23, 'd9503f', 'fff0c0'); s.lit.append([28, -142, 48, 48])
    s.end()
BL = ['ea5b5b', 'f7b53c', '5ab0e0', '7cc27a', 'f08cb0', 'fff3dc']
def ball(s, x, y, c, r=8):
    a = h(c); s.e(x - r, y - r, r * 2 + 1, r * 2 + 3, c); s.d.arc((x - r, s.h + y - r, x + r, s.h + y + r + 2), -30, 120, fill=mix(a, BK, .25)); s.e(x - r // 2 - 1, y - r // 2 - 1, max(3, r // 2), max(3, r // 2), mix_hex(c)); s.p([(x - 2, y + r + 4), (x, y + r + 1), (x + 2, y + r + 4)], c)
def mix_hex(c): return '%02x%02x%02x' % mix(h(c), WH, .65)[:3]
def fusen(L):
    s = T(f'fusen{L}', 92, [98, 134, 148][L - 1]); q = 40 + (L > 1) * 24
    B = [(26, 18, 0), (44, 26, 1), (62, 16, 2), (35, 34, 4), (54, 38, 3)] + ([(16, 30, 5), (72, 30, 0), (44, 46, 2)] if L > 1 else [])
    for x, y, c in B: s.l(46, -q, x, -q - y, '7a6a5a')
    if L == 3: s.l(30, -q, 34, -q - 34, '7a6a5a'); s.l(62, -q, 58, -q - 34, '7a6a5a')
    s.wall(12, -40, 68, 40, 'f6d9e0', 0); [s.r(x, -40, 6, 39, 'f3b8c6') for x in range(18, 76, 13)]; s.r(16, -30, 32, 20, 'f7efdc'); s.r(18, -28, 28, 16, 'ffedb8', 1); s.r(14, -11, 36, 4, 'c98a5a'); s.door(58, 14, 27, 'd9607a'); s.awn(10, -40, 72, 'ea5b5b', 'fff6df', 9)
    if L > 1: s.wall(20, -64, 52, 24, 'fff0d2'); s.win(30, -58, 10, 11); s.win(52, -58, 10, 11)
    s.roof(12 + (L > 1) * 8, -q, 68 - (L > 1) * 16, 9, '5a9fc8', 4)
    if L < 3: [ball(s, x, -q - y - 8, BL[c]) for x, y, c in B]
    else:
        s.e(12, -146, 68, 66, 'ea5b5b')
        for k, c in enumerate(['fff3dc', 'ea5b5b', 'f7b53c', 'ea5b5b', 'fff3dc']): w = [58, 44, 30, 16, 4][k]; s.e(46 - w // 2, -146, w, 66, c)
        s.p([(24, -90), (68, -90), (56, -76), (36, -76)], 'c94848'); s.r(38, -75, 16, 9, 'b9804c'); s.r(38, -75, 16, 2, 'e6b87e'); s.lit.append([14, -146, 64, 66])
        for x, y, c in ((10, 18, 1), (82, 20, 2), (6, 36, 3), (86, 40, 4)): s.l(46, -q, x, -q - y, '7a6a5a'); ball(s, max(8, min(83, x)), -q - y, BL[c], 7)
    s.end()
def star(s, cx, cy, r, c, c2, n=10):
    for k in range(n): a = k / n * 6.283; s.l(cx + math.cos(a) * r * .35, cy + math.sin(a) * r * .35, cx + math.cos(a) * r, cy + math.sin(a) * r, c if k % 2 else c2, 2); s.e(round(cx + math.cos(a) * r) - 1, round(cy + math.sin(a) * r) - 1, 3, 3, c2)
    s.e(cx - 2, cy - 2, 5, 5, 'fff6df')
def tube(s, x, y, w=13, hh=24, c='c9503c'):
    a = h(c); s.r(x, y - hh, w, hh, a); s.r(x, y - hh, 3, hh, mix(a, WH, .4)); s.r(x + w - 3, y - hh, 3, hh, mix(a, BK, .3)); s.r(x - 1, y - hh, w + 2, 3, 'f7d68a'); s.r(x + 2, y - hh, w - 4, 1, OL); s.r(x - 1, y - 8, w + 2, 3, 'f7d68a')
def hanabi(L):
    s = T(f'hanabi{L}', 104, [64, 100, 146][L - 1]); s.wall(6, -48, 70, 48, '7a4f3a', 6); s.r(12, -34, 42, 24, 'f7efdc'); s.r(14, -32, 38, 20, 'ffe2a0', 1); [s.r(x, -32, 1, 20, '8a5a3a') for x in range(20, 52, 8)]; s.r(58, -30, 14, 30, '2f3f78'); star(s, 65, -18, 5, 'ffd76a', 'ff8a6a', 8); s.r(6, -43, 70, 5, 'f7d68a')
    if L > 1: s.wall(14, -86, 56, 38, '8a5a40', 6); s.win(22, -76, 12, 16, 'ffe2a0'); s.win(50, -76, 12, 16, 'ffe2a0'); s.roof(6, -48, 70, 8, '34405e', 4)
    s.roof(14 if L > 1 else 6, -86 if L > 1 else -48, 56 if L > 1 else 70, 13, '34405e', 6)
    if L == 3: s.r(40, -112, 5, 15, '5a4a4a'); s.e(20, -146, 45, 45, '1d2348'); s.lit.append([20, -146, 45, 45]); star(s, 42, -124, 19, 'ff8a6a', 'ffd76a', 12)
    for i in range(L): tube(s, 82 - (i == 1) * 0 + [0, 11, -3][i] * (L > 1), 0, 11, [30, 22, 16][i], ['c9503c', '2f6f9a', '5a8f5f'][i])
    s.end()
def camera(s, x, y, w):
    hh = int(w * .66); s.r(x, y - hh, w, hh, '3a3f4c'); s.r(x, y - hh, w, 2, '8a93a6'); s.r(x, y - hh, 2, hh, '6b7488'); s.r(x, y - hh + hh // 4, w, 3, 'd9a24a'); s.r(x + w // 6, y - hh - w // 9, w // 4, w // 9 + 1, '555c6c'); s.r(x + w - w // 4, y - hh + 2, w // 6, hh // 6, 'fff6cf')
    r = int(hh * .36); cx, cy = x + w // 2, y - hh // 2 + 2; s.e(cx - r - 2, cy - r - 2, r * 2 + 5, r * 2 + 5, 'c9d0dc'); s.e(cx - r, cy - r, r * 2 + 1, r * 2 + 1, '1c2434'); s.e(cx - r + 3, cy - r + 3, r * 2 - 5, r * 2 - 5, '3f78b8'); s.e(cx - r // 2, cy - r // 2 - 1, max(3, r // 2), max(3, r // 2), 'd6f0ff')
def shashin(L):
    s = T(f'shashin{L}', 88, [80, 116, 146][L - 1]); f = [52, 90, 90][L - 1]
    s.wall(8, -52, 72, 52, 'c9d8d0', 0); [s.l(10, y, 75, y, 'b3c6bd') for y in range(-46, 0, 6)]; s.r(14, -38, 34, 26, 'f7efdc'); s.r(16, -36, 30, 22, 'ffedb8', 1); [s.r(x, y, 8, 9, c) for x, y, c in ((19, -33, 'e08a6a'), (33, -33, '6a9fc8'), (26, -24, '8fbf6c'))]; s.door(57, 15, 32, '7a4f5a'); s.r(4, -52, 80, 5, '8a4f5a'); s.r(4, -52, 80, 1, 'd99aa4')
    if L > 1: s.wall(12, -90, 64, 38, 'dfe8e0'); s.win(20, -82, 14, 20); s.win(54, -82, 14, 20); s.r(8, -90, 72, 5, '8a4f5a'); s.r(8, -90, 72, 1, 'd99aa4')
    camera(s, *[(28, -f, 32), (24, -f, 38), (6, -f, 76)][L - 1]); s.end()
def suberi(L):
    s = T(f'suberi{L}', 122, [68, 104, 140][L - 1]); H = [44, 78, 110][L - 1]
    for x in (12, 42): s.r(x, -H, 5, H, 'd9503f'); s.r(x, -H, 1, H, 'ff9a7a'); s.r(x + 4, -H, 1, H, '9a3428')
    [s.l(17, -y, 41, -y - 22, 'f7b53c', 2) or s.l(41, -y, 17, -y - 22, 'e09a2e', 2) for y in range(4, H - 22, 26)]
    [s.r(6, -y, 8, 2, 'fff3dc') for y in range(6, H, 7)]; s.r(5, -H, 2, H, 'c9c0b0')
    s.r(8, -H, 44, 4, 'f7d68a'); s.r(8, -H - 14, 2, 14, 'fff3dc'); s.r(50, -H - 14, 2, 14, 'fff3dc'); s.r(8, -H - 14, 44, 2, 'fff3dc'); s.p([(4, -H - 14), (30, -H - 23), (56, -H - 14)], '3f9fb8'); s.l(4, -H - 14, 30, -H - 23, 'a9e0ea')
    X = lambda t: 50 + 68 * t; Y = lambda t: -H + (H - 7) * (1 - (1 - t) ** 1.9)
    for i in range(140): t = i / 139; x, y = X(t), Y(t); q = int(6 + 5 * (1 - t) * (L > 1)); s.r(int(x), int(y), 2, q, '5ab0e0'); s.r(int(x), int(y), 2, 2, 'bfe8f8'); s.r(int(x), int(y) + q - 1, 2, 2, '3a78a8')
    if L > 1: s.r(82, int(Y(.5)) + 6, 4, -int(Y(.5)) - 6, 'c9c0b0')
    if L == 3: [s.lit.append([a, -b, 7, 7]) or s.e(a, -b, 7, 7, 'ffe08a') for a, b in ((27, 98), (27, 64), (27, 30))]; s.r(29, -140, 2, 8, 'fff3dc'); s.p([(31, -140), (44, -137), (31, -134)], 'ea5b5b')
    s.end()
def clock(s, x, y, r): s.e(x - r, y - r, r * 2 + 1, r * 2 + 1, '3f4a50'); s.e(x - r + 2, y - r + 2, r * 2 - 3, r * 2 - 3, 'fffaf0'); s.lit.append([x - r, y - r, r * 2, r * 2]); s.l(x, y, x, y - r + 4, OL); s.l(x, y, x + r // 2, y + r // 3, OL)
def eki(L):
    s = T(f'eki{L}', 118, [70, 88, 146][L - 1]); x0 = 6 if L > 1 else 18; w = 106 if L > 1 else 82
    s.wall(x0, -46, w, 46, 'b5674a', 0)
    for r_, y in enumerate(range(-42, 0, 5)): s.l(x0 + 2, y, x0 + w - 5, y, '9a5540'); [s.l(x, y, x, y + 4, '9a5540') for x in range(x0 + 4 + r_ % 2 * 5, x0 + w - 6, 10)]
    s.r(x0, -46, w, 4, 'f3e6cc'); s.r(x0, -5, w, 5, 'd8cbb0'); s.r(48, -36, 22, 36, 'f3e6cc'); s.r(51, -33, 16, 33, 'ffedb8', 1); s.r(58, -33, 2, 33, 'f3e6cc')
    [s.win(x, -34, 11, 18) for x in ((28, 80) if L == 1 else (13, 31, 77, 95))]
    s.roof(x0, -46, w, 15, '4f6a72', 5)
    if L < 3: s.p([(40, -46), (59, -64 - (L > 1) * 8), (78, -46)], 'f3e6cc'); s.p([(36, -46), (59, -68 - (L > 1) * 9), (82, -46), (78, -46), (59, -63 - (L > 1) * 9), (40, -46)], '4f6a72'); clock(s, 59, -52 - (L > 1) * 2, 6 + (L > 1) * 2)
    else: s.wall(44, -118, 30, 74, 'b5674a', 5); s.r(42, -118, 34, 5, 'f3e6cc'); s.r(42, -86, 34, 3, 'f3e6cc'); clock(s, 59, -100, 11); s.win(54, -78, 10, 16); s.p([(40, -118), (59, -144), (78, -118)], '4f6a72'); s.l(40, -118, 59, -144, '8fb0b8'); s.r(58, -146, 2, 5, 'ffd76a')
    s.end()
def fish(s, x, y, c, k=1): s.e(x, y, 9, 6, c); s.p([(x + (0 if k > 0 else 8), y + 3), (x - 4 * k + (0 if k > 0 else 8), y), (x - 4 * k + (0 if k > 0 else 8), y + 6)], c); s.r(x + (6 if k > 0 else 2), y + 2, 1, 1, OL)
def aqua(L):
    s = T(f'aqua{L}', 118, [64, 100, 140][L - 1])
    def tank(x, y, w, hh): s.r(x - 2, y - 2, w + 4, hh + 4, 'dff4f8'); s.r(x, y, w, hh, '2f9cc6', 1); s.r(x, y, w, 4, '8fe3ee'); s.l(x + 4, y + hh - 4, x + 14, y + 6, 'a9ecf4'); s.r(x, y + hh - 4, w, 4, 'efe0b0')
    s.wall(4, -56, 110, 56, '3f78a8'); s.r(4, -56, 110, 4, 'dff4f8'); tank(12, -46, 58, 32); fish(s, 22, -38, 'ffd24a'); fish(s, 44, -30, 'f47b4a', -1); fish(s, 52, -40, 'fff0fa'); s.r(80, -36, 24, 36, 'dff4f8'); s.r(83, -33, 18, 33, 'c8f4fa', 1); s.r(91, -33, 2, 33, 'dff4f8'); [s.d.arc((6 + i * 12, s.h - 10, 17 + i * 12, s.h + 2), 180, 360, fill=h('8fd0ea')) for i in range(6)]
    if L > 1: s.wall(14, -90, 90, 34, '4f8fc0'); s.r(14, -90, 90, 4, 'dff4f8'); tank(22, -80, 74, 18); fish(s, 34, -74, '7cc27a'); fish(s, 58, -72, 'ffd24a', -1); fish(s, 76, -75, 'f08cb0')
    y = [-56, -90, -90][L - 1]; b, t, w = '3f6f94', '7fb0d0', 'e4f4f8'
    if L == 1: fish(s, 52, -64, 'f47b4a')
    if L == 2: fish(s, 50, -99, 'ffd24a'); s.r(54, -93, 2, 3, 'dff4f8')
    if L == 3: s.e(26, -128, 66, 38, b); s.e(30, -112, 58, 22, w); s.e(28, -128, 62, 28, b); s.l(38, -126, 78, -126, t, 2); s.p([(30, -112), (12, -130), (22, -132), (28, -124), (30, -136), (38, -122)], b); s.r(78, -114, 3, 3, OL); s.l(84, -106, 90, -108, OL); [s.e(60 + a, -140 + c, 4, 5, 'a9ecf4') for a, c in ((0, 4), (-7, 1), (7, 1), (0, 0))]; s.lit.append([14, -140, 78, 50])
    s.end()

def things():
    """走る道に出てくる物"""
    rows = []
    for c, b in DOG:
        cs = []
        for k in range(4):
            im, d = new(28, 20); y = [0, -1, 0, 1][k]; f = [((3, 7), (18, 22)), ((6, 9), (16, 18)), ((8, 4), (22, 17)), ((5, 8), (17, 20))][k]
            for a in f:
                for x in a: d.rectangle((x, 13 + y, x + 2, 18 - (k == 1)), fill=h(c)); d.rectangle((x, 17 - (k == 1), x + 2, 18 - (k == 1)), fill=h(b))
            d.rectangle((4, 7 + y, 20, 14 + y), fill=h(c)); d.rectangle((6, 13 + y, 19, 14 + y), fill=h(b)); d.arc((-1, 0 + y + k % 2, 7, 9 + y + k % 2), 90, 330, fill=h(c), width=3)
            d.rectangle((16, 3 + y, 25, 11 + y), fill=h(c)); d.polygon([(16, 4 + y), (17, -1 + y), (20, 3 + y)], fill=h(c)); d.polygon([(21, 3 + y), (24, -1 + y), (25, 4 + y)], fill=h(c)); d.rectangle((21, 8 + y, 27, 11 + y), fill=h(b)); d.rectangle((26, 7 + y, 27, 8 + y), fill=OL); d.rectangle((21, 5 + y, 22, 6 + y), fill=OL); d.rectangle((15, 10 + y, 21, 11 + y), fill=h('d9503f'))
            cs.append(np.array(im))
        rows.append(np.concatenate(cs, 1))
    save(Image.fromarray(np.concatenate(rows, 0)), 'inu')
    cs = []
    for k in range(2):
        s = T('x', 44, 28); wh = lambda x: (wheel(s, x, -9, 8), k and s.l(x - 5, -9, x + 5, -9, 'ffffff')); wh(9); wh(34); a = 'd9503f'
        s.l(9, -9, 16, -19, a, 2); s.l(16, -19, 30, -19, a, 2); s.l(30, -19, 21, -8, a, 2); s.l(21, -8, 9, -9, a, 2); s.l(29, -25, 34, -9, a, 2); s.r(12, -21, 8, 3, OL); s.r(26, -27, 9, 2, OL); s.r(36, -24, 4, 4, 'fff3c4'); cs.append(np.array(s.im))
    save(Image.fromarray(np.concatenate(cs, 1)), 'chari')
    cs = []
    for c in BL[:4]: s = T('x', 24, 40); s.l(12, -13, 11, 0, 'b9a890'); ball(s, 12, -26, c, 11); cs.append(np.array(s.im))
    save(Image.fromarray(np.concatenate(cs, 1)), 'fusen')
    s = T('x', 34, 30); s.r(2, -6, 30, 6, '6b4a36'); s.r(2, -6, 30, 1, 'b9804c'); tube(s, 8, -4, 18, 26); star(s, 17, -13, 5, 'ffd76a', 'fff3dc', 8); save(s.im, 'tutu')
    s = T('x', 34, 58); s.l(17, -30, 6, 0, '8a5a3a', 3); s.l(17, -30, 28, 0, '6b4327', 3); s.l(17, -30, 17, 0, '7a4f33', 2); camera(s, 1, -26, 32); save(s.im, 'kamera')
    # 工事中の囲い（つぎに建つ場所）
    s = T('x', 66, 34); [s.r(x, -26, 4, 26, 'b9804c') for x in (4, 31, 58)]
    for y in (-24, -13):
        s.r(0, y, 66, 7, 'f7c832')
        for x in range(-6, 66, 14): s.p([(max(0, x), y), (min(65, x + 7), y), (max(0, min(65, x + 3)), y + 6), (max(0, x - 4), y + 6)], '33291f')
    s.e(29, -34, 8, 9, 'ff9a4a'); s.e(31, -32, 3, 3, 'fff0c0'); save(s.im, 'kouji')

    # 上の数字のとなりの小さい家
    s = T('x', 18, 17); s.r(2, -9, 14, 9, 'fff3dc'); s.p([(0, -9), (8, -17), (9, -17), (17, -9)], 'ea6a4a'); s.r(7, -6, 4, 6, '8a5a3a'); save(s.im, 'ie')

def tate():
    for f in (inu, chari, fusen, hanabi, shashin, suberi, eki, aqua):
        for L in (1, 2, 3): f(L)
    things(); return LIT
if __name__ == '__main__':
    p = OUT / 'atlas.json'; m = json.loads(p.read_text()); m['tate'] = tate(); p.write_text(json.dumps(m)); print('ok', len(LIT))
