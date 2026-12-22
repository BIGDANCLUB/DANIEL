"""Report measured render costs and temporal checks for the third lighting review."""

from reel import *
import numpy as np


def runtime(seconds):
    minutes = round(seconds / 60)
    return f"{minutes//60}時間{minutes%60:02d}分"


def costs():
    old = {}
    for row in (W / "cost2.tsv").read_text().splitlines():
        n, threads, spp, b, render, dt, elapsed = row.split()
        old[n] = (int(threads), int(spp), int(b), float(dt), float(elapsed))
    result = {}
    for row in (W / "cost3.tsv").read_text().splitlines():
        n, k, threads, spp, b, render, dt, elapsed = row.split()
        result.setdefault(n, {})[int(k)] = (int(threads), int(spp), int(b), float(dt), float(elapsed))
    return old, result


def report():
    old, result = costs()
    timing = []
    motion = []
    drawing = setup = 0
    count = math.ceil(END * FPS)
    for i, (n, (a, b)) in enumerate(SHOTS.items(), 1):
        frames = math.ceil(b * FPS) - math.ceil(a * FPS)
        changed = n in CHANGED
        logs = list(result[n].values()) if changed else [old[n]]
        if changed:
            keys, run = indices(n)
            assert all(k in result[n] for k in keys + run)
            if n == "hug":
                assert len(logs) == frames
        assert all(th == 4 and s in (6, 8) and depth == 3 for th, s, depth, _, _ in logs)
        seconds = np.mean([dt for *_, dt, wall in logs])
        setup += min(wall - dt for *_, dt, wall in logs)
        drawing += seconds * frames
        timing.append(
            f"|{i:02} {n}|{frames}|{len(logs) if changed else '第2稿'}|{logs[0][1]}|{seconds:.2f}|{seconds*frames/60:.1f}|"
        )
    temporal = 0
    for n in SERIES:
        j = json.loads((DIR / "compare" / (n + ".json")).read_text())
        a, b = SHOTS[n]
        x = np.array(j["stats"])
        assert x.shape == (5, 9) and np.isfinite(x).all()
        temporal += j["seconds"] / 6 * (math.ceil(b * FPS) - math.ceil(a * FPS))
        valid, before, fine, lo, p95, after, fine2, lo2, q95 = x.mean(0)
        motion.append(
            f'|{n}|{j["frames"][0]}–{j["frames"][-1]}|{valid:.0%}|{before:.2f} → {after:.2f}|{fine:.2f} → {fine2:.2f}|{lo:.2f} → {lo2:.2f}|{p95:.2f} → {q95:.2f}|'
        )
    total = (drawing + setup + temporal) * 1.15
    poses = json.loads((DIR / "hug3.json").read_text())
    prev = (W / "PLAN_v2.md").read_text()
    rec = prev[prev.index("リポジトリ直下で実行") : prev.index("`python -B shorts/mike/bus/draft.py`")]
    note = f"""# BUS-001　第3稿の画質・動きの確認

**仮尺{END:.3f}秒、{len(SHOTS)}カット。** 第2稿の映像と計測記録はそのまま残した。初回の炎・煙の比較は `PLAN_v1.md`、第2稿の計測表は `PLAN_v2.md`。本編の音声リクエスト、全編の本番描画は未実施。

## 見本

- `look3_カット名_01.jpg`、`02`、`03` は先頭・中央・末尾の実コマ。全{len(CHANGED)}カット、{3*len(CHANGED)}枚。720×1280で描画し、色調整と効果を加えて1080×1920へLanczos拡大。個別見本は字幕なし。`contact3.jpg` は仮字幕と札を入れた一覧で、横に3コマずつ時系列に並ぶ。
- `gesture3.jpg` はハッチを回して押す、左右の足を順に移してから手を掛け替える、せき込んで身をかがめる動きの追加9枚。
- `hug3.mp4` は寄りの全{len(poses)+1}コマ、24 fps、字幕・音声なし。1コマずつ描画した。完成ファイルもデコードして全隣接対に変化があることを確認した。最終行の発話後も同じコマの複製はない。
- `review3/カット名/コマ番号.jpg` がCycles直後の画像。`review3/compare/カット名_pairs.jpg` は6コマの比較で上段が処理前、下段が処理後。比較は両段に同じ雨や火花を合成している。処理後の6枚も同じフォルダに保存。実測値は `cost3.tsv` と `review3/compare/カット名.json`。

## 24 fpsでのちらつき検査

指定の2区間を10カットに分け、各カットで連続した6コマをカット境界を越えずに検査した。フレーム番号は冒頭を0とする。間隔は1/24秒。Cycles CPU、4スレッド、最大反射3回、固定6または8サンプル、AgX、OpenImageDenoise。乱数のシードは固定。顔や髪の寄りは8サンプル。背景の電飾は外し、街灯と向かいの家の窓を光源として配置した。

前後各1枚の画素を、双方向のオプティカルフローで中央の画素に合わせる。往復の位置誤差が大きい所、色が変わった所、隠れた所では混合を弱める。最大の重みは中央1に対して隣は各0.79。毎コマ元の画像から計算し、結果を次のコマへ戻さない。雨、火花、文字はその後で描く。カットをまたいだ混合はしない。先頭と末尾は片側だけで処理する。

表は同じ位置を追跡できた領域（信頼度0.36超）での輝度差の絶対値を0〜255で示す。5組の平均。細部は差分から標準偏差2.25画素のぼかしを引いた成分、低周波はぼかした成分。数値には、実際の光の変化と位置合わせの残差も含む。照明の明滅を含めた全画面の均一さを求める試験ではない。

|画|連続コマ|追跡範囲|平均差 前→後|細部 前→後|低周波 前→後|95百分位 前→後|
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(motion)}

{(DIR/"observations.md").read_text().strip()}

## 本番の所要時間

全{count:,}コマを毎秒24コマで計算。静止の節約は計上していない。**描画と動きの更新で平均{drawing/count:.2f}秒／コマ、計{runtime(drawing)}**。初期化{setup:.0f}秒、見せ場の時間方向の処理約{temporal/60:.1f}分に、負荷変動・仕上げ・符号化の余裕15%を加えて **{runtime(total)}**。8時間枠との差は{(28800-total)/60:.0f}分。描画だけが一律10%遅くなると予備込み{runtime(total+drawing*.115)}。上限を守る目安は平均{(28800/1.15-setup-temporal)/count:.2f}秒／コマ。実声に差し替えたときは確定尺と各カットの枚数で再計算する。

変更した画は第3稿で実測した各コマの平均。ほかは第2稿の同設定での実測を再利用。シーンの準備はカットごとに1回とし、列の秒数には動作更新とJPEG保存を含めた。予算は実測に基づく推定。マシン負荷とカメラ位置で実時間は変わる。

|カット|本番枚数|計測枚数または出典|サンプル|秒／枚|描画分|
|---|---:|---:|---:|---:|---:|
{chr(10).join(timing)}

## 編集とモデル

- 13段落289語の仮時刻を引き続き使用。横転と着地は承認時の時刻を維持し、「of the engine」で後部から車体全体へ切り替える。発火は先細りの21本の噴流を異なる位相で重ね、煙の幅を上ほど広げる。回転ぶれは車軸の向きに合わせた投影面で計算した。
- 手の接触、踏み替え、すそや髪の流れは骨と形状の制御による近似。人物は各カットの構築時に読み込み、シーン内のシャツのRipをゼロにして下地も隠す。すすと汗はそのまま。元の人物ファイルに書き込まない。
- 帰宅は{END-SHOTS["porch"][0]:.2f}秒。Emilyの反応は1.50秒。JoyTearsは0から0.8、まばたき1回、笑顔へ移行。3歩の接地に足音を同期する設定。抱き上げ後はMikeが息を吐き、Emilyがほおを寄せて指を曲げる。カメラは最後まで水平にゆっくり近づく。

## 再生成

次は現在の時刻・モデルでの再生成例。入力を変えたときは古い途中結果を使わない。見せ場で連続描画を仕上げるときは `stability.stream` にカットごとの画像列を渡す。`hug3.py` が実装例。

```sh
cd shorts/mike/bus
python -B reel.py --whole $(python -B -c 'from reel import CHANGED; print(*CHANGED)')
python -B finish3.py
python -B hug3.py
python -B estimate.py
```

## 録音の準備

{rec.strip()}
"""
    (W / "PLAN.md").write_text(note)


if __name__ == "__main__":
    report()
