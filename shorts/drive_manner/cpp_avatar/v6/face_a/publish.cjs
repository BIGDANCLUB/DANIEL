// Release only a complete set from the same draft. Replace the model after
// the comparison images, then expose the version and digest in READY.md.
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const draft='.tmp/draft/',name='minase_v6_face_a.vrm'
const read=key=>JSON.parse(fs.readFileSync(draft+key+'.json'))
const time=p=>fs.statSync(p).mtimeMs
const modelTime=time(draft+name)
const copy=(file,content)=>{
  const swap=file+'.writing'
  fs.writeFileSync(swap,content)
  fs.renameSync(swap,file)
}
const now=new Date().toISOString().slice(0,16).replace('T',' ')+' UTC'
const version=Number(process.argv[2]),note=process.argv[3]
if(!Number.isInteger(version)||version<=0||!note)throw Error('Specify release number and note')
const vrm=fs.readFileSync(draft+name)
const hash=crypto.createHash('sha256').update(vrm).digest('hex')
const images=['compare_a','overlay_a','compare_expressions_a','compare_films_a']
const reports=['checks','validator','schema_vrm','films','measurements','identity','integration','benchmark','benchmark_fitted','eyelids','eyelids_raw','mouth']
const common=[...images.map(k=>k+'.jpg'),...reports.map(k=>k+'.json')]
for(const p of common)assert.ok(time(draft+p)>=modelTime,'Stale '+p)
for(const file of fs.readdirSync('.').filter(s=>/\.(h|cpp)$/.test(s)))assert.ok(time(file)<=modelTime,'Stale geometry: '+file)
const c=read('checks'),fit=read('integration'),pixels=read('measurements'),id=read('identity')
const b=read('benchmark'),bf=read('benchmark_fitted')
assert.equal(hash,id.sha256)
assert.equal(hash,fit.link.sha256)
assert.equal(read('validator').issues.numErrors,0)
assert.equal(c.numErrors+fit.numErrors,0)
assert.equal(fit.neck.gapMm,0)
assert.equal(fit.neck.maxNormalDifference,0)
assert.equal(fit.palette.matchedPairs,64)
assert.equal(fit.palette.sRGB,'#F4D9CB')
assert.ok(fit.palette.faceAtlasCopied)
assert.equal(c.runtime.frames,734)
assert.equal(c.runtime.expressions.length,30)
assert.equal(read('films').frames.length,16)
for(const box of ['eyesAndBrows','noseAndLips','fringe'])assert.equal(pixels.views['0'][box].changed,0,box)
for(const box of ['nearIris','farIris'])assert.equal(pixels.views['-35'][box].changed,0,box)
for(const test of ['eyelids','eyelids_raw']){
  const report=read(test)
  assert.equal(report.closed.length,36)
  assert.equal(report.leaks.after,0)
  assert.equal(report.totals.length,4)
  assert.ok(report.totals.every(t=>t.samples===31&&t.changed===0))
  assert.ok(Object.values(report.individual.find(i=>i.yaw===0).outerEdge).every(v=>v===0))
}
assert.equal(read('mouth').count,140)
assert.equal(read('mouth').exposed,0)
assert.equal(id.chin.sharedPoints,104)
assert.equal(id.chin.morphs,11)
assert.deepEqual(id.lidReturns.map(v=>[v.points,v.morphs]),[[22,15],[22,15]])
for(const mark of [b,bf])assert.ok(mark.ratio<=1.6,'Check timing')
assert.ok(fit.ratio<=2.5)
const ready=`# 水無瀬 v6　顔 A　合体用 第${version}版　${now}

**合体可能です。** [out/minase_v6_face_a.vrm](out/minase_v6_face_a.vrm) を顔の入力に使ってください。首の下は試着用の A の体です。ファイルサイズは ${vrm.length.toLocaleString('en-US')} bytes。再生成はこのフォルダで \`make model\`。

${note}

## つなぎ方

- v6/merge からは \`FACE=../face_a/out/minase_v6_face_a.vrm\` を指定します。顔側は 01〜07.5 と 20〜25 です。08〜19 は合体時に体側の部品に入れ替えます。
- [首の仕様](../body/INTERFACE.md) に準拠。02 / Ears の Minase | complexion の末尾64点が下端です。前から本人の左へ、中心 y = 176.09119047619。法線は楕円の外向き、neck の重み1、頂点色白、ふたと縁取りなし。体側の仮の首の延長を外します。
- 顔・まぶた・耳・首の Minase | complexion は A と同じ 1024 × 1024 で、基準色は #F4D9CB。画像の下端の未使用領域に耳と首の色を置いています。体の色を足す際はこの素材の UV を全体で同じように変換してください。
- A の口元を維持するため、25 / Lips の下唇の淡い色は Minase | lip tint に独立させました。色見本と発光設定は A と同じです。Minase | fine fringe の透過、Minase | jaw outline の画面基準の線幅 0.00127 を含め、既存の材質設定と各 morphTarget の名前・順を保持してください。

## 確認結果

- 承認済み A の生成条件は \`EYE=0.9\` のみです。703 × 861 の非圧縮比較で、正面の目と眉・鼻と口・前髪、斜め −35° の左右の虹彩の測定範囲はそれぞれ画素差0。斜めの目頭の縦線と頬の短い毛には修正による差があります。修正箇所は [50 % 重ねと差分](out/overlay_a.jpg) で確認できます。
- [まぶたの裏](out/eyelids.json) は素顔と30表情の単独使用時に4方向とも画素差0。目尻の折り返しは閉眼時の斜めと横で作用します。全閉の36条件で瞳と白目の露出0。[通常ローダー](out/eyelids_raw.json) でも同じ結果です。[あごの輪郭用の裏面](out/mouth.json) は140条件で露出0。
- VRM 拡張情報と表情の割り当ては承認済み A と一致。人体52本、揺れ21本、表情30種、11動作734コマ。試着版の高さは A と同じ ${c.height.toFixed(6)} m です。
- 合体ツールを一時領域で実行。首の64点すべてで位置の差 ${fit.neck.gapMm} mm、法線差 ${fit.neck.maxNormalDifference}。靴底調整後 ${fit.height.toFixed(3)} m。validator は試着版と仮合体の両方でエラー0件。警告は順に ${c.numWarnings} 件と ${fit.numWarnings} 件です。
- 容量は v4 比で試着版 ${c.size.ratio.toFixed(3)} 倍、仮合体 ${fit.ratio.toFixed(3)} 倍。DM-003 の描画中央値は順に ${b.ratio.toFixed(3)} 倍と ${bf.ratio.toFixed(3)} 倍です。体の版と測定時刻は [仮合体の記録](out/integration.json) で確認できます。

VRM の SHA-256 は \`${hash}\` です。[8方向](out/compare_a.jpg)　[30表情](out/compare_expressions_a.jpg)　[本編16場面](out/compare_films_a.jpg)　[検査の説明](README.md)

連絡先はこのフォルダの REQUESTS.md です。
`
for(const file of common)copy('out/'+file,fs.readFileSync(draft+file))
copy('out/'+name,vrm)
copy('out/release.json',JSON.stringify({version,utc:now,sha256:hash,bytes:vrm.length,note},null,2)+'\n')
copy('READY.md',ready)
console.log('A release',version,now,hash)
