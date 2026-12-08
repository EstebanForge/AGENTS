(() => {
  const containers = Array.from(document.querySelectorAll('dialog, [role="dialog"], [aria-modal="true"]'));
  const modals = containers.slice(0, 3).map((el, i) => {
    const marker = 'm' + i;
    el.setAttribute('data-a11y-modal', marker);
    const kind = el.tagName === 'DIALOG' ? 'native' : (el.getAttribute('aria-modal') === 'true' ? 'strict' : 'nonmodal');
    const id = el.id || '';
    let trigger = null;
    if (id) {
      const esc = CSS.escape(id);
      for (const t of [`[aria-controls="${esc}"]`, `[data-bs-target="#${esc}"]`,
        `[data-bs-toggle="modal"][href="#${esc}"]`, `[href="#${esc}"]`,
        `[data-a11y-dialog-show="${esc}"]`, `[data-modal-open="${esc}"]`]) {
        try {
          const n = document.querySelector(t);
          if (n && visible(n)) { trigger = n; break; }
        } catch (e) {}
      }
      if (!trigger) {
        trigger = Array.from(document.querySelectorAll('button[aria-haspopup="dialog"]'))
          .find((b) => visible(b) && b.getAttribute('aria-controls') === id) || null;
      }
    }
    if (trigger) trigger.setAttribute('data-a11y-modal-trigger', marker);
    const closes = Array.from(el.querySelectorAll('button'))
      .filter((b) => b.hasAttribute('data-bs-dismiss') || b.hasAttribute('data-a11y-dialog-hide')
        || b.hasAttribute('data-dismiss') || b.classList.contains('close') || closeLabelOf(b)).slice(0, 3);
    closes.forEach((b, ci) => b.setAttribute('data-a11y-close', marker + ':' + ci));
    return { marker, selector: sel(el), native: el.tagName === 'DIALOG', kind, openNow: visible(el),
             triggerSelector: trigger ? sel(trigger) : null, closeCount: closes.length };
  });
  return { modalsTotal: containers.length, modals };
})()
