"""Build the review note from measured Cycles wall times and the decoded edit."""

from script import *
import math


def read_costs():
    results = {}
    for line in (W / "cost2.tsv").read_text().splitlines():
        name, threads, spp, depth, render, total, first = line.split()
        results[name] = (int(threads), int(spp), int(depth), float(render), float(total), float(first))
    return results


def runtime(seconds):
    minutes = round(seconds / 60)
    return f"{minutes // 60}時間{minutes % 60:02d}分"


def report():
    costs = read_costs()
    assert costs.keys() == SHOTS.keys()
    fps = 24
    count = math.ceil(END * fps)
    unique = math.ceil(ROWS[-1][-1][-1] * fps) + 1
    audio = json.loads((W / "audio2_measurement.json").read_text())

    def calc(factor, save_hold=True):
        table = []
        time = load = 0
        for i, (name, (a, b)) in enumerate(SHOTS.items(), 1):
            threads, spp, depth, dt, wall, first = costs[name]
            frames = math.ceil(b * fps) - math.ceil(a * fps)
            if save_hold and name == "hug":
                frames -= count - unique
            cost = dt / (factor if threads == 2 else 1) + wall - dt
            load += first - wall
            time += cost * frames
            table.append(
                f"|{i:02d} {name}|{b - a:.2f}|{frames}|{threads}|{spp}|{depth}|{dt:.2f}|{wall:.2f}|{cost * frames / 60:.1f}|"
            )
        return time, load, "\n".join(table)

    time, load, table = calc(1.7)
    slow = calc(1.45)[0]
    nosave = calc(1.7, False)[0]
    old = (W / "PLAN_v1.md").read_text()
    gas = old[old.index("## 炎と煙") : old.index("## 仮編集")]
    recording = old[old.index("リポジトリ直下で実行") : old.index("下書きを更新する場合")]
    total = (time + load) * 1.15
    actual = sum(record[0] == 4 for record in costs.values())
    extrapolation = (
        f"全{actual}カットを4スレッドで測り、1コマの更新込み時間を描画枚数で加重平均した。初回読込とシーン構築は各カット1回、合計{load:.1f}秒を別計上した。15%の予備は合成・保存・エンコードと負荷の変動に充てる。連続描画が各見本より一律10%遅い場合は、さらに予備を含めて{runtime((time * 1.10 + load) * 1.15)}になる。"
        if actual == len(SHOTS)
        else f"4スレッドで計測した{actual}カットは実測値を使った。残る{len(SHOTS) - actual}カットは2スレッドの計測で、描画だけ1.70倍の高速化を仮定した。動きの更新時間をそのまま加え、描画枚数で加重平均した。初回読込とシーン構築は各カット1回、合計{load:.1f}秒を別計上した。15%の予備は合成・保存・エンコードと負荷変動のために取った。速度比1.45倍なら予備込みで{runtime((slow + load) * 1.15)}を見込む。"
    )
    note = f"""# BUS-001　改訂下書きと本番時間の見積もり

**{len(SHOTS)}カット、仮尺{END:.3f}秒。** まだ本番の連続描画と本録音は開始していない。初版の見積もりと試験記録は `PLAN_v1.md` に保存した。

## 本番を24 fpsで描いた場合

4スレッドでの加重平均は **{time / unique:.2f}秒／描画コマ**。描画と動きの更新で **{runtime(time)}**、シーン準備と15%の予備を含めて **{runtime(total)}** を見込む。8時間枠に対する試算上の余裕は{(28800 - total) / 60:.0f}分。

- 仮尺を切り上げて{count:,}コマ。カメラは移動中の毎コマ更新する。最後は映像を1.875秒静止させるため、最後の姿勢を1枚描いて{count - unique}コマ分を複製する。描画対象は{unique:,}コマ。最後まで重複描画した場合は描画だけで{runtime(nosave)}。
- 指定の平均16秒で{count:,}コマをすべて描くと{runtime(count * 16)}かかる。8時間を守るには、静止を除いた{unique:,}コマで平均{28800 / unique:.2f}秒以内、準備と15%の予備まで含めると平均{(28800 / 1.15 - load) / unique:.2f}秒以内が目安となる。
- {extrapolation}
- 並走する人物作業の負荷、構図、髪の量、モデル更新で時間は変わる。録音後の確定尺で再計算し、本番前には特に顔と髪の寄りで数コマ続けて確認する。余裕が足りなければ8サンプルの寄りを6で再測定する。JPEG品質96でカットごとに書き出し、動画にまとめて確認する。

## 描画と見本

Cycles CPU、720×1280。6〜8サンプル、最大反射3回。人物には軽量髪を使い、AgXとOpenImageDenoiseで仕上げる。屋内と路面の大半は直接光と鏡面反射中心で、玄関とサーカスは拡散反射を1回まで計算。図は法線を使う簡易照明と8サンプルの輪郭処理で、ノイズ除去なし。にじみの範囲を高輝度部に限定し、黒レベルと細部を調整してLanczosで1080×1920へ拡大した。

`look2_カット名.jpg` が各カットの見本。図には説明を入れた。`contact2.jpg` は字幕・札入りの時系列一覧。原寸の描画結果は `stills2/`、計測は `cost2.tsv` のカットごとの最終行。表の「描画」は保存込み、「更新込」は動きも含む秒数で、いずれも実測。最後の列は4スレッドでカット全体に要する見込み時間（分）。

|番号とカット|尺（秒）|描画枚数|実測スレッド|サンプル|最大反射|描画|更新込|見込み分|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
{table}

## 演出と仮時刻

- 保存済みCharon試し録音は15語、{15 / DATA["reference_wps"]:.2f}秒、{DATA["reference_wps"]:.3f}語／秒。13段落289語から仮時刻を作り、最終段落の読みを0.65秒長くした。字幕は117組。カットと動きの起点を段落番号と語句で指定し、各カット内の進行率で追従させた。
- 横転は{SHOTS["curve"][0]:.2f}〜{SHOTS["engine"][1]:.2f}秒。低い正面、後輪、車内、路面からの横転、横滑りから停止と発火までの5カット。接地は「slams」。第4段落の「side」と「Flames」の間に{SLIDE_PAUSE:.3f}秒の無音区間を声のトラックに挿入し、効果音を残す。煙と炎は車体後方から始まる。
- 第10段落の「and」と「push」の間に段落末から{EXIT_PAUSE:.2f}秒を移した。肩でハッチを押し開け、緑のコートの女性が外へ降りたところに「push」が重なる。「If it's jammed」の頭で非常窓に切り替える。路肩は支え合う近景、引き、手の電話の順。
- 帰宅は{SHOTS["porch"][0]:.2f}秒からの{END - SHOTS["porch"][0]:.2f}秒。足元から顔、Emilyの表情、横移動、抱きとめて持ち上げる回り込み、水平の寄り。声の前に和音を変え、閉眼後の静止を残した。新版のEmilyでは `JoyTears` を上げて目を開き、その後 `Smile` へ移行する。旧版では利用可能なキーだけを使う。
- 車体前方は−Y、乗り口側は−X。Y軸回り−90度で右側を下に倒す。モデルはカット構築ごとにファイルから読み、差し替え中の読込失敗は待って再試行。手指、腕、足は骨の長さで解き、腰、胸、視線、まばたき、呼吸は位相をずらす。指と小道具の接触は目標点への位置合わせであり、服や指の衝突計算は行っていない。モデルの差し替え後は寄りで再確認する。

{gas}
## 下書きの確認

`animatic2.mp4` は360×640、8 fps、{math.ceil(END * 8)}コマ、{math.ceil(END * 8) / 8:.3f}秒。ステレオAAC、48 kHz。BGMと効果音は合成、本編の声は無音。AAC化後は **{audio["input_i"]} LUFS、{audio["input_tp"]} dBTP**（`audio2_measurement.json`）。実声を入れたときは再測定する。

秒ごとの一覧は完成動画をデコードした `animatic2_sheet_01.jpg` から `04.jpg`。0秒から78秒まで。下書きはCycles 1サンプルを基本に、人物等に簡易照明を使う。髪や反射の粒、布の細部、炎の照り返しは見本で確認できる。終止の静止には今回の抱擁の見本を縮小して使った。素材と出どころは `shorts/mike/bus/ASSETS.md` に記載した。

## 差し替えと再生成

{recording}
`python -B shorts/mike/bus/draft.py` で音声・時刻・モデルの変更後に全カットの下書きを作り直せる。入力が同じときだけ `--resume` で再開可能。見本と静止画まで更新する場合は次の順に実行する。

```sh
python -B shorts/mike/bus/film.py look all
python -B shorts/mike/bus/edit.py --hold looks assemble sheets
python -B shorts/mike/bus/estimate.py
```

初版と今回のファイル名を分けた。今回の確認の印は `animatic2.flag`。本番の開始は別の指示を待つ。
"""
    (W / "PLAN.md").write_text(note)


if __name__ == "__main__":
    report()
