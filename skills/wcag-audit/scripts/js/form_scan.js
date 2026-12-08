(() => {
  const forms = Array.from(document.querySelectorAll('form')).filter((f) => visible(f));
  const required = (f) => Array.from(f.elements).filter((el) => {
    if (!(el instanceof HTMLInputElement || el instanceof HTMLTextAreaElement || el instanceof HTMLSelectElement)) return false;
    if (['hidden', 'submit', 'image', 'button', 'file', 'reset'].includes(el.type)) return false;
    return el.required || el.getAttribute('aria-required') === 'true';
  });
  const candidates = forms.map((f, i) => ({
    marker: 'f' + i,
    name: f.name || f.id || '',
    selector: sel(f),
    requiredCount: required(f).length,
    emailOptional: Array.from(f.elements).some((el) => el.type === 'email' && !el.required),
    stillValid: f.checkValidity(),
    action: (() => { try { return new URL(f.action || location.href, location.href).href; } catch (e) { return ''; } })(),
  })).filter((f) => f.requiredCount > 0 || f.emailOptional);
  candidates.forEach((f) => {
    const el = forms[parseInt(f.marker.slice(1), 10)];
    el.setAttribute('data-a11y-form', f.marker);
    const btn = Array.from(el.querySelectorAll('input[type=submit],button[type=submit],input[type=image],button:not([type])'))
      .find((b) => visible(b) && !disabledOf(b));
    if (btn) btn.setAttribute('data-a11y-submit', f.marker);
  });
  const live = Array.from(document.querySelectorAll('[aria-live], [role=status], [role=alert]')).map((el, i) => {
    const marker = 'l' + i;
    el.setAttribute('data-a11y-live', marker);
    return { marker, text: (el.textContent || '').trim().slice(0, 300) };
  });
  const alertTexts = Array.from(document.querySelectorAll('[role=alert]')).filter(visible)
    .map((el) => (el.textContent || '').trim()).filter(Boolean).sort();
  return {
    formsTotal: candidates.length,
    forms: candidates.slice(0, 3),
    liveRegions: live,
    alertTexts,
    focusSelector: document.activeElement ? sel(document.activeElement) : null,
  };
})()
