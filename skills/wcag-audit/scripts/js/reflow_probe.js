(async () => {
  await settle();
  const clippingAncestor = (el) => {
    for (let n = el; n; n = n.parentElement) {
      if (getComputedStyle(n).overflowX !== 'visible') return n;
    }
    return null;
  };
  const W = innerWidth;
  const wide = Array.from(document.body.querySelectorAll('*')).filter((el) => {
    if (!visible(el)) return false;
    return el.getBoundingClientRect().right > W + 1;
  }).filter((el) => {
    const c = clippingAncestor(el.parentElement);
    return !c || c === document.body || c === document.documentElement;
  });
  wide.sort((a, b) => b.getBoundingClientRect().right - a.getBoundingClientRect().right);
  const offenders = [];
  for (const el of wide) {
    if (offenders.some((o) => o.el.contains(el))) continue;
    offenders.push({ el, selector: sel(el), right: Math.round(el.getBoundingClientRect().right), tag: el.tagName.toLowerCase() });
    if (offenders.length >= 12) break;
  }
  const de = document.documentElement;
  const scrollWidth = Math.max(de.scrollWidth, document.body.scrollWidth);
  return { innerWidth: W, scrollWidth, overflowX: scrollWidth > W + 1, offenders: offenders.map(({ selector, right, tag }) => ({ selector, right, tag })) };
})()
