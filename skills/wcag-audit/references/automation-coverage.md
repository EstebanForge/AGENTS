# Automation Coverage Matrix

Labels: AUTO = a script gives a pass/fail you can trust. PARTIAL = a script finds failures, a human confirms passes. MANUAL = no reliable script.

| SC | Topic | Level | Script |
|---|---|---|---|
| 1.1.1 | Non-text content | PARTIAL | `axe_scan` finds missing alt; alt quality is manual |
| 1.3.1 | Info and relationships | PARTIAL | `axe_scan` (labels, tables, lists, headings); `form_submit` flags error text or `aria-invalid` without the field pairing as review items |
| 1.3.4 | Orientation | MANUAL | |
| 1.3.5 | Identify input purpose | PARTIAL | `axe_scan` (`autocomplete-valid`) |
| 1.4.1 | Use of color | MANUAL | `axe_scan` flags link-in-text only |
| 1.4.3 | Contrast (minimum) | PARTIAL | `computed_contrast`; placeholders, input values, pseudo-element text, text over images or gradients, hover and focus states, and blend modes stay manual; review items appear for canvas-unparsed colors |
| 1.4.4 | Resize text | PARTIAL | `reflow_zoom` (viewport meta only); 200% text zoom is manual |
| 1.4.10 | Reflow | PARTIAL | `reflow_zoom`; data tables and maps may be exempt |
| 1.4.11 | Non-text contrast | PARTIAL | `computed_contrast` (all four border sides, solid box-shadows); icons and states are manual |
| 1.4.12 | Text spacing | PARTIAL | `reflow_zoom` (clipping after a verified override); overlap and un-clipped overflow are manual |
| 1.4.13 | Content on hover or focus | MANUAL | |
| 2.1.1 | Keyboard | PARTIAL | `keyboard_walk` (reach, fake controls); operability is manual |
| 2.1.2 | No keyboard trap | PARTIAL | `keyboard_walk` (Tab loop), `modal_walk` (scripted open, Tab containment, Escape, focus return) |
| 2.4.1 | Bypass blocks | PARTIAL | `keyboard_walk` (skip link), `axe_scan` (landmarks) |
| 2.4.2 | Page titled | PARTIAL | `axe_scan` checks presence only; descriptiveness is manual |
| 2.4.3 | Focus order | PARTIAL | `keyboard_walk` (positive tabindex, order dump); `modal_walk` (focus entry on open, Tab containment, focus return after close); logical order is manual |
| 2.4.4 | Link purpose | PARTIAL | `axe_scan` (`link-name`) |
| 2.4.6 | Headings and labels | PARTIAL | `axe_scan` (empty heading) |
| 2.4.7 | Focus visible | PARTIAL | `keyboard_walk` (ring compared before and after blur); indicator on a sibling proxy element is manual |
| 2.4.11 | Focus not obscured | PARTIAL | `keyboard_walk` (hit-testing on 5 points, one scroll state); pointer-events overlays and revealed content stay manual |
| 2.5.3 | Label in name | PARTIAL | `axe_scan` (`label-content-name-mismatch`) |
| 2.5.7 | Dragging movements | MANUAL | |
| 2.5.8 | Target size | PARTIAL | `target_size` (spacing, inline, label-union, enlarged, UA-control exceptions); essential and equivalent exceptions are manual, plus `axe_scan` (`target-size`) |
| 3.1.1 | Language of page | PARTIAL | `axe_scan` on the audited page and `crawl_diff` on crawled pages check presence only; correctness of the language is manual |
| 3.2.6 | Consistent help | PARTIAL | `crawl_diff` diffs help mechanism sets (mailto, tel, contact links, chat widgets) and nav sets across pages; drift is labeled 3.2.6 only when a strict majority template exists and only for help mechanisms and nav order; needs 3 or more loaded pages; relative order and non-standard help stay manual |
| 3.3.1 | Error identification | PARTIAL | `form_submit` with `--submit-forms` (empty submits; ties errors to fields; still-valid and disabled-button forms skipped); a submit with no visible error is a confirm-by-hand item, not an automatic fail; without the flag it is a gap; suggestion wording is manual |
| 3.3.2 | Labels or instructions | PARTIAL | `axe_scan` (`label`) |
| 3.3.3 | Error suggestion | PARTIAL | `form_submit` reports which fields carry error text; the wording quality is manual |
| 3.3.7 | Redundant entry | MANUAL | |
| 3.3.8 | Accessible authentication | MANUAL | |
| 4.1.2 | Name, role, value | PARTIAL | `axe_scan` finds missing name or role; wrong values and state changes are manual; `modal_walk` checks focus entry on open |
| 4.1.3 | Status messages | PARTIAL | `form_submit` (live-region change, alert region, or focus move after submit); the native validation bubble is invisible to both backends and reads as confirm-by-hand; non-form statuses are manual |

## Known limits

- `:hover`, `:focus` and `:active` colors are not forced; contrast of those states is manual.
- Pages behind login or open modals need a prior login or scripted state; scanners test only what the page shows when loaded. `--session` reuses an agent-browser session the human logged into.
- A strict CSP can block style injection in `reflow_zoom`; the check then reports the 1.4.12 result as a review item instead of a pass. The Playwright backend evaluates probes over CDP, which page CSP cannot block; the agent-browser backend may refuse axe injection (exit 2).
- The `target-size` rule in axe-core is off by default; `axe_scan` turns it on.
- Hit-testing samples 5 points per element and cannot see `pointer-events:none` overlays; shadow DOM and iframe contents are not walked.
- `--submit-forms` sends real data: use it only where staging junk is acceptable, and expect it to create entries. Forms behind CSRF that reject empty submits read as blocked-with-no-error. Forms that are still valid after clearing (prefilled defaults) and forms with a disabled submit button are skipped and reported as review items.
- `modal_walk` recognizes dialog, `[role=dialog]`, `[aria-modal]` and the common trigger patterns (`aria-controls`, Bootstrap data attributes, `aria-haspopup`); non-standard widgets are reported, not tested. Chromium wraps dialog focus through one body stop between cycles, which the walk tolerates.
- `crawl_diff` help and nav detection is heuristic (mail, tel, contact, chat patterns); diffing needs 3 or more loaded pages, login-gated pages poison the diff (they all look like the login page), and relative order of help stays manual. The sitemap fetch obeys the same host allowlist as page loads (one index level, 5 MB read cap, off-host redirects refused).
- Alpha compositing assumes a white page canvas; dark-scheme pages with no author background produce review items.
- Zero violations does not mean conformance. Every script lists its review items and the verdict names the gaps.

## Not built yet (candidates)

Overlap detection for text spacing (1.4.12), motion and media scan (2.2.2), report renderer.
