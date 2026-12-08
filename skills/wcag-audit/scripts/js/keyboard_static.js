(() => {
  const groups = new Set();
  const tabbable = Array.from(document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,summary,[tabindex],[contenteditable=true],iframe')).filter((el) => {
    if (el.disabled || el.getAttribute('tabindex') === '-1') return false;
    if (el.type === 'radio' && el.name) {
      const g = (el.form || document) + '|' + el.name;
      if (groups.has(g)) return false;
      groups.add(g);
    }
    return visible(el);
  });
  const first = tabbable.find((el) => el.tabIndex >= 0) || null;
  const href = first && first.tagName === 'A' ? first.getAttribute('href') || '' : '';
  let target = null;
  if (href.startsWith('#') && href.length > 1) {
    try { target = document.getElementById(decodeURIComponent(href.slice(1))); } catch (e) { target = document.getElementById(href.slice(1)); }
  }
  const positive = Array.from(document.querySelectorAll('[tabindex]')).filter((el) => parseInt(el.getAttribute('tabindex'), 10) > 0).map(sel);
  const fake = Array.from(document.querySelectorAll('[onclick],[role=button],[role=link],[role=tab],[role=menuitem],[role=checkbox],[role=switch]')).filter((el) => {
    if (!visible(el)) return false;
    const native = /^(A|BUTTON|INPUT|SELECT|TEXTAREA|SUMMARY)$/.test(el.tagName);
    return !native && !el.hasAttribute('tabindex');
  }).map(sel);
  const outlineNone = (rules) => Array.from(rules).some((r) => {
    if (r.cssRules) return outlineNone(r.cssRules);
    return r.selectorText && /:focus(?!-visible)/.test(r.selectorText) && /outline\s*:\s*(none|0)/.test(r.cssText);
  });
  const stylesheetsRemoveOutline = Array.from(document.styleSheets).some((s) => {
    try { return outlineNone(s.cssRules); } catch (e) { return false; }
  });
  return {
    tabbableCount: tabbable.length,
    skipLink: { firstIsAnchor: !!href.startsWith('#'), href, targetExists: !!target, firstSelector: first ? sel(first) : null },
    positiveTabindex: positive, notFocusable: fake, outlineRemovedInCss: stylesheetsRemoveOutline,
    scrollPaddingTop: getComputedStyle(document.documentElement).scrollPaddingTop,
    hasStickyOrFixed: Array.from(document.querySelectorAll('header,nav,div,aside')).some((e) => ['fixed', 'sticky'].includes(getComputedStyle(e).position) && visible(e)),
  };
})()
