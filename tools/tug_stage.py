#!/usr/bin/env python3
"""知王伝の綱引きの舞台（背景）を、神と同じくらいの細かさの本物のドット絵にする。
  tools/tug_raw/stage_01.webp（チャッピーの1536×1024）→ games/chioden/tug/stage_01.webp（384×256ドット・64色を4倍）
  python3 tools/tug_stage.py 01
"""
import sys, json, time, pathlib
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / 'tools/tug_raw', ROOT / 'games/chioden/tug'
gid = sys.argv[1]
src = next(p for p in (RAW / f'stage_{gid}.webp', RAW / f'stage_{gid}.png') if p.exists())
im = Image.open(src).convert('RGB')
W, H = 384, round(384 * im.height / im.width)
import numpy as np
sm = im.resize((W, H), Image.LANCZOS); a = np.asarray(sm).astype(int)
gold = (a[..., 0] > 140) & (a[..., 0] - a[..., 2] > 60) & (a[..., 1] > 90)     # 金色は数が少ないので、別に色を決めて消えないようにする
out = np.asarray(sm.quantize(colors=56, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')).copy()
if gold.sum() > 8:
    g = Image.fromarray(a[gold].reshape(1, -1, 3).astype(np.uint8)).quantize(colors=8, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    out[gold] = np.asarray(g).reshape(-1, 3)
s = Image.fromarray(out)
s.resize((W * 4, H * 4), Image.NEAREST).save(OUT / f'stage_{gid}.webp', lossless=True)
# はじめの画面・結果用：字やボタンの後ろを通らないように、まん中の金の線をまわりの床で消した絵
c, y0, n = W // 2, int(H * .64), 5
out[y0:, c - n:c + 1] = out[y0:, c - 2 * n - 1:c - n][:, ::-1]; out[y0:, c + 1:c + n + 1] = out[y0:, c + n + 1:c + 2 * n + 1][:, ::-1]
Image.fromarray(out).resize((W * 4, H * 4), Image.NEAREST).save(OUT / f'stage_{gid}_n.webp', lossless=True)
jp = OUT / 'tug.json'; j = json.loads(jp.read_text())
k = str(int(gid)); j.setdefault(k, {'id': gid, 's': {}})
j[k]['stage'] = {'v': int(time.time()), 'floor': .80}   # floor：神の足を置く高さ（絵の上からの割合）
jp.write_text(json.dumps(j, ensure_ascii=False, indent=1)); print('ok', W, H)
