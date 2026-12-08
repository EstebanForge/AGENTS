(() => {
  const m = document.querySelector('meta[name=viewport]');
  const c = m ? m.getAttribute('content') || '' : '';
  const maxScale = (c.match(/maximum-scale\s*=\s*([\d.]+)/i) || [])[1];
  const noScale = /user-scalable\s*=\s*(no|0)/i.test(c);
  return { content: c, blocksZoom: noScale || (maxScale !== undefined && parseFloat(maxScale) < 2) };
})()
