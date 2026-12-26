# DM-012 の舞台（market3d）：スーパー「いちばん星」
- `python3 market.py` → out/market.glb（駐車場・店・出口の島・町）。
- stage.mjs：得田さんのベージュの車（区画 x=0）、入れない車の列（s.queue）、看板、店先の野菜、レジ（x=300、s.inside）、口コミの画面（x=330、s.app・s.reviews・s.typed）、出口の精算機（s.exit・s.screen・s.go）、最後に入る車（s.next）。
- cast.mjs：得田さん（cpp_avatar/tokuda の player）、店員（mob2 の髪・服を変えたもの）、店長（mob1）、お客さん（husband_v1）。cameras.mjs・views.mjs。
- 見る：`python3 shots.py 出力.jpg 1:item 15:tClose:.7 …`（番号:カメラ[:時刻]）。
