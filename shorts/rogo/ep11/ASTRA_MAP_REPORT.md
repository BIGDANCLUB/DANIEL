# 第11話の3D地図

[6本の見本](../../../_work/ep11_map/preview.jpg)を台本の順に並べました。最後のコマは `images/` に同じ名前のPNGで保存しました。

| 動画 | 長さ | 内容 |
| --- | ---: | --- |
| [全国の一の宮](clips/MAP1_ichinomiya.mp4) | 13秒 | 北海道神宮から波上宮まで、102か所が順に光ります。 |
| [関西](clips/MAP2_five_shrines.mp4) | 15秒 | 建部大社から住吉大社まで、車で5社を回ります。 |
| [九州](clips/MAP6_kyushu.mp4) | 13秒 | 福岡、佐賀、大分の6社を弧で結びます。 |
| [冬の佐渡](clips/MAP3_sado.mp4) | 15秒 | 新幹線は青、船は点線、両津から度津神社までは赤です。 |
| [関東](clips/MAP4_near_home.mp4) | 13秒 | 大宮から日帰りで行ける4社に線が伸びます。 |
| [諏訪湖](clips/MAP5_suwa.mp4) | 15秒 | 湖を回り込み、北の下社、南の上社の順に4つのお宮を示します。 |

[一の宮巡拝会の一覧](https://ichinomiya-junpai.jp/alllist/)と[地理院地図](https://maps.gsi.go.jp/)を参考にしました。道や線路の細かい曲がりは省きました。

6本とも1920×1080、30fps、H.264、音声なしです。動画から計60コマを取り出して札と位置を確認しました。最後の1秒は動きを止め、最終コマとPNGの一致も確認しました。

作成時は尺と語りの時刻のファイルがなかったため、仮の長さです。下の1行目で6本を作り直せます。`cut_lengths.json` があれば各場面の最長時間に0.9秒を足し、`timeline.json` があれば2文目の始まりに合わせます。2行目は佐渡だけを16秒にする例です。

```sh
python shorts/rogo/ep11/map_route.py
python shorts/rogo/ep11/map_route.py MAP3_sado --seconds 16
```
