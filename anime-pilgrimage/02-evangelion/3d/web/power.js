// Original info graphic: lines of power run from all over Japan to Hakone. k = 0..1 over the time on screen.
export function powerMap(el, land, hub) {
  const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'), mk = (n, o, p = svg) => { const e = document.createElementNS(NS, n); for (const k in o) e.setAttribute(k, o[k]); return p.appendChild(e); };
  svg.setAttribute('viewBox', '180 -24 520 475'); Object.assign(svg.style, { position: 'absolute', inset: 0, width: '100%', height: '100%' }); el.prepend(svg);
  svg.innerHTML = '<defs><radialGradient id="pg"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="#ffe680"/><stop offset="1" stop-color="#ffd400" stop-opacity="0"/></radialGradient></defs>';
  mk('rect', { x: 100, y: -60, width: 800, height: 740, fill: '#071426' });
  for (let x = 120; x < 880; x += 37) mk('path', { d: `M${x} -60V680`, stroke: '#12294a', 'stroke-width': 1 });
  for (let y = -40; y < 680; y += 37) mk('path', { d: `M100 ${y}H900`, stroke: '#12294a', 'stroke-width': 1 });
  const shape = mk('path', { d: land, fill: '#1d3a5f', stroke: '#5f86b5', 'stroke-width': 1.4 });
  let s = 11; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, pts = []; const pt = svg.createSVGPoint();
  for (let i = 0; i < 9000 && pts.length < 260; i++) { pt.x = 130 + rnd() * 725; pt.y = 5 + rnd() * 640; if (shape.isPointInFill(pt) && pts.every(q => Math.hypot(q.x - pt.x, q.y - pt.y) > 7.5)) pts.push({ x: pt.x, y: pt.y, d: Math.hypot(pt.x - hub[0], pt.y - hub[1]) }); }
  const far = Math.max(...pts.map(p => p.d)), lines = mk('g', { fill: 'none', 'stroke-linecap': 'round' }), dots = mk('g', {});
  pts.forEach((p, i) => {
    p.off = .52 * (1 - p.d / far) + .12 + .08 * rnd(); p.c = mk('circle', { cx: p.x, cy: p.y, r: 2.2 + 1.8 * rnd(), fill: '#ffe08a' }, dots);
    if (i % 4 === 0) { const mx = (p.x + hub[0]) / 2 + (p.y - hub[1]) * .16, my = (p.y + hub[1]) / 2 - (p.x - hub[0]) * .16; p.l = mk('path', { d: `M${p.x} ${p.y}Q${mx} ${my} ${hub[0]} ${hub[1]}`, stroke: '#ffd400', 'stroke-width': 2.2, pathLength: 1 }, lines); }
  });
  const glow = mk('circle', { cx: hub[0], cy: hub[1], r: 10, fill: 'url(#pg)' }), core = mk('circle', { cx: hub[0], cy: hub[1], r: 7, fill: '#fff', stroke: '#111', 'stroke-width': 2 });
  const cl = x => Math.max(0, Math.min(1, x));
  return k => {
    for (const p of pts) { p.c.setAttribute('opacity', .75 + .25 * Math.sin(k * 40 + p.d)); if (p.l) { const u = cl((k - p.off) / .3); p.l.setAttribute('stroke-dasharray', `${.22} 3`); p.l.setAttribute('stroke-dashoffset', .22 - 1.22 * u); p.l.setAttribute('opacity', u > 0 && u < 1 ? .95 : 0); } }
    const g = cl((k - .3) / .65); glow.setAttribute('r', 14 + 95 * g * g + 5 * Math.sin(k * 70) * g); core.setAttribute('r', 6 + 7 * g);
  };
}
