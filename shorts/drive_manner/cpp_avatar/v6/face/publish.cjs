// Local release only. All checks and boards must belong to the staged model.
// Switch the VRM in a single rename so the assembly reader never sees half
// a GLB. READY.md and the manifest are the final two files updated.
const fs=require('node:fs')
const path=require('node:path')
const assert=require('node:assert/strict')
const {createHash}=require('node:crypto')
process.chdir(__dirname)
const draft='.tmp/draft/',name='minase_v6_face.vrm'
const stage=f=>draft+f
const evidence=['measurements','checks','schema_vrm','validator','films','benchmark']
const boards=['ratio','face','eye_shape','parts','video','expressions','films','blends','mixes','depth','lights','hair']
const release=Number(process.argv[2])
const notes=process.argv[3]
assert.ok(Number.isInteger(release)&&release>=2&&notes,'Use node publish.cjs <edition> "<changes>"')
const stamp=new Date().toISOString().slice(0,16).replace('T',' ')+' UTC'
const read=f=>fs.readFileSync(f,'utf8')
const json=k=>JSON.parse(read(stage(k+'.json')))
const m=json('measurements'),c=json('checks'),f=json('films'),b=json('benchmark')
const ms=file=>fs.statSync(file).mtimeMs
const time=ms(stage(name))
for(const file of fs.readdirSync('.').filter(s=>/\.(cpp|h)$/.test(s))) assert.ok(ms(file)<=time,'Rebuild after '+file)
assert.equal(c.numErrors,0)
assert.equal(json('validator').issues.numErrors,0)
assert.ok(Object.values(json('schema_vrm')).every(g=>g.passed))
assert.ok(Math.abs(c.height-1.68)<1e-5&&c.neck.vertices===64&&c.neck.maxErrorM<1e-7)
assert.equal(c.runtime.frames,734)
assert.equal(c.runtime.bones,52)
assert.equal(c.runtime.springs,21)
assert.equal(c.runtime.expressions.length,30)
assert.ok(c.size.ratio<=2.5&&c.size.bytes===fs.statSync(stage(name)).size)
assert.ok(b.ratio<=1.6&&b.samples>=9)
assert.ok(f.audits['DM-003'].count===1628&&f.audits['DM-006'].count===1698&&f.frames.length===16)
assert.ok(m.v6.headRatio>=1.15&&m.v6.headRatio<=1.18&&m.v6.lowerRatio>=.59&&m.v6.lowerRatio<=.60)
assert.ok(m.eyeOpeningChangeVsEdition1Pct>=5&&m.eyeOpeningChangeVsEdition1Pct<=7)
assert.ok(Math.abs(m.mouthLevelWidthChangePct+10)<1.5)
const files=[...boards.map(t=>'compare_'+t+'.jpg'),...evidence.map(t=>t+'.json'),name]
const hashes={}
for(const file of files){
  assert.ok(ms(stage(file))>=time,'Recheck '+file)
  const data=fs.readFileSync(stage(file))
  if(file.endsWith('.jpg')){
    assert.ok(data.readUInt16BE()===0xffd8&&data.readUInt16BE(data.length-2)===0xffd9)
  }
  hashes[file]=createHash('sha256').update(data).digest('hex')
}
function replace(file,data){
  const tmp=file+'.writing'
  fs.writeFileSync(tmp,data)
  fs.renameSync(tmp,file)
}
const a=m.v6
const summary=[
  '# 水無瀬 v6 顔　合体用 第'+release+'版　'+stamp,
  '**合体可能です。** [out/minase_v6_face.vrm](out/minase_v6_face.vrm) をベースに使ってください。体は v5 の試着用です。'+c.size.bytes.toLocaleString('en-US')+' bytes。生成はこのディレクトリで `make model`。',
  notes,
  '## つなぎ方',
  '- 顔側の mesh は 01〜07.5 と 20〜25 です。首の上側、髪、イヤリングを含みます。08〜19 は体側に置き換えます。表情のバインド、揺れ、骨、親子関係、逆バインド行列、動き、メタ情報は顔のファイルに含まれます。アクセサは通常形式です。\n'+
  '- [../body/INTERFACE.md](../body/INTERFACE.md) の上側を実装済みです。02 / Ears の Minase | complexion の最後の64点が首の下端です。前から本人の左へ並び、中心 y = 176.09119047619。法線は楕円の外向き、neck 100 %、頂点色白、ふたと縁取りなし。位置誤差は '+(c.neck.maxErrorM*1000).toFixed(7)+' mm 以下。体側の仮の延長を外してください。\n'+
  '- 顔・耳・首は Minase | complexion を共有し、UV は全域、1024 × 1280、基準色は #F4D9CB です。体の色を追加するときは、まぶた、唇を含めてこの素材の UV を同じ方法で変換します。Minase | lid shadow と Minase | fine fringe の透過、DM-003 用 Minase | jaw outline の画面基準の幅 0.00127 を保ってください。\n'+
  '- 表情の公開名は30種を維持しています。メッシュごとに targets と targetNames を一緒に保持してください。21 / Irises でも relaxed を使います。05 / Hair lengths の小さい束にも seatDrape があります。',
  '## 確認結果',
  '頭高 ÷ 頭幅 '+a.headRatio.toFixed(3)+'、目からあご ÷ 顔幅 '+a.lowerRatio.toFixed(3)+'。第1版と比べ、口の高さの頬幅は '+Math.abs(m.mouthLevelWidthChangePct).toFixed(1)+' % 減、目の開きは '+m.eyeOpeningChangeVsEdition1Pct.toFixed(1)+' % 増、虹彩上部の被覆は '+(a.upperCover*100).toFixed(1)+' %。詳しくは [比率の比較](out/compare_ratio.jpg) を参照。',
  '人体52本、揺れ21本、11動作734コマ、身長1.680 m。validator エラー0件、警告'+c.numWarnings+'件は MToon と KHR_materials_unlit の併記です。試着版の容量は v4 の '+c.size.ratio.toFixed(3)+' 倍、DM-003 描画時間の中央値は '+b.ratio.toFixed(3)+' 倍。測定は v5 の体です。合体後も首の境界、髪と肩・座面・ベルト、容量と速度を確認してください。',
  'VRM の SHA-256 は `'+hashes[name]+'` です。確認用の画像と結果は [out/README.md](out/README.md) にあります。ご連絡はこのフォルダの REQUESTS.md へお願いします。'
].join('\n\n')+'\n'
for(const file of files)replace('out/'+file,fs.readFileSync(stage(file)))
replace('out/README.md',read('README.md').replaceAll('(out/','(').replaceAll('](baseline.json)','](../baseline.json)').replaceAll('](READY.md)','](../READY.md)').replaceAll('](REVIEW.md)','](../REVIEW.md)').replaceAll('`out/','`'))
replace('out/release.json',JSON.stringify({release,stamp,notes,sha256:hashes},null,2)+'\n')
replace('READY.md',summary)
console.log('Ready',release,stamp,hashes[name])
