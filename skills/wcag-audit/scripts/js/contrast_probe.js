(async () => {
  await settle();
  const over = (f, b) => ({ r: f.r * f.a + b.r * (1 - f.a), g: f.g * f.a + b.g * (1 - f.a), b: f.b * f.a + b.b * (1 - f.a), a: 1 });
  const darkScheme = matchMedia('(prefers-color-scheme: dark)').matches;
  const bgOf = (el) => {
    const stack = [];
    let indeterminate = false, opaque = false;
    for (let n = el; n; n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (cs.backgroundImage !== 'none') indeterminate = true;
      const c = colorParse(cs.backgroundColor);
      if (c && c.a > 0) { stack.push(c); if (c.a === 1) { opaque = true; break; } }
    }
    let base = { r: 255, g: 255, b: 255, a: 1 };
    if (!opaque && darkScheme) indeterminate = true;
    for (let i = stack.length - 1; i >= 0; i--) base = over(stack[i], base);
    return { base, indeterminate };
  };
  const opacityOf = (el) => { let o = 1; for (let n = el; n; n = n.parentElement) o *= parseFloat(getComputedStyle(n).opacity); return o; };
  const hiddenByClip = (cs) => {
    const clip = (cs.clipPath + ' ' + (cs.clip === 'auto' ? '' : cs.clip)).replace(/\s/g, '');
    return cs.clipPath !== 'none' && /inset\(50%\)|rect\(0,0,0,0\)|rect\(0px,0px,0px,0px\)/.test(clip);
  };
  const hex = (c) => '#' + [c.r, c.g, c.b].map((v) => Math.round(Math.max(0, Math.min(255, v))).toString(16).padStart(2, '0')).join('');
  const texts = [], ui = [], seen = new Set();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let unparsed = 0, rawTexts = 0;
  for (let t = walker.nextNode(); t; t = walker.nextNode()) {
    if (!t.textContent.trim()) continue;
    rawTexts++;
    const el = t.parentElement;
    if (!el || seen.has(el) || !visible(el) || /^(SCRIPT|STYLE|NOSCRIPT)$/.test(el.tagName)) continue;
    const cs = getComputedStyle(el);
    if (opacityOf(el) === 0 || hiddenByClip(cs)) continue;
    if (el.checkVisibility && !el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
    seen.add(el);
    if (el.closest('[disabled],[aria-disabled=true]')) continue;
    const { base, indeterminate } = bgOf(el);
    const fgc = colorParse(cs.color);
    if (!fgc) { unparsed++; continue; }
    fgc.a *= opacityOf(el);
    const fg = over(fgc, base);
    const px = parseFloat(cs.fontSize), bold = parseInt(cs.fontWeight, 10) >= 700;
    texts.push({ selector: sel(el), uid: uidOf(el), fg: hex(fg), bg: hex(base), large: px >= 24 || (px >= 18.66 && bold), px, text: t.textContent.trim().slice(0, 40), indeterminate });
  }
  document.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio]):not([type=submit]):not([type=button]):not([type=image]),select,textarea').forEach((el) => {
    if (!visible(el) || disabledOf(el)) return;
    const cs = getComputedStyle(el);
    const parentBg = bgOf(el.parentElement || document.body);
    const own = colorParse(cs.backgroundColor);
    const edgeColors = [];
    for (const side of ['Top', 'Right', 'Bottom', 'Left']) {
      const c = parseFloat(cs['border' + side + 'Width']) > 0 && cs['border' + side + 'Style'] !== 'none' ? colorParse(cs['border' + side + 'Color']) : null;
      if (c && c.a > 0) edgeColors.push(c);
    }
    for (const shadow of cs.boxShadow !== 'none' ? cs.boxShadow.split(/,(?![^(]*\))/) : []) {
      const color = (shadow.match(/(rgba?\([^)]*\)|color\([^)]*\))/) || [])[1];
      const lengths = shadow.match(/-?[\d.]+(?:px|em|rem)/g) || [];
      const c = color ? colorParse(color) : null;
      if (c && c.a > 0 && (lengths[2] === '0px' || shadow.includes('inset'))) edgeColors.push(c);
    }
    ui.push({
      selector: sel(el), uid: uidOf(el),
      border: edgeColors.length ? hex(over(edgeColors[0], parentBg.base)) : null,
      edges: edgeColors.map((c) => hex(over(c, parentBg.base))),
      fieldBg: own && own.a > 0 ? hex(over(own, parentBg.base)) : null,
      parentBg: hex(parentBg.base),
      indeterminate: parentBg.indeterminate || edgeColors.some((c) => c.a < 1),
    });
  });
  const textSlice = texts.slice(0, 1500), uiSlice = ui.slice(0, 300);
  return { texts: textSlice, textCount: rawTexts, textsTruncated: texts.length > 1500, ui: uiSlice, uiTruncated: ui.length > 300, unparsed };
})()
