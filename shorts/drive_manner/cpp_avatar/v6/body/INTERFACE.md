# 水無瀬 v6 首の接続仕様

v3/rig.h の描画座標で、首の上側を顔担当、下側を body が作る。共有する境界は **64 頂点** の楕円。前から本人の左へ、i = 0…63、a = 2π i / 64。閉じるときは i % 64。上の紺の縁の最上端を y = 164.115 + 5.55 cos(a) とし、各点で真下に 20 mm ずらす。

```cpp
V neckRing(double a) {
    return {19.5 * sin(a), 164.115 + .020 * 1006 / 1.68 + 5.55 * cos(a),
            -5.5 + 21.0 * cos(a)};
}
```

中心 (0, 176.09119047619, -5.5)、半径 X 19.5、Z 21。world() 適用後は中心高 1.400523 m、前で 9.268 mm 低い。X 半径 32.565 mm、Z 半径 35.070 mm、Z 中心 −9.185 mm。輪のウェイトは neck 100%（head 0%）。法線は unit({sin(a)/19.5, 0, cos(a)/21})。輪には蓋と輪郭線を付けない。仮の v5 頭用には body 側でこの輪より上に首を延長する。合体時はその延長を外す。

肌は v5 の **Minase | complexion** を共有。基準色はテクスチャ sRGB #F4D9CB、境界は同色、頂点色は白。顔の UV と体用の色見本を 1 枚にまとめる。体用 UV は生成後に変換するので、顔側は通常の 0…1 でよい。

- PBR の baseColorFactor は [1,1,1,1]、metallicFactor 0、roughnessFactor 1、doubleSided false。emissiveFactor [0.126,0.059,0.056]、emissiveTexture なし。
- VRMC_materials_mtoon 1.0 の shadeColorFactor [0.898,0.834,0.879]、shadeMultiplyTexture は baseColorTexture と同じ。shadingShiftFactor 0.726、shadingToonyFactor 0.948、giEqualizationFactor 0.95、outlineWidthMode "none"。KHR_materials_unlit 併記。
