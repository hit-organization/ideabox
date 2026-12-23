#!/usr/bin/env python3
"""AI部員（gear / memo / radio）の綱引きのコマを、元のドット絵（img/char_*.webp、32×32ドット）から組み立てる。
AIの絵は使わない。元の色とドットをそのまま使い、体を傾ける・足を踏んばる・腕を綱に伸ばす、をドット単位で作る。

  python3 tools/aibu_tug.py          # games/chioden/tug/{gear,memo,radio}_{pull,yank,slip,win,lose}.webp と tug.json
  python3 tools/aibu_tug.py --sheet  # 確認用の一覧（tests/out/aibu_tug_sheet.png）も出す
"""
import json, sys, time, pathlib
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'games/chioden/tug'
SC = 8                      # 1ドット＝8px（元の絵と同じ）
CW, CH = 42, 34             # 1コマのドット数
FLOOR = CH - 2              # 足の裏（塗り）の行
OL = (26, 18, 16, 255)      # ふちどりの色（元の絵と同じ）
ROPE = [(232, 196, 130, 255), (184, 140, 76, 255), (122, 86, 40, 255)]
DUST = [(214, 206, 192, 255), (168, 160, 148, 255)]

# 部員ごとの元の絵のつくり（32×32の座標）
CHAR = {
 'gear':  dict(leg=28, L=3, feet=(10, 19), arm=(7, 21, 9, 25), cut=[(6, 20, 9, 26), (22, 20, 25, 26)], limb='ecf', rope=10, face=(8, 17)),
 'memo':  dict(leg=28, L=3, feet=(10, 19), arm=(4, 13, 6, 18), cut=[(3, 12, 6, 19), (25, 12, 28, 19)], limb='bcd', rope=10, face=(9, 19)),
 'radio': dict(leg=25, L=4, feet=(8, 20), arm=(1, 13, 3, 17), cut=[(0, 12, 3, 18), (27, 6, 31, 18)], limb='679', rope=10, face=(7, 16)),
}

def grid(name):
    a = np.asarray(Image.open(ROOT / f'img/char_{name}.webp').convert('RGBA').resize((32, 32), Image.NEAREST)).copy()
    a[a[..., 3] < 128] = 0
    a[a[..., 3] >= 128, 3] = 255
    return a

def is_ol(p): return p[3] and abs(int(p[0]) - 26) < 6 and abs(int(p[1]) - 18) < 6 and abs(int(p[2]) - 16) < 6

def outline(layer):
    """色のある所のまわり（上下左右）の透明な所を、ふちどりの色にする（元の絵と同じ4方向のふち）"""
    h, w = layer.shape[:2]
    fill = (layer[..., 3] > 0) & ~np.array([[is_ol(layer[y, x]) for x in range(w)] for y in range(h)])
    out = layer.copy()
    for y in range(h):
        for x in range(w):
            if layer[y, x, 3]: continue
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < h and 0 <= xx < w and fill[yy, xx]:
                    out[y, x] = OL; break
    return out

def over(dst, src, ox=0, oy=0):
    h, w = src.shape[:2]
    for y in range(h):
        for x in range(w):
            if src[y, x, 3]:
                X, Y = x + ox, y + oy
                if 0 <= X < dst.shape[1] and 0 <= Y < dst.shape[0]: dst[Y, X] = src[y, x]

def palette(g, name):
    """元の絵の中で、手足に使われている3色（明・中・暗）を取り出す"""
    c = CHAR[name]; x0, y0, x1, y1 = c['arm']
    cols = {}
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            p = tuple(int(v) for v in g[y, x])
            if p[3] and not is_ol(p): cols[p] = cols.get(p, 0) + 1
    cs = sorted(cols, key=lambda p: -sum(p[:3]))
    return cs[0], cs[len(cs) // 2], cs[-1]

def parts(name):
    g = grid(name); c = CHAR[name]; limb = palette(g, name)
    body = g.copy()
    for (x0, y0, x1, y1) in c['cut']:               # 元の腕をとる（体の色は残す）
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                p = tuple(int(v) for v in body[y, x])
                if p[3] and (is_ol(p) or p in limb): body[y, x] = 0
    body[c['leg']:] = 0                               # 足は自分で描く
    x0, y0, x1, y1 = c['arm']                         # 元の腕を横向きにして、綱を握る腕に使う
    arm = g[y0:y1 + 1, x0:x1 + 1].copy()
    arm[[[is_ol(arm[y, x]) for x in range(arm.shape[1])] for y in range(arm.shape[0])]] = 0
    arm = np.rot90(arm, -1).copy()                    # 肩が左、手が右
    return body, arm, limb

def leg(layer, hip, hy, foot, limb, toe, floor=FLOOR):
    """腰（hip, hy）から床（foot）まで、4ドット幅の足。いちばん下は靴（つま先を1ドット出す）"""
    L, M, D = limb
    n = floor - hy
    for i in range(n + 1):
        y = hy + i; t = i / max(1, n); cx = round(hip + (foot - hip) * t)
        row = [L, L, M, D] if y < floor else [M, D, D, D]
        for k, col in enumerate(row): layer[y, cx - 2 + k] = col
        if y == floor:
            layer[y, cx + 2 if toe > 0 else cx - 3] = D

def rope(layer, x0, x1, y, phase=0):
    """ねじれた綱（2ドットの太さ）"""
    for x in range(x0, x1):
        k = (x + phase) % 3
        layer[y, x] = ROPE[0] if k < 2 else ROPE[1]
        layer[y + 1, x] = ROPE[1] if k else ROPE[2]

def shear(body, lean, pivot, face):
    """体を、腰を軸に傾ける。行ごとに左右へずらすので、ドットはつぶれない。顔の行はひとかたまりで動かす（目がずれないように）"""
    out = np.zeros_like(body)
    for y in range(body.shape[0]):
        yy = (face[0] + face[1]) / 2 if face[0] <= y <= face[1] else y
        dx = int(round(lean * (pivot - yy)))
        for x in range(body.shape[1]):
            if body[y, x, 3] and 0 <= x + dx < body.shape[1]: out[y, x + dx] = body[y, x]
    return out

# 動き：lean＝体の傾き（−で後ろへ反る）, bx＝体の左右, by＝しゃがみ（＋で下）, fb/ff＝後ろ足/前足の位置, dust＝土ぼこり, up＝綱を持ち上げる
POSES = {
 'pull':  [dict(lean=-.16, bx=0, by=0, fb=-2, ff=5), dict(lean=-.22, bx=-1, by=1, fb=-3, ff=5),
           dict(lean=-.18, bx=0, by=0, fb=-2, ff=6), dict(lean=-.24, bx=-1, by=1, fb=-3, ff=6)],
 'yank':  [dict(lean=-.26, bx=-1, by=1, fb=-3, ff=5), dict(lean=-.34, bx=-3, by=2, fb=-6, ff=3, dust=1),
           dict(lean=-.32, bx=-4, by=1, fb=-6, ff=2, dust=1), dict(lean=-.24, bx=-2, by=0, fb=-4, ff=4)],
 'slip':  [dict(lean=-.08, bx=1, by=0, fb=0, ff=6), dict(lean=.04, bx=3, by=0, fb=2, ff=8, dust=2),
           dict(lean=.10, bx=4, by=1, fb=3, ff=9, dust=2), dict(lean=-.06, bx=2, by=0, fb=1, ff=7)],
 'win':   [dict(lean=-.12, bx=0, by=-2, fb=-1, ff=3, up=2, air=1), dict(lean=-.18, bx=0, by=0, fb=-2, ff=4),
           dict(lean=-.10, bx=0, by=-2, fb=-1, ff=3, up=2, air=1), dict(lean=-.18, bx=0, by=0, fb=-2, ff=4)],
 'lose':  [dict(lean=.10, bx=2, by=0, fb=2, ff=7, dust=2), dict(lean=.18, bx=3, by=1, fb=3, ff=8, dust=2),
           dict(lean=.24, bx=4, by=2, fb=4, ff=8, dust=1), dict(lean=.28, bx=4, by=3, fb=4, ff=8)],
}

def frame(name, P, body, arm, limb, i):
    c = CHAR[name]; f = np.zeros((CH, CW, 4), np.uint8)
    OX = 6                                            # 元の絵の左はしを置く位置
    hy = c['leg'] + (FLOOR - (c['leg'] + c['L'] - 1)) # 足の付け根の行（立っているとき）
    oy = hy - c['leg'] + P['by']
    if P.get('air'): oy += 0                          # 飛び上がり：体も足も上へ
    lift = -P['by'] if P.get('air') else 0
    # 足（体の後ろ）
    legs = np.zeros_like(f)
    fx0, fx1 = c['feet']
    hipL, hipR = OX + P['bx'] + fx0 + 2, OX + P['bx'] + fx1 + 2
    hrow = c['leg'] + oy
    fl = FLOOR - lift
    leg(legs, hipL, hrow, OX + fx0 + 2 + P['fb'], limb, -1 if P['fb'] < 0 else 1, fl)
    leg(legs, hipR, hrow, OX + fx1 + 2 + P['ff'], limb, 1, fl)
    over(f, outline(legs))
    # 体
    sh = shear(body, P['lean'], c['leg'], c['face'])
    big = np.zeros_like(f); over(big, sh, OX + P['bx'], oy)
    over(f, outline(big))
    # 綱と腕
    ry = FLOOR - c['rope'] + P['by'] - P.get('up', 0)
    cols = np.where(big[ry - 1:ry + 3, :, 3].any(0))[0]
    bl, br = (cols.min(), cols.max()) if len(cols) else (OX + 8, OX + 24)
    top = np.zeros_like(f)
    rope(top, max(0, bl - 3), CW, ry, phase=i)
    top = outline(top); top[:, CW - 1] = np.where(top[:, CW - 1, 3:4] > 0, top[:, CW - 1], 0)
    over(f, top)
    ah = arm.shape[0]
    armL = np.zeros_like(f); over(armL, arm, (bl + br) // 2 - 1, ry - ah // 2)   # 奥の手：体の前で握る
    over(f, outline(armL))
    armR = np.zeros_like(f); over(armR, arm, br - 1, ry - ah // 2)               # 手前の手：体の右で握る
    over(f, outline(armR))
    # 土ぼこり
    d = P.get('dust', 0)
    if d:
        fx = OX + fx1 + 2 + P['ff'] + (3 if d == 2 else -14)
        for k, (dx, dy) in enumerate([(0, 0), (2, -1), (-2, -1), (1, -2), (4, -1)][:3 + i % 3]):
            X, Y = fx + dx * (1 if d == 2 else -1), FLOOR + dy
            if 0 <= X < CW: f[Y, X] = DUST[k % 2]
    rx = CW                                            # 綱の右はし＝ゲームの綱につなぐ点
    return f, (rx / CW, (ry + 1) / CH)

def build(sheet=False):
    j = json.loads((OUT / 'tug.json').read_text()) if (OUT / 'tug.json').exists() else {}
    v = int(time.time())
    rows = []
    for name in CHAR:
        body, arm, limb = parts(name)
        ent = dict(id=name, w=CW * SC, h=CH * SC, rows=CH, v=v, s={})
        for st, poses in POSES.items():
            fr, rp = [], []
            for i, P in enumerate(poses):
                a, r = frame(name, P, body, arm, limb, i); fr.append(a); rp.append([round(r[0], 4), round(r[1], 4)])
            strip = np.concatenate(fr, 1)
            Image.fromarray(strip).resize((strip.shape[1] * SC, CH * SC), Image.NEAREST).save(OUT / f'{name}_{st}.webp', lossless=True)
            ent['s'][st] = dict(n=len(fr), rope=rp)
            rows.append(strip)
        # 足もと（立ち位置）：最初のコマの、体のまん中
        ent["ax"] = round((6 + 16) / CW, 4)
        j[name] = ent
    (OUT / 'tug.json').write_text(json.dumps(j, ensure_ascii=False, indent=1))
    if sheet:
        bg = (52, 56, 70, 255)
        S = np.concatenate([np.concatenate([r, np.zeros((CH, 2, 4), np.uint8)], 1) for r in rows[:]], 0) if False else None
        gap = 2
        H = len(rows) * (CH + gap); W = rows[0].shape[1]
        canvas = Image.new('RGBA', (W, H), bg)
        for k, r in enumerate(rows): canvas.alpha_composite(Image.fromarray(r), (0, k * (CH + gap)))
        (ROOT / 'tests/out').mkdir(exist_ok=True)
        canvas.resize((W * 4, H * 4), Image.NEAREST).save(ROOT / 'tests/out/aibu_tug_sheet.png')
    print('ok', ', '.join(f'{n}:{len(j[n]["s"])}' for n in CHAR))

if __name__ == '__main__':
    build('--sheet' in sys.argv)
