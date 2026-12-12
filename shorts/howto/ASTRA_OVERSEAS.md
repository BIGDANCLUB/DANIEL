# 作り方シリーズ 海外向け版を GPT-6.3 Astra（Codex）で作る：引き継ぎメモ（2026-12-12）

ユーザーの指示：新しいセッションで、海外向けに「作り方を説明する動画」を作る。作るのは GPT-6.3 Astra（Codex 経由）。
このメモは準備だけをまとめたもの。題材・言葉・声などはまだ決まっていない（下の「先にユーザーに決めてもらうこと」）。

## 1. 始める前の確認
- `codex --version`（無ければ `npm install -g @openai/codex`）
- `codex login status` → 「Logged in using ChatGPT」ならよい。未ログインなら
  `codex login --device-auth` を裏で動かし、出た URL とコードをユーザーに伝えて入力してもらう（15分有効）。
  ログインは ChatGPT アカウント方式（ユーザー指定。API キー方式にしない）。新しいコンテナごとに1回いる。
- `~/.codex/config.toml` に `model = "gpt-6.3-astra"` と `model_reasoning_effort = "medium"`（無ければ書く）。
- 3D と声の道具：`python3 -c "import bpy"` と `curl -s localhost:50021/version`。
  無ければ `pip install -q bpy -r shorts/requirements.txt` と `bash shorts/tools/voicevox_setup.sh`。
  （環境のセットアップスクリプトはフォルダ名が `DANIEL` のときだけ入れる。`daniel` で始まったセッションには入っていない。）

## 2. Codex の呼び方（2026-12-12 にこの環境で確かめたこと）
- **標準入力を閉じる**：`codex exec ... "依頼" < /dev/null`。閉じないと「Reading additional input from stdin...」で止まったままになる。
  （依頼文を標準入力で渡すときは、そのまま渡してよい。）
- **書きこみあり**：`-s workspace-write`。書けるのは作業フォルダと /tmp だけ。
- **ネットワーク**：そのままでは Codex の中から外へ出られない（Gemini も VOICEVOX も不可）。
  `-c sandbox_workspace_write.network_access=true` を付けると出られる（Gemini の API に届くことを確認）。
- `GEMINI_API_KEY` は Codex の中からも見える。
- 推論の深さ：`-c model_reasoning_effort="high"` など（low / medium / high / xhigh / max / ultra / persistent）。
- 結果：`-o ファイル` に最後の返事が入る。長い作業は裏で動かして、終わりの知らせを待つ。
- `ab.chatgpt.com` と `*.oaiusercontent.com` への接続失敗は出るが、動作に問題はなかった。
- ffmpeg は `/usr/bin/ffmpeg`。

## 3. 進め方（MM-005 と同じ型）
見本はリポジトリ直下の `ASTRA_BRIEF.md`（依頼書）と `ASTRA_REPORT.md`（Astra の報告）。
1. Claude が依頼書を書く：成果物、まず読むもの、必ず守ること、作業のしかた、自分の目で確かめること、時間の目安。
2. Astra は別の作業コピー・別のフォルダで作る（今ある動画のフォルダは書きかえない）。途中のファイルは `_work/` に置き、git に入れない。
3. Astra が報告書を残す → Claude が動画のコマ・長さ・音の大きさを自分で確かめる → ユーザーに見せる。
4. push は Claude がユーザーに確かめてから行う。

## 4. まず読むもの（作り方シリーズ）
- `shorts/howto/REFERENCE.md`：参考元の分析とユーザー指定のルール（59.9秒、「困ったこと → だからこう作る → これが○○です」の型、主人公はレッサーパンダ、最初と最後はドリル）。
- `shorts/howto/TOPICS.md`：題材の候補。`shorts/howto/CHANNEL.md`：チャンネル概要（日本語版）。
- 共通の部品：`kit.py`（Blender の部品）、`hcompose.py`（字幕・合成・音）、`htimeline.py`、`voice.py`（VOICEVOX）。
- できている5本：`himeji/` `ninja/` `shelter/` `parking/` `raft/`（それぞれ script.py, film.py, compose.py, DESCRIPTION.md）。

## 5. 海外向けで変わる所（気づいた点）
- **声**：`voice.py` は VOICEVOX 専用で、日本語しか読めない。外国語の声は別の手段がいる（例：`shorts/tts_gemini.py` の Gemini TTS）。
- **字幕の区切り**：今の台本は `text="丸太に ドリルで 穴をあけ"` のように、空白を字幕の切れ目に使っている。英語は単語の間に空白があるので、この決まりをそのまま使えない。
- **尺**：59.9秒の目安（約500モーラ）は日本語の数字。外国語では、声を試してから量を決める。
- 画面の中の日本語（左上のチェックリスト、大きな文字、単位）、タイトルと概要欄、VOICEVOX のクレジットも、言葉に合わせて直す。

## 6. 先にユーザーに決めてもらうこと
1. 題材（今ある5本の外国語版か、新しい題材か）
2. 言葉（英語だけか）と声（どの TTS・どんな声か）
3. 字幕（外国語だけか、日本語も出すか）
4. 尺（59.9秒のままか）
5. シリーズのルール（レッサーパンダ・ドリルで始まりドリルで終わる・BGM）をそのまま使うか
6. どこまで Astra に任せるか（台本から全部か、今ある場面を使って言葉と声だけ変えるか）
