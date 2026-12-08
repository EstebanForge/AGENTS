(() => {
  const el = document.querySelector('[data-a11y-modal="' + (window.__a11yModalMarker || '') + '"]');
  if (!el) return { error: 'marker lost' };
  const tabbables = Array.from(el.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,summary,[tabindex]'))
    .filter((n) => !n.disabled && n.getAttribute('tabindex') !== '-1' && visible(n));
  let closeMarkers = Array.from(el.querySelectorAll('[data-a11y-close]'))
    .map((b) => b.getAttribute('data-a11y-close')).filter((v) => v && v.startsWith(window.__a11yModalMarker + ':'));
  if (!closeMarkers.length) {
    // scan-time stamping can miss (a closed modal's buttons were invisible then): stamp now
    closeMarkers = Array.from(el.querySelectorAll('button'))
      .filter((b) => visible(b) && (b.hasAttribute('data-bs-dismiss') || b.hasAttribute('data-a11y-dialog-hide')
        || b.hasAttribute('data-dismiss') || b.classList.contains('close') || closeLabelOf(b))).slice(0, 3)
      .map((b, i) => { const v = window.__a11yModalMarker + ':fb' + i; b.setAttribute('data-a11y-close', v); return v; });
  }
  return {
    open: visible(el),
    native: el.tagName === 'DIALOG',
    focusInside: el.contains(document.activeElement),
    focusSelector: document.activeElement ? sel(document.activeElement) : null,
    isBody: document.activeElement === document.body,
    tabbablesInside: tabbables.length,
    closeMarkers,
  };
})()
