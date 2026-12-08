# WCAG 2.2 Conformance Reference (Level A and AA)

This reference defines all Level A and Level AA criteria for Web Content Accessibility Guidelines (WCAG) 2.2 (ISO/IEC 40500:2025). Use this checklist during source code evaluation and interactive inspection.

> [!NOTE]
> WCAG 2.2 removed Success Criterion 4.1.1 (Parsing). HTML syntax errors are now evaluated under SC 1.3.1 (Info and Relationships) and SC 4.1.2 (Name, Role, Value). Do not fail code solely on 4.1.1.
> WCAG 3.0 remains an unfinalized Working Draft and is not a valid conformance target.

---

## 1. Perceivable

Information and user interface components must be presentable to users in ways they can perceive.

### 1.1 Text Alternatives
- **1.1.1 Non-text Content (Level A)**: All non-text content has a text alternative.
  - Informative images: Meaningful `alt` describing content or intent.
  - Decorative images: Empty `alt=""` or `aria-hidden="true"`.
  - Icon buttons: Clear `aria-label` or visually hidden screen reader text (`.screen-reader-text` / `.sr-only`).
  - CAPTCHA / Audio / Video: Provide alternative modalities.
  - *Site Check*: Ensure form submit icons and avatar images include valid text alternatives.

### 1.2 Time-based Media
- **1.2.1 Audio-only and Video-only (Prerecorded) (Level A)**: Provide text transcripts for audio-only and text or audio descriptions for video-only.
- **1.2.2 Captions (Prerecorded) (Level A)**: Synchronized captions for all prerecorded video with audio.
- **1.2.3 Audio Description or Media Alternative (Prerecorded) (Level A)**: Narration describing key visual details in prerecorded video.
- **1.2.5 Audio Description (Prerecorded) (Level AA)**: Dedicated audio description track for prerecorded video.

### 1.3 Adaptable
- **1.3.1 Info and Relationships (Level A)**: Semantic structure conveys programmatic meaning.
  - Headings: Strict sequential hierarchy (`h1` through `h6`) without skipping levels for visual style.
  - Form Fields: Explicit `<label for="field_id">` or `aria-labelledby`.
  - Lists: Ordered `<ol>`, unordered `<ul>`, and description `<dl>` elements instead of styled lines of divs.
  - Data Tables: Accessible column and row headers with `<th scope="col">` and `<th scope="row">`.
  - Landmarks: Correct `<header>`, `<nav>`, `<main>`, `<footer>`, `<aside>`, or role equivalents.
  - *Site Check*: Verify data tables (admin rosters, subscription lists) use proper `<th scope="col">`.
- **1.3.2 Meaningful Sequence (Level A)**: DOM reading order matches visual reading order. CSS flexbox `order` or grid positioning must not reverse comprehension.
- **1.3.3 Sensory Characteristics (Level A)**: Instructions do not rely only on shape, size, visual location, or sound (e.g. "click the round button on the right").
- **1.3.4 Orientation (Level AA)**: Content works in both portrait and landscape orientations without forced locking.
- **1.3.5 Identify Input Purpose (Level AA)**: Inputs collecting personal user data have standard autocomplete attributes (e.g. `autocomplete="name"`, `autocomplete="email"`).

### 1.4 Distinguishable
- **1.4.1 Use of Color (Level A)**: Color is not the single visual means of conveying information, indicating an action, or distinguishing an element.
  - Links: Include underline or distinct non-color identifier in body text.
  - Form Errors: Pair color changes with icons and explicit error text.
- **1.4.2 Audio Control (Level A)**: Any audio playing automatically for more than 3 seconds can be paused, stopped, or muted independently.
- **1.4.3 Contrast (Minimum) (Level AA)**:
  - Standard text (< 18pt or < 14pt bold): Minimum 4.5:1 ratio against background.
  - Large text (>= 18pt or >= 14pt bold): Minimum 3.0:1 ratio against background.
  - Check light and dark modes, hover states, active states, and semi-transparent badges.
- **1.4.4 Resize Text (Level AA)**: Text can scale up to 200% without loss of content, clipped containers, or broken functionality.
- **1.4.5 Images of Text (Level AA)**: Real text is used rather than raster images of text, except for logos and brand assets.
- **1.4.10 Reflow (Level AA)**: Content reflows without loss of information and without two-dimensional scrolling at 320px CSS width (equivalent to 400% zoom on 1280px display).
- **1.4.11 Non-text Contrast (Level AA)**: Minimum 3.0:1 contrast ratio against adjacent colors for:
  - User interface components: Form input borders, custom checkboxes, toggles, button outlines.
  - Graphical objects: Standalone icons, charts, functional infographics.
  - Focus indicators: Visible focus rings against background and adjacent element boundaries.
- **1.4.12 Text Spacing (Level AA)**: No loss of content or functionality when applying user styles:
  - Line height >= 1.5 times font size.
  - Paragraph spacing >= 2.0 times font size.
  - Letter spacing >= 0.12 times font size.
  - Word spacing >= 0.16 times font size.
- **1.4.13 Content on Hover or Focus (Level AA)**: Tooltips or popovers triggered by hover or focus must be:
  - Dismissible: Pressing Escape hides content without moving focus.
  - Hoverable: Cursor can move over the popover without the popover disappearing.
  - Persistent: Remains visible until user removes trigger or dismisses.

---

## 2. Operable

User interface components and navigation must be operable.

### 2.1 Keyboard Accessible
- **2.1.1 Keyboard (Level A)**: All functionality is operable through keyboard alone without requiring precise timing.
- **2.1.2 No Keyboard Trap (Level A)**: Keyboard focus can enter and exit every component using standard keys (Tab, Shift+Tab, Escape). Modals must trap focus while open and release focus upon close.
- **2.1.4 Character Key Shortcuts (Level A)**: Single-key shortcuts can be turned off, remapped, or active only when focused on that component.

### 2.2 Enough Time
- **2.2.1 Timing Adjustable (Level A)**: Users can turn off, adjust, or extend session timeouts (e.g. checkout session expiration warnings).
- **2.2.2 Pause, Stop, Hide (Level A)**: Moving, blinking, scrolling, or auto-updating content lasting > 5 seconds can be paused or stopped.

### 2.3 Seizures and Physical Reactions
- **2.3.1 Three Flashes or Below Threshold (Level A)**: Content does not flash more than three times per second.

### 2.4 Navigable
- **2.4.1 Bypass Blocks (Level A)**: A skip link (e.g. "Skip to main content") is present at the beginning of the page to bypass repetitive navigation.
- **2.4.2 Page Titled (Level A)**: Each page has a unique, descriptive `<title>` element.
- **2.4.3 Focus Order (Level A)**: Focusable components receive focus in a logical sequential order preserving meaning and operability. Positive `tabindex` is forbidden.
- **2.4.4 Link Purpose (In Context) (Level A)**: Purpose of each link can be determined from the link text alone or from context. Vague text like "Click here" or "Read more" without programmatic context fails.
- **2.4.5 Multiple Ways (Level AA)**: More than one way is available to locate a web page (e.g. site search, sitemap, primary navigation menu, breadcrumbs).
- **2.4.6 Headings and Labels (Level AA)**: Headings and labels describe topic or purpose clearly.
- **2.4.7 Focus Visible (Level AA)**: Any keyboard-operable interface has a visible focus indicator. Suppressing focus outlines with `outline: none` without a high-contrast replacement is a critical failure.
- **2.4.11 Focus Not Obscured (Minimum) (Level AA - NEW in WCAG 2.2)**:
  - When an element receives keyboard focus, it must not be completely hidden behind sticky headers, floating cookie notices, chat widgets, or bottom navigation bars.
  - *Site Check*: Ensure sticky headers do not obscure focused form inputs during keyboard tabbing.

### 2.5 Input Modalities
- **2.5.1 Pointer Gestures (Level A)**: Multipoint or path-based gestures have single-pointer alternatives without path dependency.
- **2.5.2 Pointer Cancellation (Level A)**: Activation occurs on the up-event, with ability to cancel or abort before completion.
- **2.5.3 Label in Name (Level A)**: Accessible name contains the visible text label for interactive controls.
- **2.5.4 Motion Actuation (Level A)**: Features triggered by device motion (shake, tilt) can be operated by interface controls and disabled.
- **2.5.7 Dragging Movements (Level AA - NEW in WCAG 2.2)**:
  - Any feature operated by dragging (reordering items, sliders, canvas dragging) provides a single-pointer click or button alternative.
  - *Site Check*: Reorderable lists (sortable tables, priority lists) must provide click buttons (e.g. "Move Up" / "Move Down") in addition to drag handles.
- **2.5.8 Target Size (Minimum) (Level AA - NEW in WCAG 2.2)**:
  - Interactive targets have a minimum size of 24x24 CSS pixels, or sufficient spacing so that an offset 24px diameter circle touches no other active target.
  - Exceptions: Inline text links, native unstyled HTML controls, essential visual representations.
  - *Site Check*: Close buttons, table action icon buttons, and pagination controls.

---

## 3. Understandable

Information and the operation of the user interface must be understandable.

### 3.1 Readable
- **3.1.1 Language of Page (Level A)**: The root `<html>` element has a valid `lang` attribute (e.g. `lang="en"`).
- **3.1.2 Language of Parts (Level AA)**: Sections or phrases in a different language specify a local `lang` attribute.

### 3.2 Predictable
- **3.2.1 On Focus (Level A)**: Receiving focus does not trigger an unexpected change of context (e.g. auto-submitting a form or launching a new tab).
- **3.2.2 On Input (Level A)**: Changing the value of a control does not automatically trigger a change of context unless warned beforehand.
- **3.2.3 Consistent Navigation (Level AA)**: Repeated navigation mechanisms appear in the same relative order across pages.
- **3.2.4 Consistent Identification (Level AA)**: Components with the same functionality are identified consistently across the site.
- **3.2.6 Consistent Help (Level A - NEW in WCAG 2.2)**:
  - When help mechanisms (contact info, support chat, self-service FAQ, contact form) exist across multiple pages, they appear in the same relative location and order.
  - *Site Check*: Help buttons, contact links, or chat widgets across pages.

### 3.3 Input Assistance
- **3.3.1 Error Identification (Level A)**: Input errors are automatically detected, identified to the user, and described in text.
- **3.3.2 Labels or Instructions (Level A)**: Inputs require visible labels or instructions when input is needed.
- **3.3.3 Error Suggestion (Level AA)**: If an input error is detected and suggestions are known, suggestions are provided to the user.
- **3.3.4 Error Prevention (Legal, Financial, Data) (Level AA)**: For transactions (purchases, subscriptions, member records):
  - Submissions are reversible, OR
  - Data is checked for input errors and user has opportunity to correct, OR
  - A confirmation step is provided before final submission.
  - *Site Check*: Checkout, purchase flows, subscription renewals, and list deletion actions.
- **3.3.7 Redundant Entry (Level A - NEW in WCAG 2.2)**:
  - Information previously entered in the same session/flow is auto-populated or available for selection, unless re-entering is essential (e.g. password verification).
  - *Site Check*: Multi-step checkout or multi-page forms collecting billing and personal details.
- **3.3.8 Accessible Authentication (Minimum) (Level AA - NEW in WCAG 2.2)**:
  - Authentication must not depend on a cognitive function test (memorizing passwords, solving math problems, remembering puzzles) without at least one alternative:
    - Support for password managers and clipboard pasting (`paste` must not be blocked).
    - WebAuthn, passkeys, biometrics, or hardware security keys.
    - Magic link or one-time code sent to email/SMS.
    - Object recognition or personal content recognition.
  - *Site Check*: Login and password fields must allow pasting and browser password autofill.

---

## 4. Robust

Content must be robust enough that it can be interpreted by a wide variety of user agents, including assistive technologies.

### 4.1 Compatible
- **4.1.2 Name, Role, Value (Level A)**:
  - Every interactive UI component exposes its accessible name, ARIA role, and current state (`aria-expanded`, `aria-selected`, `aria-checked`, `aria-disabled`).
  - Screen readers are notified of state changes via valid ARIA properties.
  - *Site Check*: Custom dropdowns, accordion drawers, modal dialogs, and tabs.
- **4.1.3 Status Messages (Level AA)**:
  - Status messages and alerts can be programmatically determined via `role="status"`, `role="alert"`, or `aria-live="polite"` without receiving focus.
  - *Site Check*: AJAX submission messages, cart update banners, and toast notifications.
