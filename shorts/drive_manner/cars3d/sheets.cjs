// Arrange the original reference and unmodified WebGL frames on proof sheets.
const fs=require('node:fs'),path=require('node:path')
const {chromium}=require('playwright')
const env={...process.env,HOME:path.resolve('.tmp'),TMPDIR:path.resolve('.tmp')}
async function main(){
  const browser=await chromium.launch({args:['--no-sandbox','--disable-dev-shm-usage'],env})
  try{
    const page=await browser.newPage()
    await page.route('**/*',async route=>{
      const url=new URL(route.request().url())
      if(url.hostname!=='contact.local')return route.abort()
      if(url.pathname==='/')return route.fulfill({contentType:'text/html',body:'<!doctype html><html lang="ja"><meta charset="utf-8"><body></body></html>'})
      if(!/^\/[a-z_]+\.png$/.test(url.pathname))return route.abort()
      const file=url.pathname==='/reference.png'?'../art/van.png':'out/views'+url.pathname
      await route.fulfill({contentType:'image/png',path:file})
    })
    await page.goto('http://contact.local/')
    const sheets=[
      ['comparison.png','金森のミニバン','案1　白線と、最後のひとつ',941,1672,['参考画　　art/van.png','GLB　　three.js で描画'],[['reference','van_hero']]],
      ['overview.jpg','車両一覧','斜め前　／　横　／　斜め後ろ　／　運転席',768,512,['金森　｜　黒いミニバン','水無瀬　｜　ミントの軽','待っている車　｜　黄色の軽'],['angle','side','back','interior'].map(view=>['van','kei_mint','kei_yellow'].map(v=>v+'_'+view))],
      ['drivers.jpg','運転姿勢の確認','窓越しの視界と手足の位置',1014,676,['金森　　約 180 cm','水無瀬　　約 168 cm'],[['van_driver','kei_mint_driver'],['van_ride','kei_mint_ride'],['van_seat','kei_mint_seat']]],
      ['parking.jpg','駐車位置の確認','1枠の幅を 2.5 m とした俯瞰図',1050,700,['停め直す前　｜　黒い車が白線をまたぐ','停め直した後　｜　空いた枠に黄色の車が入る'],[['van_before','van_after']]],
    ]
    for(const [file,title,sub,tw,th,labels,grid] of sheets){
      const isPNG=file.endsWith('.png')
      const base64=await page.evaluate(async({title,sub,tw,th,labels,grid,isPNG})=>{
        const gutter=16,margin=44,head=164
        const canvas=document.createElement('canvas')
        const W=canvas.width=2*margin+(tw+gutter)*labels.length-gutter
        const H=canvas.height=head+(th+gutter)*grid.length-gutter+margin
        const c=canvas.getContext('2d')
        c.imageSmoothingQuality='high'
        c.fillStyle='#10171f';c.fillRect(0,0,W,H)
        function text(t,x,y,color,size,weight='500',align='left'){
          c.fillStyle=color
          c.font=weight+' '+size+'px "Noto Sans CJK JP", sans-serif'
          c.textAlign=align
          c.fillText(t,x,y)
        }
        text(title,margin,69,'#f9faf9',45,700)
        text(sub,W-margin,66,'#aec2cf',26,400,'right')
        for(let i=0;i<labels.length;i++){
          const x=margin+i*(tw+gutter)
          c.fillStyle='#3c4a53';c.fillRect(x,97,tw,1)
          text(labels[i],x,141,'#cfddd9',27)
          for(let j=0;j<grid.length;j++){
            const pic=new Image()
            pic.src='/'+grid[j][i]+'.png'
            await pic.decode()
            c.drawImage(pic,x,head+j*(th+gutter),tw,th)
          }
        }
        return canvas.toDataURL(isPNG?'image/png':'image/jpeg',.954).split(',')[1]
      },{title,sub,tw,th,labels,grid,isPNG})
      fs.writeFileSync('out/'+file,Buffer.from(base64,'base64'))
      console.log('out/'+file)
    }
  }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
