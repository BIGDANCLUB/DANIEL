# 使ったデータと書体

| 種類 | 出どころ | 使い道 |
|---|---|---|
| 空中写真（seamlessphoto） | 国土地理院 地理院タイル | 地面と屋根の絵。遠景は縮尺の小さい衛星画像 |
| 標高（dem5a_png, dem_png） | 国土地理院 地理院タイル | 地形 |
| 建物の形・線路（experimental_bvmap） | 国土地理院 地理院地図Vector（試験公開） | 建物、江ノ電の線 |
| 3次元点群データ・オルソ画像（令和3年度） | 神奈川県（G空間情報センターで公開、CC BY、加工して使用） | 踏切・鎌倉高校・体育館の周辺の地形、建物の高さと屋根、木、地面の絵 |
| 3次元点群データ・オルソ画像（令和元年度、県西部） | 神奈川県（G空間情報センターで公開、CC BY、加工して使用） | 第2作: 箱根の5か所の地形、建物、木、地面の絵 |
| 3D都市モデル（箱根町、2020年度） | 国土交通省 PLATEAU（G空間情報センターで公開、加工して使用） | 第2作: 箱根の建物の輪郭と高さ |
| 区部点群データ（航空レーザー測量） | 東京都デジタルツイン実現プロジェクト（CC BY、加工して使用） | 第3作: 須賀神社の階段と信濃町駅前の地形、建物、木、地面の絵 |
| 座標の確認 | 日本語版ウィキペディア | 駅・学校の位置の突き合わせ |
| 日本地図の輪郭（jpn-atlas 1.0.2、もとは国土地理院 地球地図日本） | BSD 3-Clause、Copyright (c) 2018, Dan Henri（全文は下） | 冒頭の丸い地図（`web/japan.js`） |
| three.js 0.170 | MIT License | 3Dの描画 |
| Kokoro-82M v1.0（kokoro-onnx 経由） | Apache License 2.0（道具はMIT） | 英語の読み上げ |
| Anton / Inter / Noto Sans JP | SIL Open Font License（@fontsource 経由） | 画面の文字 |

- 画面には小さく「DATA: GSI JAPAN, KANAGAWA PREF.」と入れている。公開する場合の正式な出典の書き方（衛星画像の提供元の表記を含む）は、国土地理院と神奈川県の案内で確かめてから決める。
- 建物の窓と壁の色は推定で、実際とは違う。測量の範囲の外では建物の高さも推定。体育館・踏切・街路・電車・建物・木・車のモデル（`web/models/`）はCodex CLIで作ったもの。電車は江ノ電の緑とクリームの配色を参考にした一般的な形で、特定の車両の再現ではない。
- ご依頼主が添付した7枚（単行本の表紙、アニメの場面、漫画の体育館と海辺、ハイタッチの絵、踏切と駅の写真）はこのリポジトリに入れていない。画面には © Takehiko Inoue / Toei Animation と小さく入れた。写真2枚の撮影者は不明。

## jpn-atlas のライセンス
```
BSD 3-Clause License

Copyright (c) 2018, Dan Henri
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

* Redistributions of source code must retain the above copyright notice, this
  list of conditions and the following disclaimer.

* Redistributions in binary form must reproduce the above copyright notice,
  this list of conditions and the following disclaimer in the documentation
  and/or other materials provided with the distribution.

* Neither the name of the copyright holder nor the names of its
  contributors may be used to endorse or promote products derived from
  this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```
