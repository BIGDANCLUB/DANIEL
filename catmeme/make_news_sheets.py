"""ニュース解説の「ひと目で分かる資料」（画面いっぱいに出す小道具）を作る（12/25 ユーザー指定：各動画に2〜3個）。

python3 catmeme/make_news_sheets.py → parts/news/<回>/*.html と *.png（1920x1080）。絵にするのは入っている Playwright（Chromium）。
形はビッサムの会社紹介（parts/news/01_bitcoin/bithumb_profile.html・12/25）と同じ：クリーム色の地、白い角丸の箱に紺の太ふち、数字は大きく。
中身の出どころは research/news_sheets_20261225.md。ロゴ・写真・実在の人の名前は入れない。
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CSS = '''
@font-face{font-family:"NSJ";src:url("file://%s/fonts/NotoSansJP[wght].ttf");font-weight:100 900}
:root{--navy:rgb(20,30,60);--or:ACCENT;--red:#D7192B}
*{box-sizing:border-box;margin:0}
body{width:1920px;height:1080px;overflow:hidden;background:#FFE9B8;color:var(--navy);font-family:"NSJ";font-weight:800;padding:28px 36px 0;display:flex;flex-direction:column;gap:20px;white-space:nowrap}
.box{background:#fff;border:8px solid var(--navy);border-radius:32px}
header{height:168px;display:flex;align-items:center;gap:30px;padding:0 34px;flex:none}
.tag{background:var(--or);color:TAGCOL;border:6px solid var(--navy);border-radius:22px;font-size:56px;font-weight:900;padding:8px 26px 12px;line-height:1.2}
h1{font-size:74px;font-weight:900;line-height:1.15}
.what{font-size:42px;line-height:1.25}
main{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;flex:none}
.t{height:266px;display:flex;flex-direction:column;align-items:center;justify-content:center;background:#FFFDF6}
.tall .t{height:552px}
.l{font-size:42px;line-height:1.2}
.n{font-size:118px;font-weight:900;line-height:1.12}
.n small{font-size:.62em}
.n.m{font-size:84px;line-height:1.3}
.n.w{font-size:64px;line-height:1.5}
.tall .l{font-size:50px}.tall .s{font-size:40px}.tall .n{font-size:112px;line-height:1.5}.tall .n.m{font-size:96px}
.s{font-size:34px;font-weight:700;line-height:1.25}
.hot{background:var(--or);color:TAGCOL}
.inc{height:212px;background:var(--red);color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 38px;flex:none}
.inc .k{font-size:40px;font-weight:900;line-height:1.3}
.inc .r{text-align:center;flex:1}
.inc .b{font-size:84px;font-weight:900;line-height:1.15}
.inc .b i{font-style:normal;color:#FFE14D}
.inc .c{font-size:40px;line-height:1.3}
footer{font-size:30px;font-weight:700;line-height:1;text-align:center}
.line{display:flex;align-items:stretch;gap:0;height:552px;flex:none}
.st{flex:1 1 0;min-width:0;display:flex;flex-direction:column;align-items:center;justify-content:center;background:#FFFDF6;padding:0 6px}
.st .w{font-size:42px;font-weight:900;background:var(--navy);color:#fff;border-radius:18px;padding:4px 18px 8px;line-height:1.25}
.st .e{font-size:50px;font-weight:900;line-height:1.25;margin-top:26px;text-align:center}
.st .d{font-size:34px;font-weight:700;line-height:1.3;margin-top:18px;text-align:center}
.n5 .st .w{font-size:36px}.n5 .st .e{font-size:42px}.n5 .st .d{font-size:30px}
.ar{width:44px;display:flex;align-items:center;justify-content:center;font-size:64px;font-weight:900;color:var(--or)}
.chart{height:552px;display:flex;align-items:flex-end;justify-content:space-around;padding:20px 30px 16px;background:#FFFDF6;flex:none;position:relative}
.col{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%%;width:190px}
.col .v{font-size:38px;font-weight:900;line-height:1.2}
.col .bar{width:120px;background:var(--or);border:6px solid var(--navy);border-radius:14px 14px 0 0;margin-top:6px}
.col .y{font-size:38px;font-weight:800;line-height:1.3;margin-top:6px}
.col.top .bar{background:var(--red)}
.note{position:absolute;left:60px;top:34px;font-size:54px;font-weight:900;line-height:1.3}
.note b{color:var(--red);font-size:1.5em}
''' % HERE


def page(title, accent, tagcol, tag, h1, what, body, strip, foot):
    css = CSS.replace("ACCENT", accent).replace("TAGCOL", tagcol)
    k, b, c = strip
    return (f'<!doctype html>\n<html lang="ja"><head><meta charset="utf-8"><title>{title}</title>\n<style>{css}</style></head><body>\n'
            f'<header class="box"><div class="tag">{tag}</div><div><h1>{h1}</h1><div class="what">{what}</div></div></header>\n{body}\n'
            f'<div class="box inc"><div class="k">{k}</div><div class="r"><div class="b">{b}</div><div class="c">{c}</div></div></div>\n<footer>{foot}</footer>\n</body></html>\n')


def tiles(ts, tall=False):
    out = []
    for k, (l, n, s, *cls) in enumerate(ts):
        out.append(f'<div class="box t{" hot" if "hot" in cls else ""}"><div class="l">{l}</div><div class="n{" m" if "m" in cls else ""}{" w" if "w" in cls else ""}">{n}</div><div class="s">{s}</div></div>')
    return f'<main class="{"tall" if tall else ""}">\n' + "\n".join(out) + "\n</main>"


def line(steps):
    out = []
    for k, (w, e, d) in enumerate(steps):
        if k:
            out.append('<div class="ar">▶</div>')
        out.append(f'<div class="box st"><div class="w">{w}</div><div class="e">{e}</div><div class="d">{d}</div></div>')
    return f'<div class="line{" n5" if len(steps) >= 5 else ""}">' + "".join(out) + "</div>"


def chart(rows, note):
    mx = max(v for _, v, _ in rows)
    cols = "".join(f'<div class="col{" top" if v == mx else ""}"><div class="v">{lab}</div><div class="bar" style="height:{max(8, int(330 * v / mx))}px"></div><div class="y">{y}</div></div>' for y, v, lab in rows)
    return f'<div class="box chart"><div class="note">{note}</div>{cols}</div>'


S = "<small>"
E = "</small>"
SHEETS = {
    # ---------------- #1 ビッサム ----------------
    "01_bitcoin/btc_price": page("ビットコインの値段", "#F7931A", "rgb(20,30,60)", "お金", "ビットコイン1枚の値段", "年の終わりの値段（ドル）。10年で大きく上がった",
        chart([("2015年", 431, "約430ドル"), ("2017年", 14156, "約1.4万"), ("2018年", 3743, "約3700"), ("2021年", 46214, "約4.6万"), ("2022年", 16528, "約1.7万"),
               ("2023年", 42258, "約4.2万"), ("2024年", 93381, "約9.3万"), ("2025年", 87500, "約8.8万ドル")],
              "10年で<b>約200倍</b>"),
        ("2026年2月<br>事件の日の値段", "1枚 <i>約9770万ウォン</i>", "日本円で 約1000万円　／　いちばん高かったのは2025年10月の 約12.6万ドル"),
        "※年末の値段は公開データによるおおよその数字。円は1ウォン＝約0.107円で計算"),
    "01_bitcoin/night_timeline": page("あの夜の流れ", "#F37321", "rgb(20,30,60)", "2026年2月6日", "あの夜、何が起きた？", "まちがいから取引の停止まで 約40分",
        line([("午後7時ごろ", "62万枚を<br>まちがって配る", "当選者は249人"), ("約20分後", "会社が<br>気づく", "それまでは通常どおり"), ("午後7時35〜40分", "取引と出金を<br>止める", "売り買いできなくなる"), ("その日のうちに", "99.7%を<br>取り返す", "61万8212枚")]),
        ("その間に<br>起きたこと", "86人が <i>1788枚</i> を売った", "ビッサムの中だけで 値段が約17%下落（約5分で戻る）"),
        "※時刻や人数は報道によって少しちがいます"),
    # ---------------- #2 フーバー ----------------
    "02_hoover/hoover_profile": page("フーバーってどんな会社？", "#E4002B", "#fff", "家電", "フーバー（Hoover）ってどんな会社？", "アメリカ生まれの掃除機メーカー",
        tiles([("掃除機を売り始めた年", f"1908{S}年{E}", "アメリカ・オハイオ州", "hot"), ("イギリスに来た年", f"1919{S}年{E}", "事務所を開いた"), ("イギリスでは", "掃除機の代名詞", "名前が掃除機そのものを指すほど", "w"),
               ("1989年からの親会社", "メイタグ", "アメリカの家電メーカー", "m"), ("ヨーロッパの本社", "ウェールズ", "イギリスの西部（1990年代）", "m"), ("問題のキャンペーン", f"1992{S}年{E}", "100ポンドで航空券2枚")]),
        ("キャンペーンの<br>結果", "売上より <i>航空券の方が高い</i>", "売上 約3000万 ／ 航空券 約5000万ポンド　→　1995年に事業を売却"),
        "※数字は資料によって差があります（費用は1億ポンドをこえるとする資料も）"),
    "02_hoover/hoover_math": page("なぜ赤字になる？", "#E4002B", "#fff", "計算", "なぜ「売るほど赤字」になる？", "1人が申し込んだ時のお金（1ポンド＝約220円）",
        tiles([("掃除機などの買い物", f"{S}約{E}100{S}ポンド{E}", "日本円で 約2万2000円"), ("もらえる航空券2枚", f"{S}約{E}600{S}ポンド〜{E}", "約13万円〜（アメリカ行き）", "hot"), ("1人申し込むと", f"{S}約{E}500{S}ポンド{E}", "の赤字（約11万円）")], tall=True),
        ("会社の<br>見込み", "申し込みは 約5万件 → <i>実際は30万件以上</i>", "「手続きが面倒なら、ほとんどの人は申し込まない」はずだった"),
        "※金額はおおよその目安。会社の見込みについての会話は想像です"),
    "02_hoover/hoover_timeline": page("フーバーの年表", "#E4002B", "#fff", "年表", "キャンペーンのその後", "始まりから裁判の終わりまで 約6年",
        line([("1992年 夏", "キャンペーン<br>開始", "行き先はヨーロッパ"), ("1992年11月", "アメリカ行きを<br>追加", "申し込みが急に増える"), ("1993年", "お客さんが<br>団体を作る", "最大で 約8000人"), ("1995年", "ヨーロッパの<br>事業を売却", "イタリアの会社へ"), ("1998年", "裁判が<br>終わる", "少額の裁判が何百件も")]),
        ("会社の中では", "社長と幹部2人が <i>解任</i>", "親会社は 2000万ポンドを出して、約束した航空券を配った"),
        "※年や数字は資料によって少しちがいます"),
    # ---------------- #3 ペプシ ----------------
    "03_pepsi/pepsi_profile": page("ペプシってどんな会社？", "#004B93", "#fff", "アメリカ", "ペプシってどんな会社？", "コーラやお菓子を売る、世界的な会社（会社名はペプシコ）",
        tiles([("生まれた年", f"1893{S}年{E}", "薬局で作られた飲み物", "hot"), ("最初の名前", "ブラッドの飲み物", "1898年に「ペプシコーラ」に", "w"), ("生まれた場所", "ノースカロライナ州", "アメリカの南東部", "w"),
               ("今の会社になった年", f"1965{S}年{E}", "お菓子の会社と合併"), ("1年の売上", f"{S}約{E}920{S}億ドル{E}", "2024年度"), ("ライバル", "コカ・コーラ", "コーラの売上はライバルが上", "m")]),
        ("1996年の<br>CM", "ハリアー戦闘機 <i>700万ポイント</i>", "ポイントは1点10セントで買えた → 約70万ドルで注文が届く"),
        "※数字は会社の公開資料・報道によるおおよその数字"),
    "03_pepsi/harrier": page("ハリアーってどんな飛行機？", "#004B93", "#fff", "飛行機", "ハリアーってどんな戦闘機？", "まっすぐ上に飛び上がれる、軍の飛行機",
        tiles([("いちばんの特徴", "真上に飛べる", "長い滑走路がいらない", "m", "hot"), ("使っている所", "アメリカ海兵隊", "ほかにイタリア・スペイン", "w"), ("速さ（時速）", f"{S}約{E}1000{S}km{E}", "資料によって少し差"),
               ("試作機が飛んだ年", f"1978{S}年{E}", "量産型は1981年"), ("1機の値段", f"{S}約{E}2300{S}万ドル〜{E}", "資料によって 約3700万ドルまで", "m"), ("民間への販売", "できない", "武器を外さないと売れない", "m")]),
        ("CMの<br>値段", "700万ポイント ＝ <i>約70万ドル</i>", "本物の値段の 約3%（97%引き）"),
        "※値段は1990年代のおおよその数字。資料によって差があります"),
    "03_pepsi/pepsi_timeline": page("ペプシの年表", "#004B93", "#fff", "年表", "戦闘機の注文、その後", "CMから控訴審まで 約4年",
        line([("1996年", "CMに<br>戦闘機が登場", "700万ポイント"), ("1996年", "小切手つきの<br>注文が届く", "70万8ドル50セント"), ("1999年8月", "裁判で<br>ペプシの勝ち", "「冗談なのは明らか」"), ("2000年4月", "控訴審も<br>同じ結論", "注文した人の負け"), ("2022年", "動画配信の<br>番組になる", "Netflix")]),
        ("ペプシが<br>したこと", "CMを <i>7億ポイント</i> に直した", "「冗談です」の字幕も入れた。7億ポイントは 7000万ドル"),
        "※出資者の人数や戦闘機の値段は、資料によって差があります"),
}

JS = '''const { chromium } = require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
for(const d of process.argv.slice(2)){await p.goto('file://'+d+'.html');await p.evaluate(()=>document.fonts.ready);
const r=await p.evaluate(()=>({foot:Math.round(document.querySelector('footer').getBoundingClientRect().bottom),
over:[...document.querySelectorAll('.box *')].filter(e=>{if(e.children.length&&!['B','I','SMALL','BR'].includes(e.children[0].tagName))return false;const q=e.closest('.box').getBoundingClientRect();const g=document.createRange();g.selectNodeContents(e);const x=g.getBoundingClientRect();return x.left<q.left+14||x.right>q.right-14||x.top<q.top+4||x.bottom>q.bottom-4}).map(e=>e.textContent.slice(0,16))}));
console.log(d.split('/').slice(-1)[0],JSON.stringify(r));await p.screenshot({path:d+'.png'});}
await b.close()})();'''


def main():
    paths = []
    for k, html in SHEETS.items():
        d = os.path.join(HERE, "parts", "news", k)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        open(d + ".html", "w").write(html)
        paths.append(d)
    js = os.path.join(os.environ.get("TMPDIR", "/tmp"), "news_sheets_render.js")
    open(js, "w").write(JS)
    subprocess.run(["node", js] + paths, check=True, env=dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()))
    os.remove(js)


if __name__ == "__main__":
    main()
