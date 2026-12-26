# DM-012 の舞台（market3d）：スーパー「いちばん星」
- `python3 market.py` → out/market.glb（駐車場・店・出口の島・町）。
- stage.mjs：得田さんのベージュの車（区画 x=0）、まわりの車、入れない車の列（s.queue 0〜7）、看板、店先の野菜、レジ（x=300、s.inside）、口コミの画面（x=330、s.app・s.reviews・s.typed）、出口の精算機（s.exit、s.screen idle/late/fee/paid、s.go でバーが開く）、最後に入る車（s.next）。
- 見る：`node probe.cjs /market3d/lab.mjs views '{"list":[[[目],[見る点],画角,{状態}]]}'` → .tmp/views.jpg
- 口コミのアプリ・店名・精算機は架空。まだ：cast.mjs（人物の演技）、cameras.mjs、views.mjs。
