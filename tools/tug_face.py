#!/usr/bin/env python3
"""知王伝：神の顔のアップ（6つの表情）を本物のドット絵にする。
  tools/tug_raw/face_01.webp（チャッピーの 横2×縦3 の6マス、左上から 余裕・必死・焦り・驚き・悔しい・勝ち誇る）
  → games/chioden/tug/face_01.webp（1マス 96×43ドット・6つで共通32色、8倍で横に6つ並べる）
  python3 tools/tug_face.py 01
"""
import sys, json, time, pathlib
import numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / 'tools/tug_raw', ROOT / 'games/chioden/tug'
gid = sys.argv[1]
src = next(p for p in (RAW / f'face_{gid}.webp', RAW / f'face_{gid}.png') if p.exists())
im = Image.open(src).convert('RGB'); cw, ch = im.width // 2, im.height // 3
DW = 96; DH = round(DW * ch / cw)
cells = []
for r in range(3):
    for c in range(2):
        box = (c * cw + 4, r * ch + 4, (c + 1) * cw - 4, (r + 1) * ch - 4)   # マスのさかい目の線を入れない
        cells.append(im.crop(box).resize((DW, DH), Image.LANCZOS))
ref = Image.new('RGB', (DW * 6, DH))
for i, c in enumerate(cells): ref.paste(c, (i * DW, 0))
pal = ref.quantize(colors=32, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
out = ref.quantize(palette=pal, dither=Image.Dither.NONE).convert('RGB')
out.resize((DW * 6 * 8, DH * 8), Image.NEAREST).save(OUT / f'face_{gid}.webp', lossless=True)
jp = OUT / 'tug.json'; j = json.loads(jp.read_text())
k = str(int(gid)); j.setdefault(k, {'id': gid, 's': {}})
j[k]['face'] = {'v': int(time.time()), 'n': 6, 'w': DW, 'h': DH}
jp.write_text(json.dumps(j, ensure_ascii=False, indent=1)); print('ok', DW, DH)
