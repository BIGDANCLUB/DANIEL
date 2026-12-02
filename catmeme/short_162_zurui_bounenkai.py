"""ショート162：忘年会でいちばんずるいのは誰？（12/2 ユーザー指定：新しい型「この中で一番ずるいのは誰？」）。約59秒。

python3 catmeme/short_162_zurui_bounenkai.py → out/short_162_zurui_bounenkai.mp4
- 12/2 猫ミーム全体の分析（research/market_catmeme_20261202.md）：質問・クイズ型がいちばん伸びている（平均3.7万/日）。
  参考：まったり猫ミーム「職場で一番損するのは誰？」「ママのゲーム禁止令 本当にズルいのは誰？」＝コメント欄で言い合いになる
- 12/2 ユーザー指定：人の悪意や正義感をあおるテーマ。比較ではない
- 作り：4人を1人ずつ「やったこと」→「本人の言い分」で見せる（言い分があるので、どの人を一番ずるいと思うかが割れる）→
  最後に4人を並べて「一番ずるいのは誰？」「A〜Dでコメントして」。固定コメントも「A〜Dで投票」
- 実在の人・会社はけなさない（よくある話のイメージ）
"""
import os

import world_short as Wd

ST = 'bg13_izakaya'
TAG = "忘年会で一番ずるいのは誰？"
P = [   # (記号, 役, 猫, やったこと, 言い分)　12/2 ユーザー指定：もっと小狡く・人間の汚さとリアルさを出す
    ("A", "先輩", "cocky_dj_cat", "幹事は新人に丸投げ\n店の不満だけ\nみんなの前で言う", "「俺の時は\nもっと大変\nだったけどな」"),
    ("B", "同期", "ignore_orange_cat_sniffed", "会費4000円を\n「細かいのない」で\n3000円だけ払う", "「今度\nコンビニで\n何かおごるよ」"),
    ("C", "課長", "rizz_cat_rizz", "「今日は俺のおごり！」\n翌日しれっと\n経費で精算", "「部下を労うのも\n仕事だからね」"),
    ("D", "後輩", "dance_filmed_by_gray_cat", "「熱っぽいので」と\n欠席した夜\nインスタに別の飲み会", "「ストーリーは\n親しい友達だけに\nしてたのに」"),
]


def cuts():
    out = [Wd.solo(ST, TAG, "職場の忘年会\nいちばん小狡い\nのは誰？", "think_chin_paw_orange_cat", dur=3.6, se="pikon", big_say=True)]
    for k, role, cat, did, why in P:
        out.append(Wd.solo(ST, f"{k}　{role}", did, cat, label=f"{k} {role}", dur=6.0, se="don_hit"))
        out.append(Wd.solo(ST, f"{k}　{role}の言い分", why, cat, label=f"{k} {role}", dur=4.4, keep_cat=True))
    grid = [(k, c, x, b) for (k, _, c, _, _), (x, b) in zip(P, [(290, 1100), (790, 1100), (290, 1640), (790, 1640)])]
    last = dict(kind="solo", bg=ST, tag="一番ずるいのは誰？", say=None, tag_style="red", flag=None, lines=False, big_say=False, dur=10.0,
                fixed=True, no_pop=True, se="jan", keep_cat=True,
                cats=[Wd._cat(c, x, 420, 460, b, f"{k}", mute=True) for k, c, x, b in grid])
    out.append(last)
    out.append(Wd.solo(ST, "コメントで教えて", "あなたは\nA・B・C・D\nどれだと思う？", "call_customer_service_cat", dur=3.6, big_say=True))
    return out


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}忘年会で", 96, Wd.BLACK, 95), ("{y}一番ずるいのは誰？", 96, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_162_zurui_bounenkai.mp4"), os.path.join(Wd.HERE, "out", "short_162_zurui_bounenkai_preview"))
