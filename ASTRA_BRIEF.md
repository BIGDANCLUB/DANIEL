# 依頼：水無瀬ショート 5話「もしも別班に尾行されたら」を、あなたの判断で作り直す

あなたは、このリポジトリの作業コピー（`/home/user/astra5`、ブランチ `claude/mm005-astra`）の中で作業します。
目的は「今ある5話（Claude が作った版）より良い5話を、あなたの判断で作れるか」を試すことです。台本・場面・カメラ・小物・音・構成は、下の「必ず守ること」の範囲で自由に変えてかまいません。

## 成果物（これができたら終わり）
1. `_work/out/MM-005_astra.mp4`：1080x1920、30fps、長さ **59.0秒以内（58.5〜59.0秒）**、音つき。
2. `_work/out/MM-005_astra_720p.mp4`：同じ内容の 720x1280（libx264 crf 28）。
3. `ASTRA_REPORT.md`（リポジトリの直下）：やさしい日本語で、(a) 今の版から変えた所と理由、(b) 台本の全文、(c) 自分で確かめた結果（長さ、音の大きさ、各場面の画を見て分かった問題と直したこと）、(d) まだ気になる所。
4. 変更はこのブランチにローカルで commit（**push はしない**）。

## まず読むもの
- `shorts/mamoru/HOWTO_MINASE.md`：シリーズの作り方と固定ルール（全部読む）。
- 今の5話：`shorts/mamoru/beppan/`（script.py, compose.py, title.json, DESCRIPTION.md, voice/）、`shorts/mamoru/paper/b/`（film.js, timing.json, index.html）、`shorts/mamoru/paper/b_full.sh`。完成品は `shorts/release/MM-005_v1.mp4`（タクシーの場面に不具合あり）。
- 型になっている話：3話 `shorts/mamoru/police/`、4話 `shorts/mamoru/tag/`、`shorts/mamoru/paper/t/film.js`。
- 共通の部品：`shorts/mamoru/paper/a/`（world.js＝人物、town.js＝紙の町・車・人、room.js＝部屋、props.js）、`shorts/mamoru/voice.py`（台本→声と timing.json）、`shorts/mamoru/drive/title2.py`（冒頭）、`shorts/mamoru/drive/title.py`（見出しの字）、`shorts/howto/hcompose.py`（音の部品）、`shorts/mamoru/sfx/`（効果音）。
- 切り抜き済みの絵：`shorts/mamoru/paper/cut/`。5話用は I1〜I9（腰から上：I1 ふり返る、I2 気づく、I3 電話、I4 髪をまとめる、I5 帽子＋ポニーテール、I6 得意顔、I7 指を立てる、I8 手のひらでダメ、I9 笑顔）と J1〜J9（全身：J1 ふり返りながら歩く、J2 走る、J3 横目で見る、J4 角からのぞく、J5 ドアを押す、J6 帽子姿で歩く、J7 タクシーに手をあげる、J8 メモ、J9 親指）。ほかの話の絵（M01〜M112、A/B/C/D/G/H の表）も使える。影の男は `man_sidewalk`（腕を下ろした横向き、ポーズ名 `follow`）。

## 必ず守ること（ユーザーが決めたこと。変えない）
- **冒頭**：最初の1秒から、画面の上に3行で「どうすれば／尾行の別班から／逃げられる！？」。**「別班」だけ白く大きく**。声でも言い、言い終わったらすぐ本編へ（冒頭に水無瀬の別の服の絵は出さない）。0秒に効果音（`sfx/shock1.mp3`）。今の設定は `beppan/title.json`。
- **設定**：尾行する側は「かなりの達人」。水無瀬は**専門的な知識（プロが使う確かめ方・まき方）を使って逃げ切る**。
- **ドラマの扱い**：使ってよいのは「別班」という言葉とスパイものの雰囲気だけ。ドラマの人物・名前・絵・ロゴ・音楽・名場面のまねは使わない。ドラマの題名も画面・台本に出さない。
- **内容**：現実に役立ち、危なくない助言にする（例：人のいない道へ行かせない、相手と対決させない、最後は110番・人のいる場所・家を知られない、につなげる）。うそや大げさな事実を書かない。性的な描写はしない。
- **見た目**：紙の切り絵（ペーパークラフト）の世界。字幕は大きく（CAP_SIZE 100）、字幕・札・小物が**水無瀬の顔にかからない**。腰から上の絵（I 系など）は**アップの画だけ**で使う（引きの画では腰の切り口が浮いて見える）。水無瀬や影の男が、建物・車・画面のはしにかくれたり切れたりしない。
- **声**：四国めたん あまあま（VOICEVOX 話者0、速さ 1.22 前後）。冒頭と本編の音の大きさをそろえる（-13.5〜-14 LUFS）。効果音は `shorts/mamoru/sfx/` のもの＋合成音（アニメ・ゲーム・番組から取った音は使わない）。BGM は今の自作（make_bgm2）。
- **長さ**：全体で59.0秒以内。本編は 1.15 倍前後の速さ（声の高さは変えない＝ffmpeg の atempo）。
- 上の帯（「～もしも／別班に尾行されたら～」→ 巻き戻しのあと「～どうすれば／…～」、しめの場面からは帯なし）、巻き戻しの問い（読み上げ＋`sfx/hatena_maou.mp3`）の形は、3話・4話と同じ。

## 作業のしかた
- **新しい場所に作る**：台本・合成は `shorts/mamoru/beppan_astra/`、場面は `shorts/mamoru/paper/ba/`（`paper/b/` を写して始めてよい。書き出しは `PAGE=ba`）。今の `beppan/` と `paper/b/` は書きかえない。共通の部品（`paper/a/*.js`、`drive/title2.py` など）は、ほかの話がこわれない形でなら足してよい。
- 書き出したコマ・途中のファイルは、全部 `_work/` の下に置く（git には入れない）。**ディスクは 8GB まで**。`/home/user/DANIEL` や `/home/user/frames`、`/home/user/out` は読むだけにして、書かない・消さない。
- 場面の書き出し（1場面）：`cd shorts/mamoru/paper && NODE_PATH=$(npm root -g) PAGE=ba node a_render.cjs <場面名> ../../../_work/frames/<場面名> [コマ番号,コマ番号…]`。最後の引数をつけると、そのコマだけ書き出せる（確かめ用。1コマ約10〜20秒）。全部書き出すと1場面で数分〜十数分かかるので、**まず数コマだけ書き出して画を見て直し、良くなってから全部を書き出す**。同時に動かすのは3つまで。
- 声：`cd shorts/mamoru && python3 voice.py <フォルダ名>`（VOICEVOX が `localhost:50021` で動いている必要がある）。止まっていたら `(cd /home/user/vv/linux-cpu-x64 && setsid nohup ./run --host 127.0.0.1 --port 50021 > /home/user/astra5/_work/vv.log 2>&1 < /dev/null &)` で起こして、`curl -s localhost:50021/version` が返るまで待つ。
- 合成：`cd shorts/mamoru/<フォルダ> && GRADE=paper python3 compose.py ../../../_work/frames ../../../_work/out/main.mp4`。冒頭：`cd shorts/mamoru/drive && python3 title2.py <背景にするコマ.png> ../../../_work/out/title.mp4 0 ../<フォルダ>/title.json`。つなぎ方は `HOWTO_MINASE.md` と、今までのやり方（冒頭＋本編を ffmpeg の concat でつなぎ、本編に setpts/atempo、最後に alimiter=limit=0.89、libx264 crf 22）。
- 絵が足りなければ、あなたの画像生成で足してよい（三面図は `shorts/mamoru/ref/anime/turnaround.webp`、絵柄の見本は `shorts/mamoru/ref/anime/poses/MM005_I.png` と `MM005_J.png`。背景は白、赤いノースリーブのニットと紺のスカート、腕で胸をかくさない）。切り抜き方は `paper/cutout_poses.py` と同じ（白をふちから塗りつぶして透明に）。`paper/cut/feet.json` に足の位置と縦横比を足し、`paper/a/world.js` にポーズを登録する（I/J の登録が見本）。
- **自分の目で確かめる**：できた動画から数秒おきにコマを取り出し、画像を実際に見て、(1) 水無瀬の顔に字幕や札がかかっていないか、(2) 水無瀬・影の男がかくれたり切れたりしていないか、(3) 話のとおりの画になっているか、を全場面で確かめる。長さ（ffprobe）と音の大きさ（ffmpeg の ebur128）も測る。問題があれば直して作り直す。
- 時間の目安は2時間半。終わらなくても、その時点の動画と `ASTRA_REPORT.md`（どこまでできたか）を必ず残す。
- 人に質問はできません。迷ったら、上の「必ず守ること」と `HOWTO_MINASE.md` に合う方を自分で選び、選んだ理由を `ASTRA_REPORT.md` に書いてください。
