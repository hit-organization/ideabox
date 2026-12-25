#!/usr/bin/env python3
"""知王伝の index.html に埋めこまれた絵・音・動画（data:…;base64）を games/chioden/a/ のファイルに出す。
  python3 tools/chio_split.py [元のindex.html]
・中身は1バイトも変えない（名前は中身から決まる番号）。4KBより小さい物は、読みこみの回数が増えないように埋めたまま。
・音を出す所（sound6.load）だけは、埋めこみ専用の読み方だったので、ファイルも読めるように1か所直す。
・もう一度走らせても大丈夫（出す物が無ければ何もしない）。34MB1ファイルの元の形は git の eab03f8 にある。"""
import base64, hashlib, pathlib, re, sys
D = pathlib.Path(__file__).resolve().parent.parent / 'games/chioden'
s = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else D / 'index.html').read_text(encoding='utf-8')
EXT = {'image/png': 'png', 'image/webp': 'webp', 'image/jpeg': 'jpg', 'image/svg+xml': 'svg', 'audio/ogg': 'ogg', 'audio/wav': 'wav', 'video/mp4': 'mp4'}
(D / 'a').mkdir(exist_ok=True); n = 0
def out(m):
    global n
    if len(m[2]) < 5500: return m[0]
    b = base64.b64decode(m[2], validate=True); f = f'a/{hashlib.sha1(b).hexdigest()[:12]}.{EXT[m[1]]}'
    (D / f).write_bytes(b); n += 1; return f
s = re.sub(r'data:([a-z]+/[a-z0-9.+-]+);base64,([A-Za-z0-9+/]+=*)', out, s)
A = "let raw=atob(AUDIO6[id].src.split(',')[1]),v=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)v[i]=raw.charCodeAt(i);let b=await this.ctx.decodeAudioData(v.buffer);"
if A in s: s = s.replace(A, "let r=await fetch(AUDIO6[id].src);if(!r.ok)throw Error('missing audio '+id);let b=await this.ctx.decodeAudioData(await r.arrayBuffer());")
assert 'fetch(AUDIO6[id].src)' in s
(D / 'index.html').write_text(s, encoding='utf-8', newline=''); print(n, 'こ出した', len(s.encode()) // 1024, 'KB')
