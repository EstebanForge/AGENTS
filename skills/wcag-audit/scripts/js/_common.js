const sel = (el) => {
  if (!(el instanceof Element)) return String(el);
  if (el.id) return el.tagName.toLowerCase() + '#' + CSS.escape(el.id);
  const parts = [];
  for (let n = el; n && n.nodeType === 1 && parts.length < 4; n = n.parentElement) {
    let p = n.tagName.toLowerCase();
    const cls = (n.getAttribute('class') || '').trim().split(/\s+/).filter(Boolean).slice(0, 2);
    if (cls.length) p += '.' + cls.map((c) => CSS.escape(c)).join('.');
    parts.unshift(p);
  }
  return parts.join(' > ');
};
const uidOf = (el) => {
  const map = (window.__a11yUidMap = window.__a11yUidMap || new WeakMap());
  if (!map.has(el)) map.set(el, 'e' + (window.__a11yUidN = (window.__a11yUidN || 0) + 1));
  return map.get(el);
};
const visible = (el) => {
  const cs = getComputedStyle(el);
  if (cs.display === 'none' || cs.visibility === 'hidden' || cs.visibility === 'collapse') return false;
  const r = el.getBoundingClientRect();
  return r.width > 0 && r.height > 0;
};
const snippet = (el) => el.outerHTML.slice(0, 160);
const settle = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
const colorCtx = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
const colorParse = (c) => {
  if (typeof c !== 'string' || !c.trim()) return null;
  colorCtx.fillStyle = '#010203';
  const sentinel = colorCtx.fillStyle;
  colorCtx.fillStyle = c;
  if (colorCtx.fillStyle === sentinel && c.replace(/\s/g, '') !== 'rgb(1,2,3)') return null;
  colorCtx.clearRect(0, 0, 1, 1);
  colorCtx.fillRect(0, 0, 1, 1);
  const d = colorCtx.getImageData(0, 0, 1, 1).data;
  return { r: d[0], g: d[1], b: d[2], a: d[3] / 255 };
};
const disabledOf = (el) => el.disabled || !!el.closest('fieldset[disabled]') || el.getAttribute('aria-disabled') === 'true';
const closeLabelOf = (b) => /\b(close|dismiss|cancel)\b/i.test(b.getAttribute('aria-label') || '')
  || /\b(close|dismiss|cancel)\b/i.test(b.getAttribute('title') || '')
  || /\b(close|dismiss|cancel)\b/i.test(b.textContent || '')
  || /^[\u00d7\u2715x]$/i.test((b.textContent || '').trim());
