#!/usr/bin/env python3
"""綱引きの舞台（背景）を、手描きのドット絵として組み立てる。AIの絵は使わない。
神・AI部員と同じドットの大きさで表示する（tug.json の stage.rows / cols）。

  python3 tools/stage_px.py 01      # 海の神殿（ポセイドン）→ games/chioden/tug/stage_01.webp
"""
import sys, json, time, math, random, pathlib
import numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'games/chioden/tug'
W, H = 320, 100
HOR = 60            # 床の奥のはし（ここから下が床）
FEET = 88           # キャラの足を置く行
C = {
 'ol': (26, 18, 16),
 'n0': (10, 14, 32), 'n1': (16, 24, 52), 'n2': (24, 38, 76), 'n3': (34, 54, 100),
 'c1': (40, 58, 102), 'c2': (64, 86, 134), 'c3': (110, 132, 176),
 's0': (12, 34, 74), 's1': (20, 58, 112), 's2': (36, 94, 162), 'f1': (178, 210, 238), 'f2': (238, 248, 255),
 'r0': (20, 30, 58), 'r1': (30, 44, 80),
 'p0': (54, 60, 80), 'p1': (104, 112, 134), 'p2': (150, 158, 178), 'p3': (200, 206, 220),
 'g0': (130, 90, 26), 'g1': (206, 156, 52), 'g2': (255, 214, 110),
 'k0': (70, 80, 104), 'k1': (112, 122, 146), 'k2': (146, 156, 178), 'k3': (176, 186, 204),
}

def build(gid):
    rnd = random.Random(7)
    a = np.zeros((H, W, 3), np.uint8)
    put = lambda y, x, k: (0 <= y < H and 0 <= x < W) and a.__setitem__((y, x), C[k])
    # 空：4段の色を、さかい目だけ市松模様でまぜる
    bands = [(0, 'n0'), (14, 'n1'), (28, 'n2'), (42, 'n3')]
    for y in range(HOR):
        k = [b for b in bands if y >= b[0]][-1][1]
        for x in range(W): put(y, x, k)
    for by, bk in bands[1:]:                       # さかい目：1行は市松、その上の行はまばらに
        for x in range(W):
            if (x + by) % 2 == 0: put(by - 1, x, bk)
            if x % 4 == (by % 4): put(by - 2, x, bk)
    # 雲：大きなかたまりをいくつか（上のふちを明るく）
    for cx, cy, r in [(40, 18, 16), (66, 14, 12), (110, 22, 14), (200, 12, 15), (232, 20, 12), (280, 16, 18), (150, 8, 10)]:
        for y in range(cy - r, cy + r // 2):
            for x in range(cx - 2 * r, cx + 2 * r):
                d = ((x - cx) / (2 * r)) ** 2 + ((y - cy) / r) ** 2
                bump = .18 * math.sin(x * .35 + cx)
                if d < 1 + bump and y < cy + r // 3:
                    put(y, x, 'c1' if y < cy + r // 6 else 'n3')
                    if d > .7 and y < cy: put(y, x, 'c2')
                    if d > .85 and y < cy - r // 2: put(y, x, 'c3')
    # 海：荒い波の線と白いしぶき
    for y in range(44, HOR):
        for x in range(W):
            k = 's0' if y < 49 else 's1'
            w = math.sin(x * .09 + y * 1.3) + .6 * math.sin(x * .23 - y)
            if w > 1.0: k = 's2'
            if w > 1.38: k = 'f1'
            if w > 1.5 and (x + y) % 3: k = 'f2'
            put(y, x, k)
    # 遠くの島と遺跡（影だけ）
    for x0, x1, top in [(4, 74, 40), (228, 306, 38)]:
        for x in range(x0, x1):
            t = (x - x0) / (x1 - x0); h = int(top + 7 * abs(t - .5) * 2)
            for y in range(h, 52): put(y, x, 'r0' if y > h else 'r1')
    for ax in (24, 44, 250, 272):
        for y in range(30, 40):
            put(y, ax, 'r1'); put(y, ax + 1, 'r1'); put(y, ax + 10, 'r1'); put(y, ax + 11, 'r1')
        for x in range(ax - 1, ax + 13): put(29, x, 'r1'); put(28, x, 'r1')
    # 床：石だたみ。奥は暗く手前は明るい。たての目地は中央の一点へ集まる
    rows = [HOR, 62, 65, 69, 74, 80, 87, 95, H]
    for i in range(len(rows) - 1):
        for y in range(rows[i], rows[i + 1]):
            k = ['k1', 'k1', 'k2', 'k2', 'k3', 'k3', 'k3', 'k3'][i]
            for x in range(W): put(y, x, k)
    for y in rows[1:-1]:
        for x in range(W): put(y, x, 'k0')
    for y in range(HOR, H):
        t = (y - HOR) / (H - HOR)
        for j in range(-12, 13):
            if j == 0: continue
            x = int(160 + j * (10 + 34 * t))
            put(y, x, 'k0')
    # 手前の床に少しだけ明るい石（光の反射）
    for _ in range(14):
        y = rnd.randrange(HOR + 20, H); x = rnd.randrange(W)
        if a[y, x].tolist() != list(C['k0']): put(y, x, 'p3')
    for y in range(HOR, H):
        put(y, 0, 'k0')
    # 金の線（中央）：奥は細く、手前は太い
    for y in range(HOR, H):
        t = (y - HOR) / (H - HOR); hw = 1 + int(t * 2.6)
        for x in range(160 - hw, 160 + hw):
            put(y, x, 'g1')
        put(y, 160 - hw, 'g0'); put(y, 160 + hw - 1, 'g0')
        if y % 3 == 0: put(y, 160 - hw + 1, 'g2')
    # 柱：金の柱頭、たての溝、台座。床の奥のはしに立つ
    for px, pw, top in [(20, 16, 4), (96, 12, 14), (212, 12, 14), (284, 16, 4)]:
        x0 = px; x1 = px + pw
        for y in range(top + 5, HOR - 3):
            for x in range(x0, x1):
                r = x - x0
                k = 'p1'
                if r in (0, pw - 1): k = 'p0'
                elif r % 3 == 1: k = 'p2'
                elif r % 3 == 0: k = 'p0' if r > pw * .7 else 'p1'
                if r == 2: k = 'p3'
                put(y, x, k)
        for y in range(top, top + 5):              # 柱頭：石の板と金の帯
            for x in range(x0 - 2, x1 + 2):
                k = 'p2' if y < top + 2 else ('g1' if y < top + 4 else 'g0')
                if y == top + 2 and (x - x0) % 3 == 0: k = 'g2'
                put(y, x, k)
        for y in range(HOR - 3, HOR + 1):          # 台座
            for x in range(x0 - 2, x1 + 2): put(y, x, 'p2' if y < HOR - 1 else 'p0')
        for y in range(top, HOR + 1):               # ふちどり
            put(y, x0 - 3, 'ol'); put(y, x1 + 2, 'ol')
        for x in range(x0 - 3, x1 + 3): put(top - 1, x, 'ol')
    im = Image.fromarray(a)
    im.resize((W * 8, H * 8), Image.NEAREST).save(OUT / f'stage_{gid}.webp', lossless=True)
    jp = OUT / 'tug.json'; j = json.loads(jp.read_text())
    k = str(int(gid)); j.setdefault(k, {'id': gid, 's': {}})
    j[k]['stage'] = dict(v=int(time.time()), hand=1, rows=H, cols=W, feet=round(FEET / H, 4), mid=.5,
                         sky='#%02x%02x%02x' % C['n0'], floor='#%02x%02x%02x' % C['k3'])
    jp.write_text(json.dumps(j, ensure_ascii=False, indent=1)); print('ok stage', gid)

if __name__ == '__main__':
    build(sys.argv[1])
