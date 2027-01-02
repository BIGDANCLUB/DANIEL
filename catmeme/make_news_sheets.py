"""ニュース解説にはさむ「猫の形の手書きメモ」（小道具）を作る（12/25 ユーザー指定）。

python3 catmeme/make_news_sheets.py → parts/news/<回>/memo_*.png（背景が透明・約1040x760）。絵にするのは入っている Playwright（Chromium）。
ユーザーの指定：①そんなに詳しくなくていい。画面の1/2〜1/3くらい ②猫っぽい可愛い形 ③AIが作った資料らしさを出さない。
→ きっちりした箱・見出しの帯・アイコンの並びはやめて、猫の頭の形の付せんに手書きの字（Yusei Magic）で3行だけ書く。
   少し斜めに貼る・マスキングテープ・蛍光ペンの線・肉球のはんこ。紙の色やかたむきは1枚ずつ変える。ふちは少しゆらして手で切った感じに。
中身の出どころは research/news_sheets_20261225.md。ロゴ・写真・実在の人の名前は入れない。
"""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
INK = "#4a3528"
CSS = '''
@font-face{font-family:"YM";src:url("file://%s/fonts/YuseiMagic-Regular.ttf")}
*{box-sizing:border-box;margin:0}
html,body{background:transparent}
body{width:1040px;height:760px;overflow:hidden;font-family:"YM";color:%s}
.wrap{position:absolute;left:20px;top:14px;width:1000px;height:720px;transform-origin:50%% 55%%;filter:drop-shadow(0 12px 10px rgba(0,0,0,.30))}
.shape{position:absolute;left:0;top:0}
.tape{position:absolute;left:390px;top:70px;width:220px;height:56px;opacity:.82;background:repeating-linear-gradient(135deg,TAPE 0 16px,rgba(255,255,255,.55) 16px 24px)}
.txt{position:absolute;left:86px;top:160px;width:830px;white-space:nowrap}
h1{font-size:68px;font-weight:400;line-height:1.3;text-align:center;margin-bottom:18px}
h1 span{background:linear-gradient(transparent 68%%,ULINE 68%% 90%%,transparent 90%%);padding:0 12px}
p{font-size:58px;line-height:1.78}
p.s{font-size:50px;line-height:1.95}
mark{background:linear-gradient(transparent 55%%,#FFE14D 55%% 92%%,transparent 92%%);color:#c8281e;padding:0 3px}
.w{display:inline-block;min-width:WIDpx;font-size:.8em;color:#7a5a46}
.paw{position:absolute;opacity:.68}
.big .txt{left:66px;top:150px;width:868px}
.big h1{font-size:78px;margin-bottom:10px}
.big p,.big p.s{font-size:70px;line-height:1.6}
.big .paw{opacity:.38}
.bars{display:flex;align-items:flex-end;justify-content:space-around;height:300px;margin:0 6px 4px}
.c{display:flex;flex-direction:column;align-items:center;width:150px}
.c .v{font-size:36px;line-height:1.2}
.c .b{width:84px;border:5px solid %s;border-bottom-width:7px;border-radius:10px 12px 0 0;background:repeating-linear-gradient(115deg,#F7931A 0 9px,#FFB85C 9px 13px);filter:url(#w)}
.c .y{font-size:36px;line-height:1.3}
''' % (HERE, INK, INK)
PAW = ('<svg class="paw" style="STYLE" width="150" height="150" viewBox="0 0 100 100"><g fill="COL"><ellipse cx="50" cy="66" rx="24" ry="20"/>'
       '<ellipse cx="20" cy="42" rx="10" ry="13" transform="rotate(-20 20 42)"/><ellipse cx="40" cy="26" rx="10" ry="14"/><ellipse cx="62" cy="26" rx="10" ry="14"/>'
       '<ellipse cx="81" cy="43" rx="10" ry="13" transform="rotate(20 81 42)"/></g></svg>')


def memo(title, lines, paper="#FFF3B0", tape="#F49AB0", uline="#9ED8F0", rot=-2.0, seed=3, paw="right:54px;bottom:40px;transform:rotate(-16deg)", pawcol="#E0526A", wid=230, small=False, body=None, big=False):
    """big＝字を大きく（12/26 ユーザー指定：フーバーとペプシ。1行は12字くらいまで。ビッサムの3枚は完成ずみなので元の大きさのまま）"""
    css = CSS.replace("TAPE", tape).replace("ULINE", uline).replace("WID", str(wid))
    ps = body or "".join(f'<p class="{"s" if small else ""}">{ln.replace("[[", "<mark>").replace("]]", "</mark>")}</p>' for ln in lines)
    return (f'<!doctype html>\n<html lang="ja"><head><meta charset="utf-8"><title>{title}</title><style>{css}</style></head><body>\n'
            f'<svg width="0" height="0" style="position:absolute"><filter id="w" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="{seed}"/>'
            f'<feDisplacementMap in="SourceGraphic" scale="9"/></filter></svg>\n'
            f'<div class="wrap{" big" if big else ""}" style="transform:rotate({rot}deg)">\n'
            f'<svg class="shape" width="1000" height="720" viewBox="0 0 1000 720" style="filter:url(#w)"><g fill="{paper}" stroke="{INK}" stroke-width="7" stroke-linejoin="round">'
            f'<polygon points="66,210 150,8 336,130"/><polygon points="934,210 850,8 664,130"/></g>'
            f'<polygon points="125,163 167,62 260,123" fill="#F8B4C0"/><polygon points="875,163 833,62 740,123" fill="#F8B4C0"/>'
            f'<rect x="30" y="104" width="940" height="586" rx="52" fill="{paper}" stroke="{INK}" stroke-width="7"/>'
            f'<rect x="60" y="108" width="880" height="64" fill="{paper}"/></svg>\n'
            f'<div class="tape"></div>\n<div class="txt"><h1><span>{title}</span></h1>{ps}</div>\n'
            + PAW.replace("STYLE", paw).replace("COL", pawcol) + '\n</div>\n</body></html>\n')


def w(t):
    return f'<span class="w">{t}</span>'


def memo_big(title, lines, paper="#FFF3B0", tape="#F49AB0", uline="#9ED8F0", rot=-1.2, seed=3, pawcol="#E0526A", wid=230, fs=64, lh=1.5, PW=1400, PH=840):
    """大きいメモ（12/27 ユーザー指定：くら寿司「付箋でもっと大きく詳細に」「2ページに分かれてもいい」）。画面の横7割・4〜5行。字は大きいまま、紙を大きくする。
    形は小さいメモと同じ（猫の耳・テープ・蛍光ペン・肉球）。台本では sheet(…, big=True) で出す。"""
    Wd, Hd = PW - 40, PH - 40
    css = CSS.replace("TAPE", tape).replace("ULINE", uline).replace("WID", str(wid))
    css += (f"body{{width:{PW}px;height:{PH}px}}.wrap{{width:{Wd}px;height:{Hd}px}}.tape{{left:{Wd // 2 - 110}px}}"
            f".txt{{left:112px;top:150px;width:{Wd - 224}px}}h1{{font-size:80px;margin-bottom:8px}}p{{font-size:{fs}px;line-height:{lh}}}.paw{{opacity:.36}}")
    ps = "".join(f'<p>{ln.replace("[[", "<mark>").replace("]]", "</mark>")}</p>' for ln in lines)
    return (f'<!doctype html>\n<html lang="ja"><head><meta charset="utf-8"><title>{title}</title><style>{css}</style></head><body>\n'
            f'<svg width="0" height="0" style="position:absolute"><filter id="w" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="{seed}"/>'
            f'<feDisplacementMap in="SourceGraphic" scale="9"/></filter></svg>\n'
            f'<div class="wrap" style="transform:rotate({rot}deg)">\n'
            f'<svg class="shape" width="{Wd}" height="{Hd}" viewBox="0 0 {Wd} {Hd}" style="filter:url(#w)"><g fill="{paper}" stroke="{INK}" stroke-width="7" stroke-linejoin="round">'
            f'<polygon points="66,210 150,8 336,130"/><polygon points="{Wd - 66},210 {Wd - 150},8 {Wd - 336},130"/></g>'
            f'<polygon points="125,163 167,62 260,123" fill="#F8B4C0"/><polygon points="{Wd - 125},163 {Wd - 167},62 {Wd - 260},123" fill="#F8B4C0"/>'
            f'<rect x="30" y="104" width="{Wd - 60}" height="{Hd - 134}" rx="52" fill="{paper}" stroke="{INK}" stroke-width="7"/>'
            f'<rect x="60" y="108" width="{Wd - 120}" height="64" fill="{paper}"/></svg>\n'
            f'<div class="tape"></div>\n<div class="txt"><h1><span>{title}</span></h1>{ps}</div>\n'
            + PAW.replace("STYLE", "right:58px;bottom:44px;transform:rotate(-16deg)").replace("COL", pawcol) + '\n</div>\n</body></html>\n')


def bars(rows, note):
    mx = max(v for _, v, _ in rows)
    cols = "".join(f'<div class="c"><div class="v">{lab}</div><div class="b" style="height:{max(10, int(200 * v / mx))}px"></div><div class="y">{y}</div></div>' for y, v, lab in rows)
    return f'<div class="bars">{cols}</div><p class="s" style="text-align:center;line-height:1.6;font-size:44px">{note.replace("[[", "<mark>").replace("]]", "</mark>")}</p>'


MEMOS = {
    # ---------------- #1 ビッサム ----------------
    "01_bitcoin/memo_bithumb": memo("ビッサムって？", ["・韓国で[[2位]]の 仮想通貨の取引所", "・登録した人は [[1000万人]]超", "・できたのは 2014年"], small=True),
    "01_bitcoin/memo_btc": memo("ビットコイン1枚の値段", [], paper="#FFFDF4", tape="#8FD3B6", uline="#FFD27A", rot=1.6, seed=8, paw="left:60px;top:150px;transform:rotate(18deg)", pawcol="#F2A24B",
        body=bars([("2015年", 431, "約430ドル"), ("2017年", 14156, "約1.4万"), ("2021年", 46214, "約4.6万"), ("2023年", 42258, "約4.2万"), ("2025年", 87500, "約8.8万ドル")],
                  "10年で[[約200倍]]！ 事件の日は約1000万円")),
    "01_bitcoin/memo_night": memo("あの夜の流れ", [w("午後7時") + "[[62万枚]]を配っちゃう", w("約20分後") + "やっと気づく", w("7時35分") + "取引をストップ"], paper="#FFE3EA", tape="#F7C948", uline="#F49AB0", rot=-1.4, seed=14,
        pawcol="#C85C7A", wid=240),
    # ---------------- #2 フーバー ----------------
    "02_hoover/memo_hoover": memo("フーバーって？", ["・アメリカ生まれ", "・掃除機の[[代名詞]]", "・親会社はメイタグ"], tape="#8AB8F0", uline="#F49AB0", rot=1.8, seed=21, big=True),
    "02_hoover/memo_math": memo("なんで赤字？", [w("掃除機") + "約100ポンド", w("航空券") + "約[[600ポンド〜]]", "→ 1人 [[500ポンド]]の赤字"], paper="#E4F6E8", tape="#F49AB0", uline="#FFD27A", rot=-2.2, seed=27, pawcol="#4FA36A", wid=215, big=True),
    "02_hoover/memo_after": memo("その後どうなった？", [w("1993年") + "お客さんが団体に", w("1995年") + "事業を[[売却]]", w("1998年") + "裁判が終わる"], paper="#FFFDF4", tape="#F7C948", uline="#9ED8F0", rot=1.2, seed=33,
        wid=215, big=True),
    # ---------------- #3 ペプシ ----------------
    "03_pepsi/memo_pepsi": memo("ペプシって？", ["・1893年に生まれた", "・ライバルは[[コカ・コーラ]]", "・売上 約[[920億ドル]]"], paper="#E3F0FF", tape="#F49AB0", uline="#FFD27A", rot=-1.8, seed=41, pawcol="#3B6FB6", big=True),
    "03_pepsi/memo_harrier": memo("ハリアーって？", ["・[[真上に飛べる]]戦闘機", "・1機 約[[2300万ドル]]〜", "・民間には売れない"], tape="#8FD3B6", uline="#F49AB0", rot=2.0, seed=47, big=True),
    "03_pepsi/memo_after": memo("その後どうなった？", [w("1999年") + "ペプシの勝ち", w("その後") + "CMは[[7億ポイント]]", w("2022年") + "Netflixの番組に"], paper="#FFE3EA", tape="#8AB8F0", uline="#FFD27A", rot=-1.2, seed=53,
        pawcol="#C85C7A", wid=215, big=True),
    # ---------------- #4 くら寿司（12/27） ----------------
    # 12/27 ユーザー指定：大きく・くわしく（memo_big）。中身は news_04_kura.py の頭の「事実」と同じ
    "04_kura/memo_collab": memo_big("ちいかわコラボの中身", [w("期間") + "8月21日〜[[9月30日]]の予定", w("くじ") + "5皿で1回。景品は[[全21種]]", w("景品") + "フィギュア・缶バッジなど",
                                                  w("おまけ") + "3000円ごとに 湯のみや寿司皿", w("ほかに") + "限定メニューも"], tape="#8FD3B6", uline="#F49AB0", rot=-1.0, seed=52, wid=190),
    "04_kura/memo_stop": memo_big("中止になったもの", ["・くじの景品（[[全21種]]）", "・湯のみのプレゼント", "・寿司皿のプレゼント", "・限定メニュー", "・のこり[[25日ぶん]]の予定"], paper="#FFE3EA", tape="#8AB8F0", uline="#FFD27A",
                                  rot=1.2, seed=57, pawcol="#C85C7A", fs=66, lh=1.42),
    "04_kura/memo_bad": memo_big("中止の悪影響", ["・景品と食材が[[廃棄]]に", "・[[25日ぶん]]の売るチャンスが消えた", "・お客さんから[[批判]]", "・おわびで2日間 [[10%引き]]", "・損失は [[4億5400万円]]"], paper="#FFD9D2", tape="#F7C948",
                                 uline="#FF9E8A", rot=-1.4, seed=59, pawcol="#C0392B", fs=66, lh=1.42),
    "04_kura/memo_year": memo_big("今年の成績", [w("売上") + "2587億9300万円 [[過去最高]]", w("営業利益") + "40億6200万円（25.6%減）", w("純利益") + "18億1900万円（[[49.6%減]]）", w("会社の予想") + "純利益30億円 → とどかず",
                                             w("お客さんの数") + "4.3%減（前からある店）"], paper="#E4F6E8", tape="#F7C948", uline="#9ED8F0", rot=-1.0, seed=63, pawcol="#4FA36A", wid=330, fs=60),
    "04_kura/memo_why": memo_big("利益がへった理由", ["・魚の[[仕入れ値]]が上がった", "・[[人件費]]が上がった", "・コラボ中止の損 [[4億5400万円]]", "・コラボで売るチャンスも消えた"], paper="#FFF3B0", tape="#8AB8F0", uline="#F49AB0",
                                 rot=1.4, seed=65, fs=76),
    "04_kura/memo_next": memo_big("来年の予想", [w("純利益") + "[[5億円]]（73%減）", w("売上") + "2630億円（1.6%増）", w("理由①") + "マグロなど魚の値上がり", w("理由②") + "人件費の値上がり",
                                             w("理由③") + "食料品の[[消費税減税]]で外食がへる"], paper="#E3F0FF", tape="#F49AB0", uline="#FFD27A", rot=-1.2, seed=67, pawcol="#3B6FB6", wid=200, fs=60),
    # ---------------- #5 マクドナルドの60秒（12/27） ----------------
    # 12/27 ユーザー指定：#4 と同じ直し（大きく・くわしく）。中身は news_05_mac60.py の頭の「事実」と同じ
    "05_mac60/memo_mac": memo_big("そのころのマクドナルド", ["・バーガーでは日本で[[最大手]]", "・売りは[[早さ]]", "・2012年、売上が[[9年ぶり]]に減", "・お客さんを呼びもどしたい"], tape="#F49AB0", uline="#9ED8F0", rot=1.2, seed=71, fs=74),
    "05_mac60/memo_rule": memo_big("60秒サービスのルール", [w("いつ") + "2013年1月4日〜31日", w("時間") + "昼の[[11時〜14時]]", w("計り方") + "会計のあとから[[砂時計]]で", w("こえたら") + "[[バーガー]]の無料券",
                                                    w("間に合ったら") + "コーヒーの無料券"], paper="#FFE9C9", tape="#8FD3B6", uline="#FF9E8A", rot=-1.2, seed=73, pawcol="#D9822B", wid=300),
    "05_mac60/memo_result": memo_big("1月の成績", [w("売上") + "[[17.0%]]減", w("お客さんの数") + "8.1%減", w("1人の使うお金") + "9.7%減", w("くらべた相手") + "前の年の1月", w("対象") + "もとからある店"], paper="#FFE3EA", tape="#8FD3B6",
                                     uline="#FFD27A", rot=-1.4, seed=77, pawcol="#C85C7A", wid=360),
    "05_mac60/memo_after": memo_big("その後どうなった？", [w("1月31日") + "60秒サービスが終了", w("2月") + "売上は[[12.1%]]減", w("1〜6月") + "売上は[[6.3%]]減", w("理由") + "安い新商品をへらした事も", w("夏") + "社長が交代"],
                                    paper="#E3F0FF", tape="#F7C948", uline="#F49AB0", rot=1.2, seed=83, pawcol="#3B6FB6", wid=235),
    # ---------------- #6 たまごっち（12/27） ----------------
    "06_tamagotchi/memo_tama": memo_big("たまごっちって？", ["・たまごの形の小さい[[おもちゃ]]", "・画面の中のペットを育てる", "・ごはんと そうじの世話がいる", "・世話をしないと[[いなくなる]]"], tape="#8FD3B6", uline="#F49AB0", rot=-1.2, seed=91, fs=72),
    "06_tamagotchi/memo_boom": memo_big("どれだけ売れた？", [w("発売") + "1996年11月23日", w("問い合わせ") + "1日に[[1万件]]こえ", w("8か月で") + "[[1000万個]]", w("2年半で") + "[[4000万個]]", w("内わけ") + "国内と海外で半分ずつ"],
                                        paper="#E4F6E8", tape="#F49AB0", uline="#FFD27A", rot=1.2, seed=93, pawcol="#4FA36A", wid=300),
    "06_tamagotchi/memo_why": memo_big("なぜ作りすぎた？", ["・同じ人が[[いくつもの店]]で予約", "・予約が実際より多く見えた", "・ブームが終わり、店から[[返品]]", "・その間も工場は作りつづけた"], paper="#FFF3B0", tape="#8AB8F0", uline="#F49AB0",
                                       rot=-1.4, seed=94, fs=72),
    "06_tamagotchi/memo_loss": memo_big("1999年の成績", [w("売上") + "2322億円", w("在庫の損") + "[[60億円]]（たまごっち）", w("経常損失") + "47億円", w("最後の赤字") + "[[163億円]]"], paper="#FFE3EA", tape="#8AB8F0", uline="#FFD27A", rot=1.4,
                                        seed=95, pawcol="#C85C7A", wid=300, fs=72),
    "06_tamagotchi/memo_after": memo_big("その後どうなった？", [w("〜2003年") + "新しいのは出さず", w("2004年") + "[[通信]]つきで再開", w("2025年8月") + "累計[[1億個]]", w("いま") + "38機種・50以上の国で", w("2026年11月") + "発売から30年"],
                                         paper="#E4F6E8", tape="#F7C948", uline="#9ED8F0", rot=-1.2, seed=99, pawcol="#4FA36A", wid=330),
    # ---------------- #7 コメ（12/30） ----------------
    "07_kome/memo_2025": memo_big("2025年の値動き", [w("春") + "5キロ[[4000円台]]に", w("5月") + "備蓄米を[[2000円]]ほどで", w("6月") + "4000円を下回る", w("9月") + "新米でまた4000円台", w("年末") + "[[4416円]]で過去最高"],
                                  paper="#FFF3B0", tape="#8AB8F0", uline="#F49AB0", rot=-1.2, seed=101, wid=170),
    "07_kome/memo_why": memo_big("なぜ余った？", ["・2025年は とれた量が[[1割増]]", "・高い新米は[[売れ行きが落ちた]]", "・備蓄米も 店に出ていた", "・作る量が 食べる量を上回った"], paper="#E4F6E8", tape="#F49AB0", uline="#FFD27A",
                                 rot=1.2, seed=103, pawcol="#4FA36A", fs=70),
    "07_kome/memo_now": memo_big("2026年の値下がり", [w("1月") + "[[4416円]]（過去最高）", w("7月") + "3458円", w("9月") + "2971円", w("12月") + "[[2704円]]（年間最安）", w("在庫") + "6月末で[[243万トン]]"],
                                 paper="#E3F0FF", tape="#F7C948", uline="#F49AB0", rot=-1.4, seed=105, pawcol="#3B6FB6", wid=170),
    "07_kome/memo_farm": memo_big("農家の受け取り", ["・新潟コシヒカリの前払い（60キロ）", "　[[3万円]] → [[1万8500円]]", "・全国でも 約[[4割]]安", "・作る費用の目安は 約2万円"], paper="#FFE3EA", tape="#8AB8F0", uline="#FFD27A",
                                  rot=1.4, seed=107, pawcol="#C85C7A", fs=68),
    "07_kome/memo_next": memo_big("これから", [w("12月4日") + "国が[[10万トン]]買い戻し", w("2027年産") + "目安は693万トン", w("2028年6月") + "在庫 最大[[257万トン]]", w("見こみ") + "コメ余りは長引く"],
                                  paper="#FFF3B0", tape="#8FD3B6", uline="#9ED8F0", rot=-1.2, seed=109, wid=330, fs=68),
    "07_kome/memo_bichiku": memo_big("備蓄米って？", ["・国が持っているコメ", "・目安は[[100万トン]]", "・毎年 20万トンほど買い入れる", "・不作や災害にそなえる"], paper="#E3F0FF", tape="#F49AB0", uline="#FFD27A", rot=1.2, seed=121,
                                     pawcol="#3B6FB6", fs=72),
    "07_kome/memo_nyusatsu": memo_big("備蓄米はどう出た？", [w("3〜4月") + "入札で[[31万トン]]", w("落札") + "[[9割超]]を1つの団体が", w("店では") + "「備蓄米」と書かれず", w("5月") + "売り方を変え[[2000円]]ほどに", w("1年で") + "合計 59万トンを放出"],
                                      paper="#FFF3B0", tape="#8AB8F0", uline="#F49AB0", rot=-1.2, seed=123, wid=200, fs=62),
    "07_kome/memo_yunyu": memo_big("外国のコメも来た", [w("2024年") + "1015トン", w("2025年") + "[[9万6834トン]]", w("ふえ方") + "前の年の 約[[95倍]]", w("関税") + "1キロ 341円", w("それでも") + "国産より安かった"],
                                   paper="#E4F6E8", tape="#F7C948", uline="#F49AB0", rot=1.4, seed=125, pawcol="#4FA36A", wid=200, fs=64),
    "07_kome/memo_houshin": memo_big("国の方針", [w("2025年8月") + "コメを[[ふやす]]方向へ", w("2025年10月") + "[[需要に合わせる]]方針へ", w("2026年産") + "目安は711万トン", w("買い入れ") + "備蓄米の買い入れを再開"],
                                     paper="#FFE3EA", tape="#8FD3B6", uline="#FFD27A", rot=-1.4, seed=127, pawcol="#C85C7A", wid=300, fs=64),
    "07_kome/memo_hanare": memo_big("コメを食べる量", [w("1962年度") + "1人 年[[118キロ]]", w("2024年") + "1人 年 約[[53キロ]]", w("2025年度") + "月4.4キロ（6.1%減）", w("　") + "7年ぶりの低さ"],
                                    paper="#FFF3B0", tape="#F49AB0", uline="#9ED8F0", rot=1.2, seed=129, wid=270, fs=68),
    "07_kome/memo_nouka": memo_big("コメを作る人", [w("2000年") + "[[174万戸]]", w("2020年") + "[[70万戸]]", w("平均の年") + "67.7歳（農業全体）", w("65歳以上") + "約7割"], paper="#E3F0FF", tape="#F7C948", uline="#F49AB0", rot=-1.2, seed=131,
                                   pawcol="#3B6FB6", wid=270, fs=70),
    "07_kome/memo_shikumi": memo_big("なぜ大きくゆれる？", ["・コメは[[年に1回]]しか作れない", "・作る量は 春に決める", "・値段が分かるのは 秋", "・ふやしても とれるのは[[1年後]]"], paper="#E4F6E8", tape="#8AB8F0", uline="#FFD27A", rot=1.2,
                                     seed=133, pawcol="#4FA36A", fs=72),
    # ---------------- #8 消費税（12/30） ----------------
    "08_shohizei/memo_rule": memo_big("なにが決まった？", [w("いつ") + "[[2027年4月1日]]から", w("期間") + "2年間（2029年3月まで）", w("税率") + "食料品 8% → [[1%]]", w("成立") + "2026年12月14日", w("初") + "下がるのは[[初めて]]"],
                                      paper="#FFF3B0", tape="#8AB8F0", uline="#F49AB0", rot=-1.2, seed=111, wid=170),
    "08_shohizei/memo_line": memo_big("1%と10%の線引き", ["・スーパーの食料品 …… [[1%]]", "・持ち帰り、出前 …… [[1%]]", "・店内で食べる …… [[10%]]", "・お酒 …… [[10%]]"], paper="#E4F6E8", tape="#F49AB0", uline="#FFD27A",
                                      rot=1.2, seed=113, pawcol="#4FA36A", fs=72),
    "08_shohizei/memo_gaishoku": memo_big("外食の団体の声", [w("7月") + "税率の差に[[反対]]", w("9月") + "食事券などを求める", w("理由") + "差が2% → [[9%]]に", w("心配") + "「外食は高い」の印象"],
                                          paper="#FFE3EA", tape="#8AB8F0", uline="#FFD27A", rot=-1.4, seed=115, pawcol="#C85C7A", wid=170, fs=70),
    "08_shohizei/memo_kuni": memo_big("国の対策（方針）", [w("レジ") + "直す費用に最大[[350万円]]", w("外食") + "[[7%引き]]の割引券を支援", w("上限") + "1回の食事で105円まで", w("注意") + "どれも報道された方針"],
                                      paper="#E3F0FF", tape="#F7C948", uline="#F49AB0", rot=1.2, seed=117, pawcol="#3B6FB6", wid=170, fs=68),
    "08_shohizei/memo_rekishi": memo_big("消費税の歴史", [w("1989年") + "[[3%]]で始まる", w("1997年") + "5%に", w("2014年") + "8%に", w("2019年") + "[[10%]]に（食料品は8%）", w("2027年") + "食料品が[[1%]]に"],
                                         paper="#E3F0FF", tape="#F49AB0", uline="#FFD27A", rot=1.2, seed=141, pawcol="#3B6FB6", wid=200),
    "08_shohizei/memo_quiz1": memo_big("線引きクイズ①", ["・ペットボトルの水 [[1%]]　水道の水 10%", "・みりん風調味料 [[1%]]　本みりん 10%", "・食べる氷 [[1%]]　冷やす氷 10%", "・栄養ドリンクは 種類による"],
                                       paper="#FFF3B0", tape="#8FD3B6", uline="#F49AB0", rot=-1.2, seed=143, fs=62),
    "08_shohizei/memo_quiz2": memo_big("線引きクイズ②", ["・出前 [[1%]]　ケータリング 10%", "・映画館の売店 [[1%]]", "・カラオケの部屋で注文 10%", "・店のベンチで食べる 10%"], paper="#E4F6E8", tape="#F7C948", uline="#F49AB0", rot=1.4, seed=145,
                                       pawcol="#4FA36A", fs=68),
    "08_shohizei/memo_keii": memo_big("どうして1%に？", [w("2月") + "公約は[[2年間ゼロ]]", w("春") + "各党の会議で話し合い", w("6月") + "[[1%]]の案が有力に", w("7月") + "国が方針を表明", w("12月") + "法律が成立"],
                                      paper="#FFE3EA", tape="#8AB8F0", uline="#FFD27A", rot=-1.4, seed=147, pawcol="#C85C7A", wid=150),
    "08_shohizei/memo_ugoki": memo_big("外食チェーンの動き", ["・[[持ち帰り・宅配]]に力を入れる", "・持ち帰り専門の店を出す方針", "・主力の商品を[[最大11%]]値下げ", "・回転ずしでも値下げ"], paper="#FFF3B0", tape="#F49AB0", uline="#9ED8F0",
                                       rot=1.2, seed=149, fs=70),
    "08_shohizei/memo_junbi": memo_big("お店の準備", [w("レジ") + "税率の設定を直す", w("値札") + "2月から[[新しい値段]]を出せる", w("予約") + "年明け前の条件なら[[8%]]", w("切りかえ") + "4月1日"],
                                       paper="#E3F0FF", tape="#F7C948", uline="#F49AB0", rot=-1.2, seed=151, pawcol="#3B6FB6", wid=230, fs=64),
    "08_shohizei/memo_doitsu": memo_big("ドイツの例（2020年）", [w("期間") + "7月〜12月の[[半年]]", w("税率") + "19%→16%、7%→5%", w("値段") + "スーパーで[[1.3〜2%]]下がった", w("終わると") + "値段は もどった"],
                                        paper="#E4F6E8", tape="#8AB8F0", uline="#FFD27A", rot=1.2, seed=153, pawcol="#4FA36A", wid=230, fs=64),
    "08_shohizei/memo_kakei": memo_big("家計の例", ["・食費が月7万円（税抜き）なら", "　税は 5600円 → [[700円]]", "・月に[[4900円]]、年に約6万円", "・外食とお酒は ふくまない"], paper="#FFF3B0", tape="#8FD3B6", uline="#F49AB0", rot=-1.4,
                                       seed=155, fs=70),
    "08_shohizei/memo_sekai": memo_big("ほかの国は？", [w("イギリス") + "食料品[[0%]]・外食20%", w("ドイツ") + "食料品7%・外食も[[7%]]に", w("日本") + "食料品[[1%]]・外食10%", w("　") + "（ドイツの外食は2026年から）"],
                                       paper="#FFE3EA", tape="#F7C948", uline="#9ED8F0", rot=1.2, seed=157, pawcol="#C85C7A", wid=250, fs=62),
    "08_shohizei/memo_money": memo_big("お金の話", [w("税収") + "年[[4兆3000億円]]へる", w("家計") + "1世帯 年[[約7.2万円]]軽く", w("　") + "（民間の試算）", w("財源") + "補助金などの見直し", w("2年後") + "税率を[[もどす]]予定"],
                                       paper="#FFF3B0", tape="#8FD3B6", uline="#9ED8F0", rot=-1.2, seed=119, wid=170, fs=66),
    # ---------------- #9 外れ馬券と税金の裁判（1/2） ----------------
    "09_baken/memo_kaikata": memo_big("男性の買い方", [w("道具") + "市販の予想ソフトを[[改良]]", w("方法") + "ネット投票で 自動的に", w("対象") + "[[ほぼ全レース]]", w("　") + "（新馬戦と障害はのぞく）", w("時期") + "2004年ごろから"],
                                      paper="#FFF3B0", tape="#8AB8F0", uline="#F49AB0", rot=-1.2, seed=201, wid=170, fs=66),
    "09_baken/memo_suji": memo_big("3年間の数字（2007〜09年）", [w("買った") + "[[28億7000万円]]", w("払戻") + "30億1000万円", w("もうけ") + "[[約1億4000万円]]", w("年別") + "1億・2600万・1300万"],
                                   paper="#E4F6E8", tape="#F49AB0", uline="#FFD27A", rot=1.2, seed=203, pawcol="#4FA36A", wid=210, fs=70),
    "09_baken/memo_ichiji": memo_big("馬券の税金（一時所得）", ["・払戻金 − [[当たり馬券]]の代金", "・そこから 50万円を引く", "・残りの[[半分]]に 税金がかかる", "・外れ馬券の代金は[[引けない]]"],
                                     paper="#E3F0FF", tape="#F7C948", uline="#F49AB0", rot=-1.4, seed=205, pawcol="#3B6FB6", fs=70),
    "09_baken/memo_rei": memo_big("計算の例", ["・払戻金 100万円", "・当たり馬券 1万円／外れ 99万円", "・(100−1−50)÷2＝[[24万5000円]]", "・もうけゼロでも 所得になる"], paper="#FFE3EA", tape="#8AB8F0", uline="#FFD27A",
                                  rot=1.2, seed=207, pawcol="#C85C7A", fs=68),
    "09_baken/memo_kokuzei": memo_big("国税の計算", [w("所得") + "[[約29億円]]と認定", w("追徴") + "約6億9000万円", w("　") + "（加算税をふくむ）", w("刑事") + "[[5億7000万円]]の脱税で起訴", w("もうけ") + "約1億4000万円"],
                                      paper="#FFF3B0", tape="#F49AB0", uline="#9ED8F0", rot=-1.2, seed=209, wid=190, fs=66),
    "09_baken/memo_iibun": memo_big("裁判の言い分", [w("検察") + "[[一時所得]]。外れは関係ない", w("弁護側") + "[[雑所得]]。外れも経費", w("争点") + "どの種類の所得か", w("求刑") + "懲役1年"],
                                    paper="#E3F0FF", tape="#F49AB0", uline="#FFD27A", rot=1.2, seed=211, pawcol="#3B6FB6", wid=190, fs=68),
    "09_baken/memo_isshin": memo_big("一審の判決（2013年5月）", [w("所得") + "[[雑所得]]と判断", w("経費") + "外れ馬券も ふくめる", w("税額") + "5.7億円 → [[約5200万円]]", w("刑") + "懲役2月・執行猶予2年", w("理由") + "申告しなかったため"],
                                     paper="#E4F6E8", tape="#F7C948", uline="#F49AB0", rot=-1.4, seed=213, pawcol="#4FA36A", wid=170, fs=64),
    "09_baken/memo_nagare": memo_big("裁判の流れ", [w("2013年5月") + "大阪地裁「外れも経費」", w("2014年5月") + "大阪高裁 控訴を退ける", w("2015年3月") + "[[最高裁]] 上告を退ける", w("結果") + "「外れも経費」が[[確定]]"],
                                     paper="#FFE3EA", tape="#8AB8F0", uline="#9ED8F0", rot=1.2, seed=215, pawcol="#C85C7A", wid=290, fs=62),
    "09_baken/memo_saikosai": memo_big("最高裁の考え方", ["・期間、回数、頻度を見る", "・もうけるために 続けているか", "・機械的に、大量に、ほぼ全部", "・毎年 利益が出ていた", "→ この買い方は[[雑所得]]"],
                                       paper="#FFF3B0", tape="#8FD3B6", uline="#F49AB0", rot=-1.2, seed=217, fs=60, lh=1.42),
    "09_baken/memo_minji": memo_big("税金そのものの裁判", [w("2014年10月") + "大阪地裁", w("結果") + "約7億4000万円を[[取り消し]]", w("残り") + "約6600万円", w("2015年4月") + "国も受け入れた"],
                                    paper="#E3F0FF", tape="#F49AB0", uline="#FFD27A", rot=1.4, seed=219, pawcol="#3B6FB6", wid=300, fs=64),
    "09_baken/memo_tsutatsu": memo_big("国税庁のルール変更（2015年）", ["・ソフトで 自動的に買う", "・ほぼ全レースを 長い間", "・毎年 [[利益]]が出ている", "→ この場合は[[雑所得]]", "・ふつうの買い方は[[一時所得]]"],
                                       paper="#E4F6E8", tape="#8AB8F0", uline="#FFD27A", rot=-1.2, seed=221, pawcol="#4FA36A", fs=60, lh=1.42),
    "09_baken/memo_hokkaido": memo_big("2人目（北海道の男性）", [w("方法") + "ソフトを[[使わず]]自分で予想", w("期間") + "2005〜2010年の6年", w("買った") + "[[72億7000万円]]", w("払戻") + "78億4000万円", w("もうけ") + "約5億7000万円"],
                                       paper="#FFF3B0", tape="#F49AB0", uline="#9ED8F0", rot=1.2, seed=223, wid=190, fs=64),
    "09_baken/memo_meian": memo_big("2017年12月の2つの判断", [w("15日") + "最高裁「外れも[[経費]]」", w("　") + "（北海道の男性）", w("20日") + "別の人は[[一時所得]]で確定", w("　") + "（外れは経費にならず）", w("2018年") + "ルールを再び変更"],
                                    paper="#FFE3EA", tape="#F7C948", uline="#9ED8F0", rot=-1.4, seed=225, pawcol="#C85C7A", wid=190, fs=64),
    "09_baken/memo_senbiki": memo_big("どっちになる？", ["・たまに買う、大穴が当たる", "　→ [[一時所得]]（外れは引けない）", "・何年も、大量に、毎年プラス", "　→ [[雑所得]]（外れも引ける）", "・決め手は 買い方と利益の出方"],
                                      paper="#E3F0FF", tape="#8FD3B6", uline="#F49AB0", rot=1.2, seed=227, pawcol="#3B6FB6", fs=64),
    "09_baken/memo_kuni": memo_big("馬券と国のお金", ["・代金の[[約25%]]は 先に引かれる", "・売上の[[10%]]は 国に入る", "・払戻金にも 税金がかかる", "・「二重では？」という声もある"], paper="#FFF3B0", tape="#8AB8F0", uline="#FFD27A",
                                   rot=-1.2, seed=229, fs=70),
}

JS = '''const { chromium } = require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1040,height:760},deviceScaleFactor:1});
for(const d of process.argv.slice(2)){await p.goto('file://'+d+'.html');await p.evaluate(()=>document.fonts.ready);
const sz=await p.evaluate(()=>[document.body.offsetWidth,document.body.offsetHeight]);await p.setViewportSize({width:sz[0],height:sz[1]});
const r=await p.evaluate(()=>{const q=document.querySelector('.txt').getBoundingClientRect();return [...document.querySelectorAll('.txt p,.txt h1 span,.bars')].filter(e=>{const g=document.createRange();g.selectNodeContents(e);const x=g.getBoundingClientRect();return x.right>q.right+8||x.bottom>document.body.offsetHeight-60}).map(e=>e.textContent.slice(0,14))});
console.log(d.split('/').slice(-1)[0],JSON.stringify(r));await p.screenshot({path:d+'.png',omitBackground:true});}
await b.close()})();'''


def main():
    """python3 make_news_sheets.py [02_ 03_ …]：回の番号を書くと、その回のメモだけ作り直す（何も書かなければ全部）"""
    import sys
    only = sys.argv[1:]
    paths = []
    tmp = os.environ.get("TMPDIR", "/tmp")
    for k, html in MEMOS.items():
        if only and not any(k.startswith(o) for o in only):
            continue
        d = os.path.join(HERE, "parts", "news", k)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        open(d + ".html", "w").write(html)
        paths.append(d)
    js = os.path.join(tmp, "news_memos_render.js")
    open(js, "w").write(JS)
    subprocess.run(["node", js] + paths, check=True, env=dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()))
    os.remove(js)
    for d in paths:
        os.remove(d + ".html")   # 絵だけ残す（HTMLはこのファイルからいつでも作れる）


if __name__ == "__main__":
    main()
