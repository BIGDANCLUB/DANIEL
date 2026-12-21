// Build two contact sheets and a small review page. All links are relative to the repository.
const path = require('node:path')
const fs = require('node:fs')
const { pathToFileURL } = require('node:url')
const { chromium } = require('playwright')
process.chdir(__dirname)
const tmp = path.resolve('.tmp')
fs.mkdirSync(tmp, { recursive: true })
process.env.TMPDIR = tmp
const rows = [
  [
    ['park', 'あおば公園前の退避スペース'],
    ['rolling', '左車線で軽に迫るワゴン'],
  ],
  [
    ['rear', '軽の後方カメラ　ワゴンの正面'],
    ['front', '軽の前方カメラ　ステッカーとブレーキ灯'],
  ],
  [
    ['overtake', '右車線から追い越す'],
    ['return', '軽のすぐ前へ戻る'],
    ['space', '急停止後のすき間　約97 cm'],
  ],
  [
    ['exit', '運転席から降りる'],
    ['window', '助手席の閉じた窓へ'],
    ['landmark', '車内から見える公園名'],
  ],
  [
    ['inside', '後席に残る夫と子ども'],
    ['feet', '日よけとブランケット'],
    ['patrol', '後ろにパトカーが停車'],
  ],
  [
    ['arrive', '警察官が歩道側から近づく'],
    ['hold', '話を聞く警察官とキララ'],
  ],
]
const carRows = [
  [
    ['wagonFront', '正面とヘッドライト'],
    ['wagonBack', '後ろガラスのステッカー'],
  ],
  [
    ['wagonSide', 'スライドレールとホイール'],
    ['lamps', 'ブレーキ灯とハザード'],
  ],
  [
    ['door', '右前ドアを開く'],
    ['window', '運転席の窓を全開にする'],
  ],
  [
    ['rearSeat', '後席の夫とチャイルドシート'],
    ['child', '覆いと小さな足'],
  ],
]
const jump = {
  mirror: 'ミラー',
  rear: '後方カメラ',
  inside: '夫と子ども',
  overtake: '追い越し',
  return: '割り込み',
  front: '前方カメラ',
  space: '停車の間隔',
  exit: '降車',
  around: '歩道側へ',
  window: '助手席の窓',
  driver: '水無瀬',
  landmark: '公園名',
  patrol: '時間を飛ばす',
  arrive: '警察官',
  feet: '後席',
  rearRecord: '後ろの記録',
  frontRecord: '前の記録',
  hold: '聞き取り',
}
const exclusive = [
  ['mirror', 'ルームミラーの中のワゴン'],
  ['bonnet', '接近時の車間'],
  ['beside', '並走する２台'],
  ['topStop', '停止位置を真上から'],
  ['back', '停車直後のワゴン'],
  ['beforeBrake', 'ブレーキ直前'],
  ['red', '急ブレーキ'],
  ['rightLane', '後続車が右車線を通過'],
  ['door', '運転席のドアが開く'],
  ['open', '降車中のドア'],
  ['around', 'ワゴンの前を回る'],
  ['approach', '歩道側から近づく'],
  ['driver', '車内の水無瀬'],
  ['entrance', '公園の入口'],
  ['closed', '閉じた窓'],
  ['watch', '到着後の後席'],
  ['police', '警察官とワゴンの運転者'],
]
const font = 'font-family:"Noto Sans CJK JP", "Yu Gothic", sans-serif'
function content(data, prefix = '') {
  let n = 0
  return data
    .map(
      (row) =>
        '<div class="row">' +
        row
          .map(([file, title]) => {
            const src = prefix + 'views/' + file + '.jpg'
            const id = String(++n).padStart(2, '0')
            return (
              '<a href="' +
              src +
              '"><img alt="' +
              title +
              '" src="' +
              src +
              '"><div class="caption"><b>' +
              id +
              '</b>' +
              title +
              '</div></a>'
            )
          })
          .join('') +
        '</div>',
    )
    .join('')
}

function sheet(wagon) {
  const title = wagon ? '白いコンパクトワゴン' : 'あおば公園前の急停止'
  const note = wagon ? '全長 3.80 m　/　２列シート' : '動きの確認用　/　キララは仮人形'
  const sub = content(wagon ? carRows : rows)
  return `<!doctype html><html lang="ja"><meta charset="utf-8"><style>
    *{box-sizing:border-box}body{margin:0;background:#eff1ed;${font};color:#152d34}
    header{color:#f2f6f3;background:#102e35;padding:34px 44px;display:flex;align-items:center;gap:34px}
    strong{letter-spacing:2px;font:bold 32px sans-serif;color:#92e7cb;border:2px solid #92e7cb;border-radius:7px;padding:10px 19px}
    h1{font-size:50px;line-height:1.3;margin:0;font-weight:800;letter-spacing:.03em}
    span{margin-left:auto;font-size:26px;color:#e1eae7}
    main{padding:28px 32px 10px}.row{display:flex;gap:21px;margin-bottom:22px}
    a{flex:1;min-width:0;background:white;color:inherit;text-decoration:none;overflow:hidden;border-radius:8px}
    img{width:100%;height:auto;display:block}
    .caption{font-size:26px;line-height:1.3;font-weight:700;padding:16px 22px 19px;display:flex;gap:18px;align-items:center}
    .caption b{font:700 24px sans-serif;color:#1e7969;letter-spacing:.07em}
  </style><header><strong>DM-006</strong><h1>${title}</h1><span>${note}</span></header><main>${sub}</main></html>`
}

function page(edit, fps) {
  const buttons = edit
    .filter((c) => jump[c.name])
    .map((c) => {
      const t = c.frame / fps
      return `<button data-time="${t}"><time>${t.toFixed(1)}s</time>${jump[c.name]}</button>`
    })
    .join('')
  return `<!doctype html><html lang="ja"><meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>DM-006 あおば公園前の急停止</title>
  <style>
    *{box-sizing:border-box}
    body{margin:0 auto;max-width:1440px;padding:0 3vw 6rem;background:#f3f5f3;color:#152e35;${font}}
    h1{line-height:1.26;font-size:clamp(1.6rem,4vw,2.6rem);letter-spacing:.02em;margin:10px 0}
    header{margin:2.4rem 0 1.2rem}small{font-size:.86rem;font-weight:800;letter-spacing:.1em;color:#176659}
    p{font-size:1rem;line-height:1.8}a{color:#116358;text-underline-offset:.3em;font-weight:700}
    .links{display:flex;gap:12px 24px;flex-wrap:wrap;margin-top:22px}
    article{display:grid;grid-template-columns:1fr 224px;background:#0e282e;border-radius:14px;overflow:hidden}
    video{width:100%;display:block;aspect-ratio:16/9;align-self:center;max-height:75vh;background:#0d2126}
    nav{display:flex;flex-direction:column;gap:4px;overflow:auto;max-height:min(47vw,75vh);padding:14px}
    button{cursor:pointer;flex:none;padding:7px 9px;text-align:left;${font};font-size:15px;border-radius:6px;border:1px solid transparent;background:transparent;color:white}
    time{font:14px monospace;color:#99cabb;display:inline-block;width:59px}
    button[aria-current=true],button:hover{background:#235258}
    h2{font-size:1.48rem;margin:2.8rem 0 1.2rem}
    .row{display:flex;gap:1.2rem;margin-bottom:1.2rem}
    .row a{display:block;min-width:0;flex:1;text-decoration:none;overflow:hidden;background:#fff;border-radius:9px;color:#132d32}
    .row a:hover{outline:3px solid #25836f}img{display:block;width:100%}
    .feeds{display:grid;grid-template-columns:1fr 1fr;gap:1.2rem}
    figure{margin:0;background:#fff;border-radius:12px;overflow:hidden}
    figcaption{padding:13px 16px 16px;display:flex;gap:10px;justify-content:space-between;flex-wrap:wrap}
    article nav{position:relative}
    .caption{padding:12px 14px 16px;line-height:1.6}b{font:600 15px monospace;color:#207866;margin-right:14px}
    @media(max-width:830px){article{display:block}nav{flex-direction:row;padding:10px}.row,.feeds{display:grid;grid-template-columns:1fr}.links{font-size:.87rem}}
  </style>
  <header><small>DM-006　/　舞台と車</small><h1>あおば公園前の急停止</h1>
  <p>動きの確認用です。キララは仮の人形で、音声はありません。見たい場面を選ぶと、動画のその位置に移ります。</p></header>
  <article><video id="movie" playsinline controls preload="metadata" poster="views/park.jpg" src="motion.mp4"></video><nav aria-label="動画の場面">${buttons}</nav></article>
  <div class="links"><a href="overview.jpg">確認画像一覧</a><a href="motion.mp4">動画を開く</a><a href="aori.glb" download>舞台の GLB</a><a href="../../wagon3d/out/galmom_wagon.glb" download>ワゴンの GLB</a><a href="../../cpp_avatar/husband/out/husband_v1.vrm" download>夫の VRM</a><a href="../viewer.html" id="live">3Dで確認</a></div>
  <h2>軽のドラレコ映像</h2>
  <p>前後とも等速です。再生中に見出しは入りません。</p>
  <div class="feeds">
  <figure><video id="rear" playsinline controls preload="metadata" poster="views/rear.jpg" src="dashcam_rear.mp4"></video><figcaption>後方　近づくワゴンの正面　5 秒<a href="dashcam_rear.mp4" download>映像を保存</a></figcaption></figure>
  <figure><video id="front" playsinline controls preload="metadata" poster="views/front.jpg" src="dashcam_front.mp4"></video><figcaption>前方　割り込みと急停止　4.75 秒<a href="dashcam_front.mp4" download>映像を保存</a></figcaption></figure>
  </div>
  <h2>場面を確認する</h2>${content(rows)}
  <h2>ほかの角度から</h2>${content([exclusive.slice(0, 3), exclusive.slice(3, 6), exclusive.slice(6, 9), exclusive.slice(9, 12), exclusive.slice(12, 15), exclusive.slice(15)])}
  <h2>ワゴンの外観と後席</h2>${content([...carRows.slice(0, -1), [...carRows.at(-1), ['father', '夫の表情とパーカー']]], '../../wagon3d/out/')}
  <script>
   const videos=[...document.querySelectorAll('video')]
   for(const v of videos)v.onplay=()=>{for(const other of videos)if(other!==v)other.pause()}
   const video=document.querySelector('#movie'), keys=[...document.querySelectorAll('button')];
   function locate(){
     const current=keys.findLast(b=>Number(b.dataset.time)<=video.currentTime+.001)
     if(!current||current.getAttribute('aria-current')==='true')return
     for(const b of keys)b.setAttribute("aria-current",String(b===current))
     const nav=current.parentNode
     if(current.offsetTop<nav.scrollTop||current.offsetTop+current.offsetHeight>nav.scrollTop+nav.clientHeight)
       nav.scrollTop=current.offsetTop-12
     if(current.offsetLeft<nav.scrollLeft||current.offsetLeft+current.offsetWidth>nav.scrollLeft+nav.clientWidth)
       nav.scrollLeft=current.offsetLeft-12
   }
   for(const b of keys)b.onclick=()=>{video.currentTime=Number(b.dataset.time);video.play().catch(()=>{});locate()}
   video.ontimeupdate=locate;locate()
   if(location.protocol==='file:') document.querySelector('#live').remove()
  </script></html>`
}

async function build() {
  const { edit, fps } = await import('./edit.mjs')
  const browser = await chromium.launch({ args: ['--no-sandbox', '--disable-gpu'] })
  try {
    const p = await browser.newPage({ viewport: { width: 2000, height: 900 } })
    for (const wagon of [true, false]) {
      const dir = path.resolve(wagon ? '../wagon3d/out' : 'out')
      const html = path.join(tmp, wagon ? 'car.html' : 'road.html')
      fs.writeFileSync(
        html,
        sheet(wagon).replace('<style>', '<base href="' + pathToFileURL(dir + '/').href + '"><style>'),
      )
      await p.goto(pathToFileURL(html).href)
      const failures = await p.evaluate(() =>
        [...document.images].filter((img) => !img.naturalWidth).map((img) => img.src),
      )
      if (failures.length) throw Error(failures.join(' '))
      const dest = path.join(dir, 'overview.jpg')
      await p.screenshot({ path: dest, type: 'jpeg', quality: 96, fullPage: true })
      console.log(dest)
    }
    fs.writeFileSync('out/index.html', page(edit, fps))
  } finally {
    await browser.close()
  }
}
build().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
