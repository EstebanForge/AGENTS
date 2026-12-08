(async () => {
  const MIN = 24;
  const query = 'a[href],button,input:not([type=hidden]),select,textarea,summary,label[for],[onclick],[contenteditable=true],audio[controls],video[controls],[role=button],[role=link],[role=checkbox],[role=radio],[role=tab],[role=menuitem],[role=switch],[role=option],[role=combobox],[role=slider],[role=treeitem],[role=menuitemcheckbox],[role=menuitemradio],[tabindex]:not([tabindex="-1"])';
  const all = Array.from(document.querySelectorAll(query)).filter((el) => visible(el) && !disabledOf(el));
  const effectiveRect = (el) => {
    let r = el.getBoundingClientRect();
    if (/^(checkbox|radio)$/i.test(el.type) && el.labels && el.labels.length) {
      for (const l of el.labels) {
        const lr = l.getBoundingClientRect();
        r = new DOMRect(Math.min(r.left, lr.left), Math.min(r.top, lr.top), Math.max(r.right, lr.right) - Math.min(r.left, lr.left), Math.max(r.bottom, lr.bottom) - Math.min(r.top, lr.top));
      }
    }
    return r;
  };
  const own = (el, top) => !!top && (top === el || el.contains(top) || !!el.labels && Array.from(el.labels).some((l) => l === top || l.contains(top)));
  const enlarged = async (it) => {
    it.el.scrollIntoView({ block: 'center' });
    await settle();
    const r = effectiveRect(it.el);
    if (r.width >= MIN && r.height >= MIN) return true;
    const h = MIN / 2;
    const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    const pts = [[-h, -h], [0, -h], [h - 1, -h], [-h, 0], [h - 1, 0], [-h, h - 1], [0, h - 1], [h - 1, h - 1]];
    return pts.every(([dx, dy]) => {
      const x = cx + dx, y = cy + dy;
      if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) return false;
      return own(it.el, document.elementFromPoint(x, y));
    });
  };
  const uaControl = (el) => /^(checkbox|radio|select)$/i.test(el.tagName === 'SELECT' ? 'select' : el.type) && getComputedStyle(el).appearance !== 'none';
  const inlineInText = (el) => {
    if (getComputedStyle(el).display !== 'inline') return false;
    const p = el.parentElement;
    return !!p && Array.from(p.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim().length > 0);
  };
  const items = all.map((el) => ({ el, r: effectiveRect(el), cx: 0, cy: 0 }));
  for (const it of items) { it.cx = it.r.left + it.r.width / 2; it.cy = it.r.top + it.r.height / 2; }
  const failures = [];
  const small = items.filter((it) => it.r.width < MIN || it.r.height < MIN);
  for (const it of small) {
    if (inlineInText(it.el) || uaControl(it.el)) continue;
    if (await enlarged(it)) continue;
    it.el.scrollIntoView({ block: 'center' });
    await settle();
    const r = it.el.getBoundingClientRect();
    it.cx = r.left + r.width / 2; it.cy = r.top + r.height / 2;
    const rad = MIN / 2;
    const clash = items.some((o) => {
      if (o === it || it.el.contains(o.el) || o.el.contains(it.el)) return false;
      const or = o.el.getBoundingClientRect();
      if (or.width < MIN || or.height < MIN) {
        const ocx = or.left + or.width / 2, ocy = or.top + or.height / 2;
        return Math.hypot(ocx - it.cx, ocy - it.cy) < MIN;
      }
      const nx = Math.max(or.left, Math.min(it.cx, or.right)), ny = Math.max(or.top, Math.min(it.cy, or.bottom));
      return Math.hypot(nx - it.cx, ny - it.cy) < rad;
    });
    if (clash) failures.push({ selector: sel(it.el), size: [Math.round(r.width * 10) / 10, Math.round(r.height * 10) / 10], html: snippet(it.el) });
  }
  return { checked: items.length, undersized: small.length, failures };
})()
