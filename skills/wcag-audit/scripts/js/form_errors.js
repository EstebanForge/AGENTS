(() => {
  const describedText = (el) => {
    const ids = (el.getAttribute('aria-describedby') || '').split(/\s+/).filter(Boolean);
    const texts = ids.map((id) => document.getElementById(id)).filter(Boolean)
      .map((n) => (n.textContent || '').trim()).filter(Boolean);
    return texts.join(' | ').slice(0, 160);
  };
  const form = document.querySelector('[data-a11y-form="' + (window.__a11yFormMarker || '') + '"]');
  const scope = form || document;
  const markerLost = !form;
  const errorSel = '[role=alert], [class*=error i], [class*=invalid i], .gfield_error, .gform_validation_error, .wpcf7-not-valid-tip, .frm_error';
  const notNegated = (el) => !/no.error|errorless/i.test(el.getAttribute('class') || '') && !/no.error/i.test(el.id || '');
  const errorTextNodes = Array.from(scope.querySelectorAll(errorSel))
    .filter(visible).filter(notNegated)
    .map((el) => ({ selector: sel(el), text: (el.textContent || '').trim().slice(0, 120) }))
    .filter((n) => n.text);
  const invalid = markerLost
    ? Array.from(document.querySelectorAll('[aria-invalid="true"]')).filter(visible)
    : Array.from(form.elements).filter((el) => el.getAttribute('aria-invalid') === 'true');
  const fields = invalid.map((el) => ({
    selector: sel(el),
    described: describedText(el),
    validationMessage: typeof el.validationMessage === 'string' ? el.validationMessage.slice(0, 120) : '',
  }));
  const liveTexts = Array.from(document.querySelectorAll('[aria-live], [role=status], [role=alert]')).filter(visible)
    .map((el) => (el.textContent || '').trim().slice(0, 300)).filter(Boolean).sort();
  const alertTexts = Array.from(document.querySelectorAll('[role=alert]')).filter(visible)
    .map((el) => (el.textContent || '').trim()).filter(Boolean).sort();
  return {
    markerLost,
    valid: markerLost ? null : form.checkValidity(),
    fields,
    errorTextNodes,
    liveTexts,
    alertTexts,
    focusSelector: document.activeElement ? sel(document.activeElement) : null,
  };
})()
