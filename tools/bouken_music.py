"""アイデア大冒険の曲を作る：tools/bouken_music.js をブラウザで合成して games/bouken/snd/*.mp3 に書き出す。
使い方：python3 tools/bouken_music.py（全部）／ python3 tools/bouken_music.py bed:fest（1曲だけ）"""
import asyncio, base64, os, subprocess, sys
from playwright.async_api import async_playwright
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(R, 'games/bouken/snd'); PRE = .5
JS = """async([id,pre])=>{const r=await MK.make(id),sr=r.b.sampleRate,N=Math.round(MK.LEN*sr),P=Math.round(pre*sr),L=r.b.getChannelData(0),R=r.b.getChannelData(1),T=N+2*P,o=new Int16Array(T*2),q=v=>Math.max(-1,Math.min(1,v*r.g))*32767;
for(let i=0;i<T;i++){const k=(i-P+N)%N;o[i*2]=q(L[k]);o[i*2+1]=q(R[k])}let s='';const u=new Uint8Array(o.buffer);for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return{sr,pk:+(r.pk*r.g).toFixed(3),rms:+(r.rms*r.g).toFixed(4),d:btoa(s)}}"""
async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); sem = asyncio.Semaphore(3)
        pg = await b.new_page(); await pg.add_script_tag(path=os.path.join(R, 'tools/bouken_music.js')); ids = sys.argv[1:] or await pg.evaluate('MK.ids')
        async def one(i):
            async with sem:
                g = await b.new_page(); await g.add_script_tag(path=os.path.join(R, 'tools/bouken_music.js')); r = await g.evaluate(JS, [i, PRE]); await g.close()
                f = os.path.join(OUT, i.replace(':', '_') + '.mp3')
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(r['sr']), '-ac', '2', '-i', '-', '-b:a', '64k', f], input=base64.b64decode(r['d']), check=True)
                print(i, r['pk'], r['rms'], os.path.getsize(f) // 1024, 'KB', flush=True)
        await asyncio.gather(*map(one, ids)); await b.close()
asyncio.run(main())
