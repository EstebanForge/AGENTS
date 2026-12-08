(() => {
  const FORM = window.__a11yFormMarker || '';
  const form = document.querySelector('[data-a11y-form="' + FORM + '"]');
  if (!form) return { error: 'form marker lost' };
  let cleared = 0;
  for (const el of form.elements) {
    if (!(el instanceof HTMLInputElement || el instanceof HTMLTextAreaElement)) continue;
    if (['hidden', 'submit', 'image', 'button', 'file', 'reset', 'checkbox', 'radio'].includes(el.type)) continue;
    if (el.disabled || el.readOnly) continue;
    el.setAttribute('value', '');
    el.value = '';
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.dispatchEvent(new Event('change', { bubbles: true }));
    cleared++;
  }
  const email = form.querySelector('input[type=email]');
  if (email && !email.required && !email.disabled) {
    email.value = 'not-an-email';
    email.dispatchEvent(new Event('input', { bubbles: true }));
    email.dispatchEvent(new Event('change', { bubbles: true }));
  }
  if (form.checkValidity()) return { cleared, skipped: 'form still valid after clearing (prefilled or preselected); not submitted' };
  const btn = form.querySelector('[data-a11y-submit="' + FORM + '"]') || Array.from(form.querySelectorAll('input[type=submit],button[type=submit],button:not([type])')).find((b) => visible(b) && !disabledOf(b));
  if (!btn) return { cleared, error: 'no enabled submit button' };
  btn.click();
  return { cleared, submitted: true };
})()
