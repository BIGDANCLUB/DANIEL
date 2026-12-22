# 第1話 BUS-001「バスが横転して火が出ても、Mike は必ず帰ってくる」（Astra への依頼書）

先に読む：`shorts/mike/SERIES.md`（型と決まり）、`shorts/mike/bus/FACTS.md`（言ってよいこと）、`shorts/mike/models/README.md`（人物の使い方）、
`_work/mike/analysis/*.md`（参考5本の分析）、`_work/mike/ref/thumbs.jpg`（参考の画の雰囲気）。
参考の**型・テンポ・字幕の体裁・画の作り（写実寄りの3D、輪郭線なし）**をそろえ、画の質と人物は参考より上にする。

## 形
- 1080x1920、70〜80秒。24〜30カット（平均2.5〜3秒）。帯や余白なしの全画面。
- 描画は Cycles。720x1280 で描いて 1080x1920 へきれいに拡大してよい。24fps か 30fps。2コマ打ちにする場合は、カメラは毎コマ動かす。
- **本番の描画は合計8時間以内**に収まるよう、先に1コマの時間を計って決める。ディスクの空きは約5GB。コマは JPEG（品質95）か、カットごとに動画へまとめて消す。

## 台本（英語。意味を変えず、口に出して自然なように少し直してよい。数字と安全の文は変えない）
1. **If your bus flips over and catches fire, and you want to live, don't hit that seat belt button.**
2. The bus is on its side. You're not sitting anymore. You're hanging from a wall. Let go, and you fall across the whole bus.
3. The only people who stick that landing were raised by circus cats.
4. Friday night. A man is riding the bus home when it skids on a wet curve, tips, and slams down on its side. Flames climb out of the engine in back.
5. He punches the buckle and drops. There goes his ankle. He crawls to the front door. It's flat against the road. So he stands up to reach the windows overhead, right into the smoke. A few breaths, and he's down. He never made it home.
6. **But even when the bus is on its side and burning, Mike always comes home.**
7. First, his belt was on before the crash. In a rollover, that cuts your risk of dying by an estimated seventy-seven percent.
8. Now he braces. Feet on the seat below, one arm locked around the frame. Then he clicks it open, and climbs down slow.
9. Stay low. Smoke rises. The cleaner air is down by your knees.
10. Skip the front door. Look for the roof hatch. Most days, it's stuck up on the ceiling. Tonight the ceiling is a wall, and that hatch is a door. Turn the handle and push.
11. If it's jammed, find a window marked emergency exit, and have someone hold it up, because it can swing shut.
12. Leave the bag. Get a hundred feet away, upwind and clear of traffic, and call nine one one. Never go back in.
13. **Another day, another disaster. And Mike always comes home.**

## 画の指示
- **位置の約束**：バスは右側を下にして倒れる。乗り口（右前）は路面でふさがる。天井は横の壁。左の窓が真上。通路は横に走る。座席は壁から横に生える。どのカットでもこの向きを守る。人の重さの向き（髪、服、ネクタイ、荷物、落ちる物）も守る。
- 1：横だおしの車内、上側の座席でベルトにぶら下がる男。うしろに炎。赤いバックルへ指がのびる。0.3秒目から動いている。大きな見出し（2行）「BUS FLIPPED AND BURNING? / DON'T HIT THAT BUTTON」（2行目は赤）。
- 2：バスを輪切りにした図。人型の位置と、落ちる向きの矢印。
- 3：ギャグ。スポットライトのサーカスの輪の中、全身タイツの男が宙返りして完ぺきに着地、うしろの台で猫3匹が「10」の札を上げる。既存の作品のまねはしない。
- 4：雨の夜の道。バスが曲がり道ですべり、傾き、横だおしになってすべる。火花、割れたガラス、うしろのエンジンから炎。**ここがこの動画でいちばん派手な画**。外から2〜3カット、車内1カット。
- 5：失敗の男（`npc_man`）。上の札 ✕「UNBUCKLES WITHOUT BRACING」「TRIES THE BLOCKED DOOR」「STANDS UP IN THE SMOKE」。最後は煙の中へ倒れ、落としためがねに火の光が映って、暗くなる。血や焼けた体は見せない。
- 6：Mike の登場。逆さ気味の車内、落ち着いた顔の寄り。火の明かりがほおに当たる。**左手首の赤いヘアゴム**を一瞬見せる。
- 7：事故の前に、かちっとベルトをする手（回想を1カット）。大きな数字「-77%」、小さく「estimated risk of death in a rollover (NHTSA)」。
- 8〜10：上の札 ✓「BRACE FIRST, THEN UNBUCKLE」「STAY LOW」「ROOF HATCH = YOUR DOOR」。煙の層が天井側（上）にたまり、下がすんでいるのを見せる。ハッチの所で、立っているバスの図がくるっと90度回って横だおしになる図解を1つ。Mike は両手でハンドルを回し、肩で押しあける。緑のコートの女性を先に出す。
- 11：図解か1カット。真上の非常窓を、Mike が片腕で押し上げて支える。
- 12：荷物に ✕。Mike と乗客が道ばたを離れていく。うしろでバスが炎に包まれる（爆発はさせない）。「100 ft（about 30 m）」。電話の画面に 911。
- 13：**夕方〜夜の玄関先。あたたかい灯り。すすけた Mike が歩いてきて、Emily が気づいて走り寄り、Mike が抱きしめる。Emily の足が少し浮く。最後の画は、抱き合う2人の胸から上。Emily は目を閉じて笑い、Mike の左手首の赤いヘアゴムが見える。1.5秒以上止めて終わる。** ここは時間をかけて、いちばん美しく描く。
- カメラ：手持ちの小さなゆれ、追いかけ、寄り。止まった引きの画を続けない。

## 字幕・札・音
- 字幕：Figtree Black（`shorts/fonts`）、白に太い黒ふち、1〜4語ずつ、声に合わせて。中心の高さ約72%。大事な語は黄 (#FFD93B)、禁止・危険は赤 (#FF4A3D)。顔と手元にかけない。
- 札：上から約8%、黒い角丸の帯に白い字、✓緑・✕赤。
- 声：Gemini `gemini-3.8-flash-tts`、低く落ち着いた男性の声（Charon、Algenib などを1文で聞きくらべず、書き起こしと高さの測定で1つに決める。前のシリーズの Orus とは変える）。速めの言い切り。`shorts/overseas/voice_batch.py` と `.claude/skills/gemini-tts-batch/SKILL.md` のまとめ読みを使う。**TTS の呼び出しは合計8回まで。1日の上限（429 per_day）に当たったら止めて `上限で停止` と `_work/mike/bus/STATUS.txt` に書く。Lite へは切りかえない。API キーの値は表示しない。**
- BGM：低いうすい緊張の曲を自分で合成（外の曲は使わない）。13 であたたかい和音に変わる。声より 18dB 以上小さく。
- 効果音：タイヤ、衝突、ガラス、炎、きしみ、せき、バックル、ハンドル、サイレン（遠く）、✕ブザー、✓チャイム。全部自分で合成。
- 全体 −14 LUFS ±0.5、ピーク −1 dBTP 以下。

## 進め方（この順で。途中で止まらない）
1. 声を録り、時刻を決める。
2. **下書き**：全カットを低い画質（360x640、8〜12fps）で通し、`_work/mike/bus/animatic.mp4` と 1秒ごとの一覧 `animatic_sheet_*.jpg` を作り、自分で全部見て直す。ここで `_work/mike/bus/animatic.flag` を作って**いったん終える**（依頼主側の確かめを受けてから本番に進む）。
3. 本番は別の指示で始める。

## 出す物
- コード：`shorts/mike/bus/`（`script.py`, `timing.json`, `set_bus.py`, `shots.py`, `overlay.py`, `sound.py`, `film.py` など）
- `_work/mike/bus/` に途中の物。
- コミットと push はしない。`shorts/mike/` と `_work/mike/` のほかは変えない（`shorts/overseas/voice_batch.py` は読みこみだけ）。
