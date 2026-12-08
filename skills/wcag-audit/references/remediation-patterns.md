# Accessible Remediation Patterns

Ready-to-use patterns for fixing WCAG 2.2 AA violations in web components.

---

## 1. Target Size (Minimum) (SC 2.5.8)

Expand touch target to minimum 24x24 CSS pixels without changing visual layout using pseudo-elements.

```css
.site-icon-btn {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 16px;
  height: 16px;
}

.site-icon-btn::before {
  content: "";
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  min-width: 24px;
  min-height: 24px;
  width: 100%;
  height: 100%;
}
```

---

## 2. Visible Focus Indicators (SC 2.4.7 and SC 1.4.11)

Provide 3:1 minimum contrast focus outline with offset. Never leave `outline: none` unhandled.

```css
:focus {
  outline: none;
}

:focus-visible {
  outline: 2px solid #005a9c;
  outline-offset: 2px;
  border-radius: 2px;
}

/* On dark backgrounds */
[data-theme="dark"] :focus-visible,
.dark-surface :focus-visible {
  outline: 2px solid #90caf9;
  outline-offset: 2px;
}
```

---

## 3. Focus Not Obscured by Sticky Elements (SC 2.4.11)

Ensure fixed or sticky navigation headers do not mask focused form controls.

```css
html {
  scroll-padding-top: var(--site-header-height, 80px);
  scroll-padding-bottom: var(--site-footer-height, 40px);
}

:focus {
  scroll-margin-top: calc(var(--site-header-height, 80px) + 16px);
  scroll-margin-bottom: calc(var(--site-footer-height, 40px) + 16px);
}
```

---

## 4. Accessible Form Error Association (SC 1.3.1, SC 3.3.1, SC 3.3.2)

Associate error text and helper descriptions explicitly with form inputs.

```html
<div class="site-form-field">
  <label for="member-email" class="site-label">
    Email Address <span class="required" aria-hidden="true">*</span>
  </label>
  <input
    type="email"
    id="member-email"
    name="email"
    class="site-input"
    required
    aria-required="true"
    aria-invalid="true"
    aria-describedby="member-email-error member-email-hint"
    autocomplete="email"
  />
  <p id="member-email-hint" class="site-hint">We send renewal receipts here.</p>
  <p id="member-email-error" class="site-error" role="alert">
    Enter a valid email address with @ and domain.
  </p>
</div>
```

---

## 5. Drag Alternative for Reordering (SC 2.5.7)

Add explicit buttons alongside drag handles for roster reordering or priority management.

```html
<ul class="site-roster-list" role="list">
  <li class="site-roster-item" draggable="true">
    <span class="member-name">Jane Doe</span>
    <div class="reorder-actions">
      <button
        type="button"
        class="site-btn-reorder"
        aria-label="Move Jane Doe up"
        onclick="moveItemUp(this)"
      >
        Up
      </button>
      <button
        type="button"
        class="site-btn-reorder"
        aria-label="Move Jane Doe down"
        onclick="moveItemDown(this)"
      >
        Down
      </button>
    </div>
  </li>
</ul>
```

---

## 6. Accessible Authentication (SC 3.3.8)

Support password managers, copy-paste, and password visibility toggles. Never block the `paste` event.

```html
<div class="site-password-field">
  <label for="user-pass">Password</label>
  <div class="input-wrapper">
    <input
      type="password"
      id="user-pass"
      name="password"
      autocomplete="current-password"
      required
    />
    <button
      type="button"
      id="toggle-pass"
      aria-label="Show password"
      aria-pressed="false"
      onclick="togglePasswordVisibility()"
    >
      Show
    </button>
  </div>
</div>

<script>
  // Do NOT add event.preventDefault() on paste events
  document.getElementById('user-pass').addEventListener('paste', function(e) {
    // Intentionally allowed per WCAG 2.2 SC 3.3.8
  });
</script>
```

---

## 7. Modal Dialog Focus Trap and Dismissal (SC 2.1.1, SC 2.1.2, SC 4.1.2)

Manage keyboard focus and screen reader semantics in modal overlays.

```html
<div
  id="org-modal"
  class="site-modal"
  role="dialog"
  aria-modal="true"
  aria-labelledby="modal-title"
  hidden
>
  <div class="site-modal-backdrop" onclick="closeModal()"></div>
  <div class="site-modal-content">
    <h2 id="modal-title">Confirm Seat Allocation</h2>
    <p>Allocate 5 seats to Team Alpha?</p>
    <div class="modal-buttons">
      <button type="button" id="modal-confirm" class="btn-primary">Confirm</button>
      <button type="button" id="modal-cancel" class="btn-secondary" onclick="closeModal()">Cancel</button>
    </div>
    <button
      type="button"
      class="site-modal-close"
      aria-label="Close dialog"
      onclick="closeModal()"
    >
      x
    </button>
  </div>
</div>
```

```javascript
let triggerElement = null;

function openModal(trigger) {
  triggerElement = trigger;
  const modal = document.getElementById('org-modal');
  modal.removeAttribute('hidden');
  const confirmBtn = document.getElementById('modal-confirm');
  confirmBtn.focus();
  document.addEventListener('keydown', handleTrapKey);
}

function closeModal() {
  const modal = document.getElementById('org-modal');
  modal.setAttribute('hidden', '');
  document.removeEventListener('keydown', handleTrapKey);
  if (triggerElement) {
    triggerElement.focus();
  }
}

function handleTrapKey(e) {
  if (e.key === 'Escape') {
    closeModal();
    return;
  }
  if (e.key === 'Tab') {
    const modal = document.getElementById('org-modal');
    const focusables = modal.querySelectorAll('button:not([disabled]), input:not([disabled])');
    const first = focusables[0];
    const last = focusables[focusables.length - 1];
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  }
}
```

---

## 8. Redundant Entry Prevention in Multi-Step Forms (SC 3.3.7)

Prefill contact and billing details from previous steps or authenticated session data.

```html
<fieldset class="site-billing-fieldset">
  <legend>Billing Details</legend>
  <div class="site-checkbox-field">
    <input
      type="checkbox"
      id="same-as-member"
      name="same_as_member"
      checked
      onchange="toggleBillingAddress(this)"
    />
    <label for="same-as-member">Use member profile address</label>
  </div>
  <div id="billing-fields" class="subfields" hidden>
    <!-- Alternate address fields -->
  </div>
</fieldset>
```
