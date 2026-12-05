"""ショート166：日本vs世界　上司より先に帰るまでの時間（world_short.py・段階でくらべる型・12/3 ユーザー指定：既存型・ネタ全振り）。59.9秒。

python3 catmeme/short_166_joshi_saki.py → out/short_166_joshi_saki.mp4
- 11/28 自分のチャンネル分析：伸びるのは「全員に自分の数字がある」×「札が時間・気温などの段階」
- 11/28 伸びた動画の字幕の書き方に合わせる＝短い言い切りと具体的な行動の対比、段階が進むほど極端、最後は札をひねって（失神）とスマホ猫と踊る猫
- 11/28 ユーザー指定：コメントを増やすため、字幕は極端かつ具体的でウケ狙い（iPhone18ProMAX のように）
- 12/3 ユーザー修正：終電 会社で飲み会？・タクシーは許されないから帰れ！／15分 軽く買い物／30分 部長から上司へTELが／1時間 上司「部長報告資料今日作れる?」／2時間 上司と資料チェック
- 右＝世界、左＝日本。札は定時から上司より先に帰るまでの時間。ネタ全振り。※よくあるイメージです（国や会社によって違います）
- 12/5 ユーザー指定：冒頭に見せ場（終電）を集中線つきで2.5秒→白く光って本編。札だけの時間を縮める（1段目は札と猫が同時）
- Wd.vs_rows（少し前の形・左に移っても右の字幕は残す・右の字幕は赤）。どの地域・国・人もけなさない
"""
import os

import world_short as Wd

ST = 'bg25_office_desk'


def cuts():
    # (札, 右の猫, 右の字幕, 左の猫, 左の字幕)
    rows = [
        ('0分', 'wave_waving_cat', 'Bye', 'despair_dramatic_kitten', '帰った瞬間\n社内チャットが\nざわつく'),
        ('5分', 'walk_white_duck', 'もう駐車場', 'peek_what_happen_cat', '上司の\nパソコンの音を\n聞き分ける'),
        ('15分', 'huh_huh_cat', '軽く買い物', 'work_typing_cat', '同じ資料を\n3回保存'),
        ('30分', 'flip_emo_cat_hair', '上司も\nもう家', 'stare_big_eyes_tabby_kitten', '部長から\n上司へTELが'),
        ('1時間', 'call_customer_service_cat', '人事に\n通報', 'scream_phone_orange_cat', '上司\n「部長報告資料\n今日作れる?」'),
        ('2時間', 'surprise_big_pupils_cat', 'ここに\n住んでるの？', 'sad_black_dog', '上司と\n資料チェック'),
        ('終電', 'scream_standing_marmot', '会社で\n飲み会？', 'stare_standing_marmot', 'タクシーは\n許されないから\n帰れ！'),
        ('上司が休み', 'dance_edm_cat', 'いつもと\n同じ', 'dance_three_kittens', '定時\nピッタリ\n全員消える'),
        ('上司が先に', 'blank_black_cat_zoning_out', '（失神）', 'dance_filmed_by_gray_cat', '5秒後に\nフロアが\n無人'),
    ]
    cs = Wd.vs_rows(ST, rows, heads=('日本', '世界'))
    # 12/5 ユーザー指定（参考：日本vs海外 お風呂の温度の冒頭）：
    # 1) 最初の2.5秒に見せ場（終電）を両方の猫・両方の字幕つきで、背景はオレンジと黒の集中線。そのあと白く光って本編へ
    hook = dict(cs[6 * 3 + 2], dur=2.5, rays=True, se="explosion_chudoon")
    hook["cats"] = [dict(q, h=780, w=520) for q in hook["cats"]]   # 参考どおり見せ場の猫は大きく（見出しに少しかかってよい）
    # 2) 札だけの時間（字幕が出てから猫が動き出すまで）を縮める：1段目はなし（札と猫が同時）、ほかは0.35秒
    out = [hook]
    for k in range(len(rows)):
        a, b, c = cs[3 * k: 3 * k + 3]
        if k == 0:
            b = dict(b, flash_in=True)
        else:
            out.append(dict(a, dur=0.35))
        out += [b, c]
    # 3) 縮めた分は猫が出ている時間にまわして、全体は 59.9 秒のまま
    fixed = sum(c["dur"] for c in out if c is hook or c["dur"] == 0.35)
    rest = [c for c in out if not (c is hook or c["dur"] == 0.35)]
    k = (59.9 - fixed) / sum(c["dur"] for c in rest)
    for c in rest:
        c["dur"] *= k
    return out


if __name__ == "__main__":
    Wd.run(cuts(), Wd.rich_band([("{y}日本vs世界", 96, Wd.BLACK, 95), ("{y}上司より先に帰るまでの時間", 90, Wd.BLACK, 245)], 0, 330),
           os.path.join(Wd.HERE, "out", "short_166_joshi_saki.mp4"), os.path.join(Wd.HERE, "out", "short_166_joshi_saki_preview"))
