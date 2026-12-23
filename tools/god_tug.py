#!/usr/bin/env python3
"""神の綱引きのコマを、手描きのドット絵（tools/god_px/神の番号.txt）から組み立てる。AIの絵は使わない。
AI部員（tools/aibu_tug.py）と同じしくみ・同じドットの大きさで、体を傾ける・足を踏んばる・腕で綱を握る。

  python3 tools/god_tug.py 01            # games/chioden/tug/01_{pull,heave,yanked,down,gloat}.webp と tug.json
  python3 tools/god_tug.py 01 --sheet    # 確認用の一覧（tests/out/god_tug_01.png）も出す
"""
import sys, json, time, pathlib
import numpy as np
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import aibu_tug as A

ROOT = A.ROOT; OUT = A.OUT; SC = A.SC
CW, CH = 62, 54
FLOOR = CH - 2
OX = 0                           # 体の絵（左に12ドットのすき間つき）の左はしを置く位置
PADL = 12
LEGROW, L, FEET, ROPEUP = 37, 4, (11 + 12, 24 + 12), 11
FACE = (0, 21)                    # 王冠〜口：ひとかたまりで傾ける

# ゲームの状態 → 部員と同じ動き（綱は右へ引く向きで作ってから左右反転する）
MAP = {'pull': 'pull', 'heave': 'yank', 'yanked': 'slip', 'down': 'lose', 'gloat': 'win'}

def load(gid):
    pal, rows, arm, sect = {}, [], [], 'body'
    for line in (ROOT / f'tools/god_px/{gid}.txt').read_text().splitlines():
        if line.startswith('#'):
            if 'arm' in line: sect = 'arm'
            continue
        if '=' in line and len(line.split('=')[0].strip()) == 1:
            k, v = line.split('='); pal[k.strip()] = tuple(int(x) for x in v.split(',')) + (255,); continue
        if line.strip(): (arm if sect == 'arm' else rows).append(line)
    def arr(lines, mirror):
        if mirror: lines = [l.ljust(20, '.') + l.ljust(20, '.')[::-1] for l in lines]
        w = max(len(l) for l in lines); a = np.zeros((len(lines), w, 4), np.uint8)
        for y, l in enumerate(lines):
            for x, c in enumerate(l):
                if c != '.': a[y, x] = pal[c]
        return a
    body = arr(rows, True)
    # 右目も、ひとみを右（綱の方）に向ける
    for y in (11, 12):
        body[y, 22:26] = pal['e']; body[y, 26:28] = pal['0']
    # 背中の三叉槍（体の後ろ＝綱と反対の左）
    TOP = 10                                          # 三叉槍は頭より上に出す
    back = np.zeros((body.shape[0] + TOP, body.shape[1], 4), np.uint8); g, G, q = pal['g'], pal['G'], pal['q']
    for y in range(0, 4):
        for x in (1, 4, 7): back[y, x] = g if y else G
        back[y, 5 if y else 4] = G if y else g
    back[0, 1] = back[0, 7] = 0
    back[4, 1:9] = G; back[5, 2:8] = q
    for y in range(6, back.shape[0]): back[y, 4] = g; back[y, 5] = G
    pad = lambda a: np.concatenate([np.zeros((a.shape[0], PADL, 4), np.uint8), a], 1)   # 傾けたとき左へはみ出さないように
    body, back = pad(body), pad(back)
    armA = arr(arm, False)
    armA = np.rot90(armA, -1).copy()
    limb = (pal['s'], pal['S'], pal['k'])
    return body, back, armA, limb, pal

# 表情：顔のドットを描きかえる（左半分を書けば右へ反転してうつす。ひとみは両方とも綱の方＝右）
#   0余裕 1必死（元の絵） 2焦り 3驚き 4悔しい 5勝ち誇る
EXPR = {
 0: dict(rows={9: (12, 'JJJJJJ'), 10: (12, 'ssssss'), 16: (15, '0wwww'), 17: (15, 'w0000'), 18: (15, 'wwwww')}),
 1: dict(rows={}),
 2: dict(rows={9: (12, 'sssJJJ'), 10: (12, 'JJJsss'), 16: (15, 'wwwww'), 17: (15, 'w0w0w'), 18: (15, 'ww0w0')}, sweat=1),
 3: dict(rows={8: (12, 'JJJJJ'), 9: (12, 'ssssss'), 10: (12, 'seeees'), 11: (12, 'seeees'), 12: (12, 'seeees'), 13: (12, 'Sssss'),
               16: (15, 'wwww0'), 17: (15, 'www0n'), 18: (15, 'wwww0')}, pupil=(11, 12, 15)),
 4: dict(rows={9: (12, 'ssJJJs'), 10: (12, 'sssJJJ'), 11: (12, 's000ss'), 12: (12, 'sss000'), 13: (12, 'Ssssss')}, nopupil=1),
 5: dict(rows={9: (12, 'JJJJss'), 10: (12, 'ssssss'), 11: (12, 's0000s'), 16: (15, '0wwww'), 17: (15, 'e0000'), 18: (15, 'w0eee')}),
}

def express(body, pal, k):
    b = body[:, PADL:].copy(); E = EXPR[k]   # 左のすき間をのぞいた40ドット幅で描きかえる
    for y, (x0, t) in E['rows'].items():
        for i, c in enumerate(t):
            b[y, x0 + i] = pal[c]; b[y, 39 - (x0 + i)] = pal[c]
    if 'pupil' in E:
        y0, y1, x = E['pupil']
        for y in range(y0, y1 + 1):
            for xx in (x, x + 1): b[y, xx] = pal['0']; b[y, xx + 10] = pal['0']
    elif 'nopupil' not in E and any(y in E['rows'] for y in (11, 12)):
        for y in (11, 12):
            if y in E['rows'] and '0' in E['rows'][y][1]: continue
            b[y, 16:18] = pal['0']; b[y, 26:28] = pal['0']
    if E.get('sweat'):
        b[6, 31] = pal['h']; b[7, 30:33] = pal['h']; b[8, 30:33] = pal['h']; b[8, 31] = pal['e']; b[9, 31] = pal['h']
    out = body.copy(); out[:, PADL:] = b
    return out

def frame(P, body, back, arm, limb, i):
    f = np.zeros((CH, CW, 4), np.uint8)
    hy = FLOOR - L + 1
    oy = hy - LEGROW + P['by']
    lift = -P['by'] if P.get('air') else 0
    legs = np.zeros_like(f)
    A.leg(legs, OX + P['bx'] + FEET[0] + 2, LEGROW + oy, OX + FEET[0] + 2 + P['fb'], limb, -1 if P['fb'] < 0 else 1, FLOOR - lift)
    A.leg(legs, OX + P['bx'] + FEET[1] + 2, LEGROW + oy, OX + FEET[1] + 2 + P['ff'], limb, 1, FLOOR - lift)
    bk = np.zeros_like(f); A.over(bk, A.shear(back, P['lean'], LEGROW + 10, (FACE[0] + 10, FACE[1] + 10)), OX + P['bx'], oy - 10)
    A.over(f, A.outline(bk))
    A.over(f, A.outline(legs))
    big = np.zeros_like(f); A.over(big, A.shear(body, P['lean'], LEGROW, FACE), OX + P['bx'], oy)
    A.over(f, A.outline(big))
    ry = FLOOR - ROPEUP + P['by'] - P.get('up', 0)
    cols = np.where(big[ry - 1:ry + 3, :, 3].any(0))[0]
    bl, br = (cols.min(), cols.max()) if len(cols) else (OX + 10, OX + 30)
    top = np.zeros_like(f); A.rope(top, max(0, bl - 3), CW, ry, phase=i); top = A.outline(top)
    top[:, CW - 1] = np.where(top[:, CW - 1, 3:4] > 0, top[:, CW - 1], 0)
    A.over(f, top)
    ah = arm.shape[0]
    for ax0 in ((bl + br) // 2 - 2, br - 1):
        a = np.zeros_like(f); A.over(a, arm, ax0, ry - ah // 2); A.over(f, A.outline(a))
    d = P.get('dust', 0)
    if d:
        fx = OX + FEET[1] + 2 + P['ff'] + (3 if d == 2 else -20)
        for k, (dx, dy) in enumerate([(0, 0), (2, -1), (-2, -1), (1, -2), (4, -1)][:3 + i % 3]):
            X, Y = fx + dx * (1 if d == 2 else -1), FLOOR + dy
            if 0 <= X < CW: f[Y, X] = A.DUST[k % 2]
    return f[:, ::-1].copy(), (0.0, (ry + 1) / CH)        # 左右反転：綱は左へ

def build(gid, sheet=False):
    body0, back, arm, limb, pal = load(gid)
    FACEOF = {'pull': 1, 'heave': 1, 'yanked': 3, 'down': 4, 'gloat': 5}
    jp = OUT / 'tug.json'; j = json.loads(jp.read_text()) if jp.exists() else {}
    k = str(int(gid)); old = j.get(k, {})
    ent = dict(id=gid, hand=1, w=CW * SC, h=CH * SC, rows=CH, ax=round(1 - (OX + PADL + 20) / CW, 4), v=int(time.time()), s={})
    if 'stage' in old and old['stage'].get('hand'): ent['stage'] = old['stage']   # AIの絵から作った舞台・顔は使わない
    # 顔のアップ：頭（王冠〜ひげ）を6つの表情で横に並べる
    cells = []
    for ex in range(6):
        b = express(body0, pal, ex)[:24, PADL:PADL + 40]
        cells.append(A.outline(np.concatenate([np.zeros((1, 40, 4), np.uint8), b], 0)))
    fs = np.concatenate(cells, 1)
    Image.fromarray(fs).resize((fs.shape[1] * SC, fs.shape[0] * SC), Image.NEAREST).save(OUT / f'face_{gid}.webp', lossless=True)
    ent['face'] = dict(v=int(time.time()), n=6, w=40, h=fs.shape[0], hand=1)
    rows = []
    for st, src in MAP.items():
        fr, rp = [], []
        body = express(body0, pal, FACEOF[st])
        for i, P in enumerate(A.POSES[src]):
            a, r = frame(P, body, back, arm, limb, i); fr.append(a); rp.append([round(r[0], 4), round(r[1], 4)])
        strip = np.concatenate(fr, 1); rows.append(strip)
        Image.fromarray(strip).resize((strip.shape[1] * SC, CH * SC), Image.NEAREST).save(OUT / f'{gid}_{st}.webp', lossless=True)
        ent['s'][st] = dict(n=len(fr), rope=rp)
    j[k] = ent; jp.write_text(json.dumps(j, ensure_ascii=False, indent=1))
    if sheet:
        H = len(rows) * (CH + 2); canvas = Image.new('RGBA', (rows[0].shape[1], H), (52, 56, 70, 255))
        for n, r in enumerate(rows): canvas.alpha_composite(Image.fromarray(r), (0, n * (CH + 2)))
        canvas.resize((canvas.width * 3, H * 3), Image.NEAREST).save(ROOT / f'tests/out/god_tug_{gid}.png')
    print('ok', gid, list(ent['s']))

if __name__ == '__main__':
    build(sys.argv[1], '--sheet' in sys.argv)
