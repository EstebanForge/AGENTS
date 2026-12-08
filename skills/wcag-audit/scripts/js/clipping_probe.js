(async () => {
  await settle();
  const out = [];
  document.querySelectorAll('body *').forEach((el) => {
    if (!visible(el)) return;
    const cs = getComputedStyle(el);
    if (!/hidden|clip/.test(cs.overflowX + cs.overflowY)) return;
    const hasText = Array.from(el.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim()) || el.children.length === 0 && el.textContent.trim();
    if (!hasText) return;
    const dy = el.scrollHeight - el.clientHeight, dx = el.scrollWidth - el.clientWidth;
    if (dy > 1 || dx > 1) out.push({ selector: sel(el), uid: uidOf(el), dx, dy });
  });
  return out.slice(0, 200);
})()
