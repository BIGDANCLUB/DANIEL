"""Write the scene-by-scene translation and measured QC sections to REPORT.md."""

import json
import re
from film import COUNT, DURATION, LINES, W, START
from studio import HERE, OUT
from budget import used

p = HERE / "REPORT.md"
head = p.read_text().split("## 台本と日本語の意味")[0].rstrip()
script = [
    "## 台本と日本語の意味",
    "",
    "開始は映像の切り替え時刻です。右端は [FACTS.md](FACTS.md) の項目です。場面名は部分再描画の指定にも使えます。日本語の作画指示、見出し、黄色の名前は [script.py](script.py) にあります。",
    "",
    "|開始秒|場面|英語|日本語の意味|FACTS|",
    "|---:|---|---|---|---|",
]
for i, l in zip(START, LINES):
    script.append(f'|{i/30:.2f}|{l["scene"]}|{l["text"]}|{l["meaning"]}|{l["facts"]}|')
if (W / "review.json").exists() and (W / "verification.json").exists():
    data = json.loads((W / "verification.json").read_text())
    text = json.loads((W / "text.json").read_text())
    review = json.loads((W / "review.json").read_text())
    v2 = json.loads((W / "comparison.json").read_text())
    t = data["totals"]
    assert not (data["issues"] or text["problems"] or t["filled"])
    metrics = [
        "## 完成版の計測",
        "",
        "映像はH.264、BT.709、yuv420p、30fps。音声はAAC、48kHz、ステレオです。ffprobeで映像、音声、コンテナの尺とコマの表示時刻を照合し、完成版をデコードしてebur128で測りました。",
        "",
        "|動画|バイト数|長さ|音量|真のピーク|",
        "|---|---:|---:|---:|---:|",
    ]
    for name in ("GF-008", "GF-008_720p"):
        path = OUT / (name + ".mp4")
        probe = json.loads((W / (name + "_probe.json")).read_text())
        v, a = probe["streams"]
        log = (W / (name + "_levels.txt")).read_text()
        loud = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1]
        peak = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)[-1]
        assert (
            int(v["nb_frames"]) == COUNT
            and int(probe["format"]["size"]) == path.stat().st_size
        )
        work = "../../../_work/overseas/goldfish_v2/" + name
        metrics.append(
            f'|[{v["width"]}×{v["height"]}](../../../_work/overseas/out/{name}.mp4)|[{path.stat().st_size:,}]({work}_probe.json)|[{DURATION:.2f}秒]({work}_pts.txt)|[{loud} LUFS]({work}_levels.txt)|{peak} dBTP|'
        )
    metrics.extend(
        [
            "",
            f"""- [新旧の照合](../../../_work/overseas/goldfish_v2/comparison.json)で、v1とv2は各解像度で圧縮後の音声データのSHA-256が一致しました。各コマの記録を照合し、{v2['counts']['v1_frame_word_and_position']:,}コマで場面、字幕の語と位置、見出しと名前の文言が一致しました。
- 鉢と水槽が映る{v2['counts']['vessel']:,}コマで、容器の投影幅は画面幅の{v2['vessel_width'][0]:.1%}〜{v2['vessel_width'][1]:.1%}、中心は画面上端から{v2['center'][0]:.1%}〜{v2['center'][1]:.1%}です。上から見た鉢では内側の水面を基準にしました。容量表示の1行目は文字が跳ねる間も縁を含む文字枠の高さが主の行の{v2['volume_min_height_ratio']:.1%}以上です。
- 全{v2['counts']['solid_background']:,}コマで、1語字幕が最大に弾んだときの外接枠に上下左右8px以上の余裕を取り、文字を描く前の背景画素がすべて同色であることを確認しました。字幕と金魚、砂利、水草、道具の重なりは0件です。
- [全コマの集計](../../../_work/overseas/goldfish_v2/verification.json)で、{COUNT:,}コマ、延べ{t["labels"]:,}個の文字枠を検査。金魚と文字、文字同士の重なり、画面外へのはみ出しは0件です。白の字幕は画面高の約74%で、天板または水に直接重ねました。見出しは白、黄色の名前7種類はすべて基準73px、いずれもFigtree 900です。[字幕の記録](../../../_work/overseas/goldfish_v2/text.json)では最短{text['minimum']}コマ、3コマの語は{text['three_frames']}語です。
- 寄りの{data['close_count']:,}コマで、金魚の投影幅は最小{data['close_min'][0]:.1%}、中心の高さは{data['close_min'][1]:.1%}〜{data['close_max'][1]:.1%}。最長の場面は{review['max_shot_seconds']:.2f}秒です。横から見た鉢と水槽では、投影した金魚の頂点と、ガラス内側の目安、水面、砂利の上端を照合しました。
- [黒い面](../../../_work/overseas/goldfish_v2/surfaces.csv)の検出は全{COUNT:,}コマで0件です。第5話と同じ木の面の再投影と8方向の連結検査を使用。固定カメラの室内2種類について板のマスクを再利用し、毎コマの合成後の色で延べ{data['boards']['area']:,}画素を検査しました。さらに、元の背景の輪郭、金魚の不透明部分と文字枠を除き、半透明の水やガラスを含む延べ{t['area']:,}画素も調べました。RGB全成分が55以下の画素は{t['dark']:,}個で、32画素以上つながったものはありません。
- [画像一覧の抽出記録](../../../_work/overseas/goldfish_v2/review.json)には本編の毎秒のコマと、冒頭33枚、ループ25枚、伏線12枚、顔24枚のコマ番号を収録しました。今回の作業領域と新旧の動画・確認画像、コードを合わせた使用量は約{used()/1e9:.2f}GBです。""",
        ]
    )
    before, after = head.split("## v2の再開と変更", 1)
    head = (
        before.split("## 完成版の計測")[0].rstrip()
        + "\n\n"
        + "\n".join(metrics)
        + "\n\n## v2の再開と変更"
        + after
    )
p.write_text(head + "\n\n" + "\n".join(script) + "\n")
