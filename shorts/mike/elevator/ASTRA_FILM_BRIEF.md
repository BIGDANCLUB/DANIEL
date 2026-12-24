# 第2話 ELV-002「エレベーターが落ちても、Mike は必ず帰ってくる」（Astra への依頼書）

先に読む：`shorts/mike/SERIES.md`（型と**出だし4秒の型**）、`shorts/mike/elevator/FACTS.md`、`shorts/mike/models/README.md`、`shorts/mike/bus/REPORT.md`（関節で守ること）。
人物・姿勢・字幕・音・結合の仕組みは `shorts/mike/bus/` と `shorts/mike/coldopen/` を手本にする。**`shorts/mike/bus/` は書きかえない**（完成品のハッシュが変わる）。

## 形
- 1080x1920、24fps、80〜92秒、28〜34カット、全画面。720x1280 で描いて拡大。本番の描画は合計8時間以内。

## 台本（英語。数字と安全の文は変えない）
1. **If your elevator drops out from under you, and you want to live, don't jump.**
2. Fall a hundred feet, and you hit bottom at about fifty-five miles an hour. Your best jump? Maybe six.
3. The only one who can time that jump is a kangaroo with a stopwatch.
4. Late night at the office. A man rides down alone. Then, a bang overhead. A cable snaps, the lights flicker, and the car takes off down the shaft.
5. He hammers every button. Nothing. So he waits for the bottom, and he jumps. The brakes bite first. He slams into the floor, and there goes his knee. Now the car is hanging between floors. He pries the doors open and starts to climb out. He slips. And under that gap is nothing but shaft. He never made it home.
6. **But even when the elevator falls, Mike always comes home.**
7. First, he doesn't panic. Most elevators hang from four to eight cables, and typically, just one can hold the car.
8. Still dropping? He gets down. Flat on his back, spread out, so the hit lands across his whole body, not just his legs. Arms over his face and head. Pieces of the ceiling can come down. It's no guarantee. It's his best shot.
9. Up top, a governor feels the car going too fast. It trips, and steel jaws under the car bite the rails.
10. It stops between floors. And this is where people die. In one year, two men in New York were killed trying to climb out of stuck elevators.
11. So he leaves the doors alone. He hits the alarm, picks up the phone, and waits at the back. No answer? Call nine one one.
12. Then he stays put until trained rescuers open the doors from outside.
13. **Another day, another disaster. And Mike always comes home.**

## 出だし4秒（1 の声の間。題名は4秒間ずっと：「ELEVATOR FALLING?」白 / 「DON'T JUMP」赤）
| 秒 | 絵 |
|---|---|
| 0:00〜0:01.3 | 落ちる箱の中で体が浮きかけ、男がボタンを全部たたく |
| 0:01.3〜0:03 | 扉をこじ開けようとする → 思いきり跳ぶ（顔と手を題名に重ねない） |
| 0:03〜0:04 | 床にたたきつけられ、目を閉じて動かなくなる |

## 画の指示
- **位置の約束**：扉は手前（カメラ側の壁は外してよい）、操作盤は扉の右、奥の壁は鏡と手すり。落ちている間は、髪・ネクタイ・書類が軽く浮く。止まる時は全部が床へ落ちる。
- 2：図解。縦の穴と箱。「55 mph」と「6 mph」の矢印の長さを正しい比で。
- 3：ギャグ。制服のカンガルーがストップウォッチを見て、箱の中で跳ぶ。
- 4：外から。穴の中、ロープの束の1本が切れてはねる。箱が落ちていき、階の明かりが流れる。**いちばん派手な画**。
- 5：失敗の男は `npc_man` と別の服（こげ茶の上着、ネクタイ）。札 ✕「TIMES A JUMP」「PRIES THE DOORS」「CLIMBS OUT」。最後は、床と階のすき間から手が消え、落ちたくつが暗い穴へ消える。血や落ちた体は見せない。
- 6：Mike の登場。左手首の赤いヘアゴム。同乗の女性（緑の上着）がいる。
- 7〜8：札 ✓「ONE CABLE CAN HOLD IT」「FLAT ON YOUR BACK」「COVER YOUR HEAD」。Mike が女性にも手ぶりで教え、2人とも寝る。寝る姿勢は、かかとから頭まで床につけ、両腕を顔と頭の上に。
- 9：調速機（回る車輪とおもり）→ 箱の下のくさびがレールをはさみ、火花。札 ✓「THE BRAKES GRAB THE RAILS」。
- 10〜12：札 ✓「LEAVE THE DOORS ALONE」「ALARM, PHONE, WAIT」。2人は奥の壁のまん中で扉の方を向いて待つ。最後は消防士が外から扉を開き、光が入る。先に女性、次に Mike。
- 13：第1話と同じ玄関先と抱擁（膝を伸ばし、前かがみで力強く）。Mike の服のよごれと時刻だけ変える。最後の画を1.5秒以上止める。

## 関節で守ること
- 腕を頭の上まで上げる時は鎖骨も上げ、ひじを外へ向ける。ひじをカメラへ突き出さない。寝る・しゃがむ姿勢は、原寸の静止画で肩・ひじ・手首・ひざ・そでを確かめてから通しで描く。

## 字幕・声・音
- 字幕と札は第1話と同じ。声は Gemini の第1話と同じ声。まとめ読みで、呼び出しは合計6回まで。429 per_day なら止めて報告する。API キーの値は表示しない。
- 効果音：ロープの切れる音、風、きしみ、金属ブレーキ、ベル、せまい箱の響き、警報、扉。全部自分で合成。−14 LUFS ±0.5、ピーク −1 dBTP 以下。

## 進め方
1. 声 → 時刻。2. 下書き `_work/mike/elevator/animatic.mp4` と1秒ごとの一覧を作り、いったん終える。3. 本番は別の指示で。
- コミットと push はしない。書きこむのは `shorts/mike/elevator/` と `_work/mike/elevator/` だけ。空き容量は約2GB。
