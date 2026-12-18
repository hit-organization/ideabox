# 紹介動画の作り方（影絵版）

作業用フォルダは `tools/video/work/`（環境変数 `IB_VIDWORK` で変更可。git には入れない）。

1. **撮る** `python3 rec.py draw post club lab mem arc link`
   tests/ の偽Firebaseでアプリを実際に動かし、場面ごとに画面のコマ（時刻付きJPEG）を `work/rec/<場面>/` に保存。
   場面の操作は rec.py の `a_draw` などに書いてある。撮影用の見本データ（掲示板の投稿など）も rec.py の DOCS にある。
2. **並べる** `python3 seq.py`
   30fpsの連番にして `work/seq/<場面>/0001.jpg…` に保存。使う区間と速さは seq.py の CUT。
   最後に場面ごとのコマ数を表示して `work/seq/n.json` に書く → **stage.html の F の n をこの数に合わせる。**
3. **音** `python3 audio.py` → `work/audio.wav`（効果音とBGMはその場で合成。場面の時刻は n.json から計算）
4. **描く** `python3 stage.py shots 1.0 5.0`（静止画で確認）→ `python3 stage.py frames`（全コマ 1920×1080）
   stage.html の `render(t)` が時刻tの1コマを描く。影絵（障子・影・光が抜ける穴）もここ。
5. **まとめる**
   `ffmpeg -framerate 30 -i work/frames/%05d.jpg -i work/audio.wav -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart IDEA_BOX_shoukai.mp4`

フォント：google.css は `fontfiles.local/<名前>/files/...woff2` を読む。npm の `@fontsource/<フォント名>` を入れ、
`IB_FONTDIR=.../node_modules/@fontsource` を指定すると stage.py と tests がそこから配る（なくても動くが見た目が変わる）。
使うフォント：Dela Gothic One, DotGothic16, Mochiy Pop One, Saira Stencil One, Zen Kaku Gothic New ほか。
