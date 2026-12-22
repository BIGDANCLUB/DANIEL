// renderAt 後に実際に画面に出た画素を計測。上書きした Canvas の alpha が 0 のところだけ。
(()=>{
  const {ctx,renderer,direct,cities}=window.reviewFrame;
  const gl=renderer.getContext();
  const rgb=new Uint8Array(1060*856*4);
  window.sampleLight=async t=>{
    await window.renderAt(t);
    const {s,line,city,target,insert}=direct(t);
    const [x,w,h]=s.kind==='credits'?[1152,768,486]:[0,1060,856];
    gl.readPixels(x,1080-h,w,h,gl.RGBA,gl.UNSIGNED_BYTE,rgb);
    const mask=ctx.getImageData(x,0,w,h).data;
    let n=0,sum=0,sum2=0,sat=0,black=0;
    const hist=new Int32Array(256);
    for(let j=0;j<h;j++)for(let i=0;i<w;i++){
      if(mask[4*((h-1-j)*w+i)+3])continue;
      const q=4*(j*w+i), r=rgb[q],g=rgb[q+1],b=rgb[q+2], max=Math.max(r,g,b);
      const y=.2126*r+.7152*g+.0722*b;
      hist[Math.round(y)]++;
      sat+=max?255*(max-Math.min(r,g,b))/max:0;
      if(!max)black++;
      sum+=y;sum2+=y*y;n++;
    }
    if(!n||gl.getError()||window.__error)throw Error('GPU '+t+' '+window.__error);
    const cutaway=target==='渋谷'&&(!insert||insert.id==='1-4')&&cities.district(target).flow.fade(t)>0;
    const type=city===0?'地図':city<1?'移行':cutaway?'断面':'街';
    const out=[t,s.id,line,insert?.id||'',target||'',type,n,...hist];
    out.push(sum,sum2,sat,black);
    return out;
  };
})();
