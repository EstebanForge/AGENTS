(async () => {
  await settle();
  const el = document.activeElement;
  if (!el || el === document.body || el === document.documentElement) return { body: true };
  const alpha = (c) => { const p = colorParse(c); return p ? p.a : 1; };
  const ring = () => {
    const c = getComputedStyle(el);
    return {
      outline: c.outlineStyle !== 'none' && parseFloat(c.outlineWidth) > 0 && alpha(c.outlineColor) > 0,
      shadow: c.boxShadow !== 'none',
    };
  };
  const focusedRing = ring();
  let preExisting = false;
  try {
    el.blur();
    await settle();
    const blurredRing = ring();
    preExisting = blurredRing.outline === focusedRing.outline && blurredRing.shadow === focusedRing.shadow;
    el.focus({ preventScroll: true });
    await settle();
  } catch (e) { preExisting = false; }
  const r = el.getBoundingClientRect();
  const name = el.getAttribute('aria-label') || el.getAttribute('aria-labelledby') || (el.innerText || el.value || el.getAttribute('title') || el.getAttribute('alt') || '').trim().slice(0, 60);
  const pts = [[0.5, 0.5], [0.1, 0.1], [0.9, 0.1], [0.1, 0.9], [0.9, 0.9]].map(([fx, fy]) => [r.left + r.width * fx, r.top + r.height * fy]);
  const offscreen = pts.filter(([x, y]) => x < 0 || y < 0 || x > innerWidth || y > innerHeight).length;
  const inViewPts = pts.length - offscreen;
  const covered = pts.filter(([x, y]) => {
    if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) return false;
    const top = document.elementFromPoint(x, y);
    return !top || !(top === el || el.contains(top));
  }).length;
  const inView = r.bottom > 0 && r.right > 0 && r.top < innerHeight && r.left < innerWidth;
  return {
    uid: uidOf(el), selector: sel(el), tag: el.tagName.toLowerCase(), role: el.getAttribute('role'), name,
    indicator: (focusedRing.outline || focusedRing.shadow) && !preExisting, outline: focusedRing.outline, shadow: focusedRing.shadow, preExistingRing: preExisting,
    obscured: inViewPts > 0 && covered === inViewPts, partlyObscured: inViewPts > 0 && covered > 0 && covered < inViewPts,
    offscreenPts: offscreen, inView,
    tabindex: el.getAttribute('tabindex'), rect: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)],
  };
})()
