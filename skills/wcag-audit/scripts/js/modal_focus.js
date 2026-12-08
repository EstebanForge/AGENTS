(() => {
  const el = document.querySelector('[data-a11y-modal="' + (window.__a11yModalMarker || '') + '"]');
  if (!el) return { error: 'marker lost' };
  return {
    inside: el.contains(document.activeElement),
    isBody: document.activeElement === document.body,
    selector: document.activeElement ? sel(document.activeElement) : null,
  };
})()
