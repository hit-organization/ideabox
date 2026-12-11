# IDEA BOX

大学起業部のアイデア投稿サービス兼ゲーム広場です。部員は匿名で、アイデアを投稿したり、引いたり、掲示板で反応したり、工房で合成やキャラ誕生をしたり、ゲームで遊んだりできます。

- 公開URL：`https://<組織名>.github.io/ideabox/`（GitHub Pagesで公開）
- 費用：0円（GitHub Pagesと、Firebaseの無料プラン「Spark」だけを使用）
- 部員はログインしなくても使えます。開くと、自動で匿名の利用者になります。

## 仕組み

| 置き場所 | 中身 |
|---|---|
| GitHub（このリポジトリ） | 画面とプログラム（`index.html`、`sync.js`）、画像（`img/`）、ゲーム（`games/`） |
| Firebase（Firestore） | 部員みんなで共有するデータ |
| 部員それぞれの端末 | 保管庫・履歴・ゲームの記録（ブラウザに保存） |

### みんなで共有するデータ（Firestore）

| コレクション | 内容 |
|---|---|
| `ideas` | 投稿されたアイデア。「引く」を押すと、ほかの部員の投稿から出てくる |
| `board` | 部室の掲示板に貼られた紙・ステッカーの数・返信 |
| `chars` | 工房で生まれたキャラ（1人5体まで） |
| `elec` / `votes` | 月例IDEA総選挙の候補と票（1人1票） |
| `meta/ai` | AI部員が動いた時刻（だれか1人の端末で、15分に1回だけ動く） |

- 名前はすべて匿名です。掲示板の名前（例：「夜ふかしのペンギン」）は、匿名IDから自動で決まります。
- 掲示板には、人間の部員とAI部員がまざって書き込みます。誰がAIかは書き込みごとには表示しません。そのかわり、AI部員がまざっていることを掲示板の下に必ず表示しています。この表示は消さないでください。
- `config.js` が `null` のとき、またはFirebaseにつながらないときは、共有せずにその端末の中だけで動きます。

## 更新のしかた

URLは変わりません。リポジトリの `main` ブランチを更新すると、数分でGitHub Pagesに反映されます。Discordに貼ったボタンも、そのまま使えます。

1. Claudeに頼む場合：このリポジトリを渡して、直したい内容を伝えるだけ。Claudeが変更をpushします。
2. 自分で直す場合：GitHubの画面でファイルを開き、鉛筆マークから編集して「Commit changes」。

更新したら、スマホで公開URLを開いて確かめてください。古い画面が出るときは、再読み込みしてください。

## 運営（ふだんの見回り）

- 困った書き込みを消すとき：Firebaseコンソール →「Firestore Database」→ `board`（または `ideas`）→ 該当するドキュメント →「ドキュメントを削除」。
- 使用量の確認：Firebaseコンソール →「Firestore Database」→「使用量」。無料プランの上限は1日あたり読み取り5万回・書き込み2万回です。部の規模なら通常は届きませんが、上限に達するとその日は共有だけが止まります（端末の中では動き続けます）。
- 権限ルール：`firestore.rules` が正本です。変更したら、Firebaseコンソールの「ルール」タブに貼って「公開」してください。

## Discordに「投票」ボタンを貼る

ボタン付きのメッセージは、チャンネルのウェブフックから送ります。ウェブフックのURLは秘密なので、人に渡したり、このリポジトリに書いたりしないでください。

1. チャンネルの設定 →「連携サービス」→「ウェブフック」→「新しいウェブフック」→「URLをコピー」。
2. 下のコマンドの `WEBHOOK_URL` と `<組織名>` を書き換えて、パソコンで1回だけ実行します。

Mac / Linux / Git Bash：

```sh
curl -H "Content-Type: application/json" -X POST "WEBHOOK_URL?with_components=true" -d '{
  "content": "## 💡 IDEA BOX\n思いついたことを匿名で投稿して、みんなのアイデアを引こう。月例IDEA総選挙もここから。",
  "components": [{"type": 1, "components": [{"type": 2, "style": 5, "label": "投票・IDEA BOXをひらく", "emoji": {"name": "🗳️"}, "url": "https://<組織名>.github.io/ideabox/"}]}]
}'
```

Windows（PowerShell）：

```powershell
$body = @{ content = "## 💡 IDEA BOX`n思いついたことを匿名で投稿して、みんなのアイデアを引こう。月例IDEA総選挙もここから。"; components = @(@{ type = 1; components = @(@{ type = 2; style = 5; label = "投票・IDEA BOXをひらく"; emoji = @{ name = "🗳️" }; url = "https://<組織名>.github.io/ideabox/" }) }) } | ConvertTo-Json -Depth 6
Invoke-RestMethod -Method Post -Uri "WEBHOOK_URL?with_components=true" -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes($body))
```

更新してもURLは変わらないので、貼り直す必要はありません。メッセージはチャンネルにピン留めしておくと、すぐに見つかります。

## 引き継ぎ

次の担当者には、次の2つを渡してください。どちらも、追加してから自分を外せば移せます。

1. GitHub：組織の「Settings」→「Member privileges」/「People」から、次の担当者を **Owner** として招待する。
2. Firebase：プロジェクトの設定 →「ユーザーと権限」→「メンバーを追加」→ 役割「オーナー」。

あわせて、このREADMEと `firestore.rules` を一緒に読んでもらえば、運営に必要なことは全部ここに書いてあります。

## ゲーム

| ゲーム | 置き場所 | メモ |
|---|---|---|
| 知王伝 | 未接続（素材の権利確認が終わるまで置かない） | 置くときは `games/chioden/index.html` に中身を変えずに入れ、`index.html` の `REG` の知王伝に `url:'games/chioden/index.html'` を足す。このリポジトリはPublicなので、置いた時点で誰でもファイルを見られることに注意 |
| ANT バトル | 未接続 | 本体ができたら `index.html` の `REG` に `url` を足すだけで、筐体から起動できる |
| 光剣ビート | 未接続 | 同上 |

## ファイル

```
index.html          画面とプログラムの本体
sync.js             Firebaseとの同期（共有するデータ）
config.js           Firebaseの設定（公開してよい情報）
firestore.rules     データベースの権限ルール（正本）
img/                画像
.nojekyll           GitHub Pagesでそのまま配信するための印
```
