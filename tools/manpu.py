#!/usr/bin/env python3
"""綱引きで神の頭の上に出す「マンガの記号」（漫符）を、手描きのドット絵で作る。顔のアップの代わりに、神の気持ちを見た目で伝える。
  0 汗（焦り） 1 怒りマーク（必死） 2 びっくり（!!） 3 キラッ（余裕・勝ち誇る） 4 目まわり（負け） 5 湯気（ふんばり）
  1つ16×16ドット・2コマ。games/chioden/tug/manpu.webp（8倍、横に 記号×2コマ）
  python3 tools/manpu.py
"""
import pathlib
import numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
P = {'0': (26, 18, 16), 'b': (70, 150, 230), 'h': (170, 220, 255), 'w': (255, 255, 255), 'r': (226, 48, 40), 'R': (255, 120, 100),
     'y': (255, 214, 64), 'Y': (255, 246, 190), 'o': (214, 150, 30), 's': (236, 240, 246), 'S': (176, 186, 204)}
N = 16

def cell(rows, ox=0, oy=0):
    a = np.zeros((N, N, 4), np.uint8)
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.' and 0 <= y + oy < N and 0 <= x + ox < N: a[y + oy, x + ox] = P[c] + (255,)
    return a

def stamp(a, rows, ox, oy):
    b = cell(rows, ox, oy); m = b[..., 3] > 0; a[m] = b[m]; return a

DROP = ["..0..", ".0h0.", "0hhb0", "0hbb0", "0bbb0", ".000."]
VEIN = ["..00...00..", ".0RR0.0RR0.", "0Rr0...0rR0", "0r0.....0r0", "...........", "0r0.....0r0", "0rr0...0rr0", ".0rr0.0rr0.", "..00...00.."]
BANG = ["0000.0000", "0YY0.0YY0", "0yy0.0yy0", "0yy0.0yy0", "0yo0.0yo0", ".00...00.", ".........", "0yy0.0yy0", "0000.0000"]
STAR = ["...0...", "..0Y0..", ".0YwY0.", "0YwwwY0", ".0YwY0.", "..0Y0..", "...0..."]
TINY = ["..0..", ".0y0.", "0yYy0", ".0y0.", "..0.."]
PUFF = [".000..", "0sss0.", "0ssSs0", ".0sSS0", "..000."]

def build():
    icons = []
    # 0 汗：しずくが2つ、すべり落ちる
    icons.append([stamp(stamp(np.zeros((N, N, 4), np.uint8), DROP, 3, 2), DROP, 9, 6),
                  stamp(stamp(np.zeros((N, N, 4), np.uint8), DROP, 3, 4), DROP, 9, 9)])
    # 1 怒りマーク：ぴくぴく（大きさが変わる）
    icons.append([cell(VEIN, 2, 3), cell([r.replace("R", "r") for r in VEIN], 3, 2)])
    # 2 びっくり：!! が上下にはねる
    icons.append([cell(BANG, 3, 4), cell(BANG, 3, 2)])
    # 3 キラッ：大きい星と小さい星
    icons.append([stamp(cell(STAR, 4, 4), TINY, 11, 0), stamp(cell(STAR, 4, 5), TINY, 0, 10)])
    # 4 目まわり：小さな星が頭のまわりを回る
    icons.append([stamp(stamp(stamp(np.zeros((N, N, 4), np.uint8), TINY, 0, 7), TINY, 6, 2), TINY, 11, 8),
                  stamp(stamp(stamp(np.zeros((N, N, 4), np.uint8), TINY, 3, 2), TINY, 11, 3), TINY, 6, 10)])
    # 5 湯気：ぽっぽっと上へ
    icons.append([stamp(stamp(np.zeros((N, N, 4), np.uint8), PUFF, 2, 9), PUFF, 8, 4),
                  stamp(stamp(np.zeros((N, N, 4), np.uint8), PUFF, 3, 7), PUFF, 9, 1)])
    strip = np.concatenate([f for ic in icons for f in ic], 1)
    Image.fromarray(strip).resize((strip.shape[1] * 8, N * 8), Image.NEAREST).save(ROOT / 'games/chioden/tug/manpu.webp', lossless=True)
    print('ok', len(icons))

if __name__ == '__main__':
    build()
