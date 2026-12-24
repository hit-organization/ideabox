# IDEA BOX — Claude向けの引き継ぎメモ

広島工業大学 起業部の、部員だけが使う匿名アイデア投稿サービス兼ゲーム広場。
作者・依頼者は赤瀬空良。公開URL https://hit-organization.github.io/ideabox/ （GitHub Pages、main に push すると公開）。

## 依頼者とのやりとり
- **返答は必ず日本語。** 英語で返すと「日本語で頼む」と言われる。
- 説明はやさしい言葉で。専門用語やファイル名は、必要なときだけ。
- 「妥協はしたくない」。見た目の質を上げたいときは、ChatGPT（依頼者は「チャッピー」と呼ぶ）で画像を作ってもらうので、**そのためのプロンプトを用意して頼んでよい**（画風・サイズ・透過の有無まで指定する）。
- ゲームの企画では、ほかのゲームの型を借りただけのもの（スイカゲーム風、Papers Please風など）は「つまらない」と却下された。
  求められているのは「やるごとに違う体験・結果」「操作は誰でも分かる」「でも簡単ではない」「そのゲームならではの操作の手触り」。
  作る前に、操作と体験を依頼者と一緒に決めること。

## 守ること（重要）
- **合言葉は絶対にリポジトリに入れない。** 部員の合言葉・管理者の合言葉は Firebase コンソールのルールにだけある。
  `firestore.rules` の `'__AIKOTOBA__'`（部員）と `'__KANRI__'`（管理者）は置き換え用の印。ルールを変えたら、依頼者に「コンソールで印を本物に置き換えて貼り直して」と頼む。
- Discord の Webhook URL もリポジトリに入れない。
- 部外者に部のデータが見えてはいけない（ルールで members に入った人だけ読める）。
- 知王伝（games/chioden）：2026-12に依頼者の許可を得て、中身も直してよくなった。
  ただし `index.html`（34MB・1ファイル・改修が何層も重なっている）には直接手を入れず、上にかぶせる `nx.js` / `nx.css` で直すのが基本。
  保存データ `chiouden.gods.r01.v1`（records / history）の形は変えない（博物館・称号・IDEA BOXのメダルが読んでいる）。
- 0円で動かす（GitHub Pages ＋ Firebase 無料プラン Spark ＋ Firebase AI Logic）。
- 既存の画面・機能・保存データを壊さない。部員の保存データを消す変更は、必ず依頼者に確認。
- force push は依頼者の明示的な許可があるときだけ。
- 掲示板の下の「AI部員がまざっている」表示は消さない。

## ファイルの地図
- `index.html` — 画面のほぼ全部（1ファイル、約5000行）。`<script>` が複数ある：
  - 最初のscript：`$`、`place`、`layout`（画面の拡大縮小。PCでは `html.pc`）
  - script 1（ブロックスコープ）：保存 `store`、投稿 `openPad`、`window.IB`（ゲームや他scriptに渡す窓口）
  - script 2：ほとんどの部屋（保管庫・部室・工房・ゲーム広場・部品屋・メダル・AI部員…）
  - 最後のscript：管理画面（`#kanri` で開く）と更新処理
- **ホーム画面は実物の「アイデアBOX」（段ボール箱）**（2026-12-23 依頼者と決定「一回これでやっていこう」。まだ main には未公開）。`boxhome.css` ＋ `index.html` 末尾の `#bxh`、写真は `img/box/`（正面の紙は裏の伝票が透けていたので線だけ描き直した。撮り直した写真を使うときも透けに注意）。
  昔の機械の画面は `visibility:hidden` で下に残っていて、箱のボタンは昔のボタンを `click()` しているだけ。引く・入れるの演出だけ `IBBox.on()` で箱用に分かれる。`?machine=1` で昔の画面。テストは `ideabox.machine=1` で昔の画面を使い、箱は `tests/test_boxhome.py`。
  依頼者の希望は「シンプル・見やすい」。機械の窓・歯車・テレビ・AI部員・流れる文字はホームから外してよいと了承済み。**部品屋の季節の飾り・着せ替えは箱のホームでは見えない（未解決・依頼者に相談する）。**
  中の部屋（保管庫・部室・工房・ゲーム広場）も `boxhome.css` で同じ手づくりの見た目にした。工房の機械・レバー・ゲームの台は段ボール工作の絵 `img/box/{lab,lev_up,lev_dn,needle,cab,crate_back,crate_front,tc_rec,capsule,lab_btn,ui_shelf,shop_shelf,shop_tag,shop_cushion}.webp`（元の絵と同じ位置・大きさで作ること。差し替えは CSS の `content:url`）。
- `sync.js` — Firebase とのやりとり（ESモジュール）。API は `window.IBS`。
  ほかの部員から来たデータは必ず `sane()` / `sdec()` を通す（XSS対策。`<>"'\`` を全角にし、img は `img/...` だけ許す）。
- `firestore.rules` — 上の印に注意。
- `config.js` — Firebase の公開設定（APIキーは公開して良い種類）。`null` だと端末内だけで動く。
- `games/` — `kakera`（ことばのかけら）、`chioden`（知王伝・34MB）。ゲームは iframe（`#gview`）で開く。
  - 知王伝の `nx.js` / `nx.css`：新モード「神々の試練」（ホーム・対戦・結果）。はじめの画面は「挑む」1つ、12柱を順に倒す。
    遊び方は「神との綱引き」：4択に当てるほど綱を自分側へ引ける（速いほど強く）、外すと神側へずるっ。何もしなくても神が少しずつ引く。旗が自分側の線まで来たら勝ち、神側の線まで行ったら負け。1問10秒、答えたら自動で次へ。4問ごとに神ごとの妨害。強さは `nx.js` の `PULL/SPEEDP/SLIP/QTIME` と drift。依頼者と決めた絵の方針（2026-12-21）：綱は絵に描かせる・握り方は神ごとに個性・プレイヤー側はAI部員がいっしょに引く・表情は顔を別に大きく出す（詳しくは `docs/tug_prompts.md`）。神の体はチャッピー製の連番アニメ（8状態×4コマ）：届いた絵を `tools/tug_raw/` に置き `python3 tools/tug_slice.py 神の番号` → `games/chioden/tug/` と `tug.json` に入る（頼み方は `docs/tug_prompts.md`）。無い神は立ち絵で代用。**残り11柱の頼み方（2026-12-23、引く4コマ＋舞台の2枚ずつ）は `docs/tug_gods_prompts.md`**。
    **絵の質の方針（2026-12-23 依頼者と決定）**：チャッピーの絵そのままは「生成AI感」が強く不評。
      - 神のコマは `tug_slice.py` が本物のドット絵（高さ72ドット・共通24色・1ドットのふち）に変換して使う（依頼者が見比べて選んだ見た目）。
      - 舞台（背景）もドット絵に変換：`tools/tug_raw/stage_神の番号.webp` → `python3 tools/tug_stage.py 神の番号`（384×256ドット・金色は別に色を取る）。
      - AI部員はAIの絵を使わず、元の32×32ドットの絵から `python3 tools/aibu_tug.py` で組み立てる（5つの動き×4コマ）。部員と神のドットの大きさは tug.json の `rows` でそろえる。
      - 綱は部員の手から神の手へまっすぐ（ゆるむと少したわむ）。
      - 左上の顔のアップ（AIの顔）は不評だったのでなくした（体・背景はこのままでよい）。名前を中央に出す。神の気持ちは「見た目で」（依頼者）：頭の上のマンガの記号（`tools/manpu.py` の手描きドット絵：汗・怒り・!!・キラッ・目まわり・湯気。位置は tug.json の `head`）、体の傾き（引かれると前へつんのめり、押すと反る、負けると前へ倒れる）、押しているときの青い気。がんばり（負けそう・強く引く）＝後ろへ深く反る・しゃがむ・震える・コマが速い、余裕（押している）＝まっすぐ立ってゆったり揺れる・コマが遅い。戦いの場面には文字を出さない（ぐいっ・ずるっ・妨害の名前などは表示しない。依頼者の希望）。
      - 試作（今は使っていない）：手描きのちびキャラの神 `tools/god_px/01.txt` + `tools/god_tug.py`（表情6つ・顔のアップつき）、手描きの舞台 `tools/stage_px.py`。これを走らせると tug.json の神の項目が手描き版に置き換わるので注意。
    依頼者の方針：「入力を減らす・シンプルに・安っぽくしない」（自信の選択・HP制の4択は不評で削除した）。
    進み具合は `chiouden.nx.v1`。昔の画面（博物館・自由対戦・設定）は下のリンクから今も入れる。
    **公開スイッチ**：`nx.js` の `NX_PUBLIC`（2026-12-20に true にして全員に公開）。false にすると、`games/chioden/?nx=1` を開いた端末だけ新モードになる（試し用）。
- 季節の飾り（部品屋）：`DECO` に `skin:1` がある季節（2026-12-21から6つ全部：クリスマス・お正月・春・夏祭り・ハロウィン・星空）は、ホームの背景を `img/deco/{季節}_v.webp`（982×1602）/`_h.webp`（1672×941）にまるごと差し替える。元の `home_v/h` とぴったり同じ構図で作ること（頼み方は `docs/deco_prompts.md`）。昔の部品を重ねる方式（`decoLayout`）は skin の無い季節用に残っているが、部品の絵は削除済み。ボタンやパネルの中に絵を描かせないこと（文字にかぶる）。
- `img/`、`snd/`、`icons/`、`sw.js`（ネット優先のサービスワーカー）、`manifest.webmanifest`。
- `tools/bump.py` — `index.html` の `ib-build` を今の時刻にする（更新検知用）。push 前に必ず実行。
- `tools/video/` — 紹介動画（影絵版）の作り方。README あり。
- `tests/` — 自動テスト（下記）。
- `docs/`、`README.md`、`CHANGELOG.md`、`discord/`。

## 主な仕組み
- 匿名ログイン（Firebase Auth anonymous）→ 合言葉を入れると `members/{uid}` ができ、共有データが読めるようになる。
- 共有データ（Firestore）：`ideas`（投稿）、`board`（掲示板・ステッカー・返信）、`chars`、`elec`/`votes`（月間アイデア総選挙）、
  `people`/`xlink`/`pv`（端末つなぎ・保管庫の預け先）、`xfer`（引き継ぎ番号）、`aifuse`（AI合成の結果）、`meta/ai`、`meta/aiday`、`meta/admin`（お知らせ・整備中・AI停止・全員更新 `minBuild`・全部リセット `reset`）、`admins`。
- 端末の保存（localStorage、キーは `ideabox.*`）：保管庫 `ideabox.v1`、メダル、部品屋 `ideabox.shop`、引いた履歴 `ideabox.gotx` など。
- 端末をつなぐ：つなぎ番号で同じ `pid` を共有し、保管庫を `pv/{pid}` 経由で同期。「保管庫をそろえ直す」ボタンあり。
- 全部リセット（管理画面）：ideas と board を消し、`meta/admin.reset` を立てる → 各端末が保管庫と預け先を空にする。今月の総選挙はキー `年-月-r…` で作り直し。
- はじまりの紙：`SAMPLES`（ジャンルごとに5枚、計25枚、「起業部」の札）はいつも箱に入っている。
- AI：Firebase AI Logic（Gemini）。合成は1端末1日6回・部全体1日40回。管理画面で止められる。
- ゲーム広場：`REG` 配列（index.html）に筐体を登録。今は `kake`（ことばのかけら）と `chio`（知王伝）と準備中の枠。
  メダルは `IB.gamePay(n)`（ゲーム、1日5回まで）、知王伝は勝ち記録を見て `chioPay()` が +5（初めて倒した神は +15、1日4勝まで）。
  知王伝で勝つと神の「お題」が出て、`IB.chioOracle(お題)` でゲームを閉じて投稿画面へ。そのまま投稿すると +10（`chiodai`、1日1回）。
  ゲームから投稿画面を開くときは `parent.IB.openPost(ヒント)`、保管庫に入れるときは `parent.IB.addMine(...)`。

## テスト（push 前に回す）
```
pip install playwright && python -m playwright install chromium   # 初回だけ
sh tests/run_all.sh
```
- Claude Code のクラウド環境ではブラウザが入っているので `python -m playwright install` はしない。代わりに pip の playwright を、入っている Node 版と同じ版にそろえる（例：`pip install playwright==1.63.0`）。
- 偽の Firebase（`tests/mock/`）でアプリを実際に動かす。偽の合言葉は `test-aikotoba`、管理者は `kanri`（本物とは無関係）。
- 各テストの最後のエラー一覧（`errors [] ...` / `ERRORS []`）が空なら合格。画面写真は `tests/out/`。
- 新しいテストは `tests/ibtest.py` の `mk(browser, uid, docs)`（docs で偽Firestoreに最初のデータを入れられる）と `enter(page)` を使う。
- 動作確認用のローカルサーバーは ibtest が自動で `python -m http.server 8765` を立てる。
- フォントは任意（`IB_FONTDIR` に npm の `@fontsource` を指すと本番に近い見た目になる）。

## 公開の手順
```
python3 tools/bump.py
git add -A && git commit -m "（日本語で何をしたか）" && git push origin main
```
数分で GitHub Pages に反映。部員の端末に確実に行き渡らせたいときは、依頼者に管理画面の「全員を更新」を押してもらう。

## これからの予定
- **スーパーアイデア大冒険**：依頼者が ChatGPT と Codex で作っている、AI部員（gear / memo / radio）が主役のマリオ風アクション。
  届いたら `games/` に入れて、`REG` の `kake`（ことばのかけら）の枠を差し替える。ゲーム広場は当面「大冒険」と「知王伝」の2本。
- ゲーム広場の3本目は企画からやり直し（上の「依頼者とのやりとり」を参照）。
- 紹介動画を差し替えるときは `tools/video/README.md`。大冒険が入ったら「遊ぶ。」の場面だけ撮り直せばよい。
