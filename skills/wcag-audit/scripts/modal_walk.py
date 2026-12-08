#!/usr/bin/env python3
"""Open dialogs programmatically and test keyboard containment (SC 2.1.2, 2.4.3).

For up to three dialog patterns per page: open through the found trigger (focusing it first, or
showModal() for closed native dialogs), verify focus moves inside, walk Tab until it escapes or
wraps, close through Escape first and a close button second, and check focus returns to the
trigger. Tab escaping a modal is a 2.4.3 finding (2.1.2 only fails when the modal cannot be left
or closed); Escape-with-working-button is an APG-pattern review item. role=dialog without
aria-modal is treated as non-modal: trap and close behaviors are not tested. Non-standard
widgets without a recognizable pattern are reported, not tested.
"""

from __future__ import annotations

import json
import time
from typing import Any, Dict, List, Tuple

from a11y_browser import Driver, probe

WAIT = "(() => new Promise((r) => setTimeout(r, 450)))()"
FOCUS_MODAL = ("(() => { const el = document.querySelector('[data-a11y-modal=\"' + window.__a11yModalMarker + '\"]');"
               " if (el && typeof el.focus === 'function') { try { el.focus(); } catch (e) {} } return true; })()")


def check(d: Driver) -> Tuple[Dict[str, Any], str]:
    scan = d.eval(probe("modal_scan.js")) or {}
    modals = scan.get("modals") or []
    total = scan.get("modalsTotal", len(modals))
    if not modals:
        result = {"check": "modal_walk", "pass": True, "needsHuman": 0, "modalsFound": 0, "issues": []}
        return result, "modal walk: no dialog patterns found"
    issues: List[Dict[str, str]] = []
    url_page = d.eval("location.href")
    reports = []
    for i in range(len(modals)):
        # re-scan before every modal: opening the page between modals resets the markers
        scan = d.eval(probe("modal_scan.js")) or {}
        if i >= len(scan.get("modals") or []):
            break
        m = scan["modals"][i]
        rep: Dict[str, Any] = {"selector": m["selector"], "native": m["native"], "kind": m.get("kind"),
                               "openedVia": "", "outcome": "", "issues": 0}
        fissues: List[Dict[str, str]] = []
        d.eval(f"window.__a11yModalMarker = {m['marker']!r}")
        if m.get("openNow"):
            rep["openedVia"] = "already open"
        elif m.get("triggerSelector"):
            trig = json.dumps(m["triggerSelector"])
            try:
                click = d.eval("(() => { const t = document.querySelector('[data-a11y-modal-trigger=\"' + window.__a11yModalMarker + '\"]')"
                               f" || document.querySelector({trig});"
                               " if (!t) return 'trigger gone'; if (typeof t.focus === 'function') t.focus(); t.click(); return 'clicked'; })()")
            except Exception:
                click = "click failed"
            rep["openedVia"] = f"trigger click ({click})"
            d.eval(WAIT)
        elif m.get("native"):
            d.eval("(() => { const el = document.querySelector('[data-a11y-modal=\"' + window.__a11yModalMarker + '\"]');"
                   " try { el.showModal(); return true; } catch (e) { return String(e); } })()")
            rep["openedVia"] = "showModal() (no trigger found)"
            d.eval(WAIT)
        else:
            rep["outcome"] = "dialog pattern found but no trigger recognized; not tested"
            fissues.append({"sc": "-", "severity": "P3",
                            "issue": "hidden dialog with no recognizable trigger; open and test it by hand",
                            "selector": m["selector"]})
            reports.append(rep)
            continue
        st = d.eval(probe("modal_state.js")) or {}
        if st.get("error") or not st.get("open"):
            rep["outcome"] = "did not open"
            fissues.append({"sc": "2.4.3", "severity": "P3",
                            "issue": "trigger click did not open the dialog; confirm it opens for users", "selector": m["selector"]})
            reports.append(rep)
            d.open(url_page)
            continue
        if m.get("kind") != "nonmodal" and not st.get("focusInside"):
            fissues.append({"sc": "2.4.3", "severity": "P2",
                            "issue": "dialog opened but focus did not move inside", "selector": st.get("focusSelector") or m["selector"]})
        if m.get("kind") == "nonmodal":
            rep["outcome"] = "non-modal dialog (no aria-modal); trap and close behaviors not tested"
            fissues.append({"sc": "-", "severity": "P3",
                            "issue": "role=dialog without aria-modal; confirm whether it should behave as a modal and test trap/close by hand",
                            "selector": m["selector"]})
            rep["issues"] = len(fissues)
            issues.extend(fissues)
            reports.append(rep)
            d.open(url_page)
            continue
        walked, escaped, stop = 0, False, None
        for _ in range(st.get("tabbablesInside", 0) + 6):
            s = d.press_probe("Tab", probe("modal_focus.js")) or {}
            if s.get("error"):
                break
            if not s.get("inside"):
                # Chromium wraps modal dialog focus through one BODY stop between cycles; only a body
                # stop that immediately returns inside is tolerated. Two outside stops = escape.
                nxt = d.press_probe("Tab", probe("modal_focus.js")) or {}
                if not nxt.get("error") and nxt.get("inside") and s.get("isBody"):
                    walked += 1
                    continue
                escaped, stop = True, nxt.get("selector")
                break
            walked += 1
        if escaped:
            fissues.append({"sc": "2.4.3", "severity": "P2",
                            "issue": "Tab moved focus outside the modal (no containment; background stays reachable while the modal is up)",
                            "selector": stop})
            rep["outcome"] = f"focus escaped after {walked} stop(s) inside"
        else:
            rep["outcome"] = f"focus contained across {walked} stop(s)"
        d.eval(FOCUS_MODAL)
        closed = d.press_probe("Escape", probe("modal_state.js")) or {}
        if closed.get("error") or _closed(d, closed):
            rep["outcome"] += "; Escape closes"
        else:
            clicked = d.eval("(() => { const list = " + json.dumps(closed.get("closeMarkers") or []) +
                             "; for (const v of list) { const b = document.querySelector('[data-a11y-close=\"' + v + '\"]');"
                             " if (b && b.offsetParent !== null) { b.click(); return v; } } return false; })()")
            if clicked and _closed(d):
                fissues.append({"sc": "-", "severity": "P3",
                                "issue": "Escape does not close the modal and the close button does; keyboard-operable, but the APG modal pattern expects Escape too",
                                "selector": m["selector"]})
            else:
                fissues.append({"sc": "2.1.2", "severity": "P1",
                                "issue": "modal cannot be closed with the keyboard (Escape and close button both fail)", "selector": m["selector"]})
            rep["outcome"] += "; closed via button"
        final = d.eval(probe("modal_state.js")) or {}
        if not final.get("error") and not final.get("open") and rep["openedVia"].startswith("trigger click") and final.get("isBody"):
            fissues.append({"sc": "2.4.3", "severity": "P2",
                            "issue": "focus lost to body after close (did not return to the trigger)", "selector": m["selector"]})
        rep["issues"] = len(fissues)
        issues.extend(fissues)
        reports.append(rep)
        d.open(url_page)
    fails = [i for i in issues if i["severity"] in ("P0", "P1", "P2")]
    needs_human = sum(1 for i in issues if i["severity"] in ("P2", "P3"))
    result = {"check": "modal_walk", "pass": not fails, "needsHuman": needs_human,
              "modalsFound": total, "modals": reports, "issues": issues}
    lines = [f"modal walk: {len(reports)} dialog(s) tested, {len(fails)} finding(s), {needs_human} review item(s)"]
    if total > len(reports):
        lines.append(f"  ({total - len(reports)} more dialog pattern(s) beyond the 3-dialog cap; not tested)")
    lines += [f"  {r['selector']}: {r['outcome']}" for r in reports]
    lines += [f"  [{i['severity']}] SC {i['sc']}: {i['issue']} {i.get('selector', '')}" for i in issues]
    return result, "\n".join(lines)


def _closed(d: Driver, first_read: Dict[str, Any] | None = None, tries: int = 3) -> bool:
    """True when the modal reads closed, polling past close animations (fade-outs)."""
    if first_read is not None:
        if first_read.get("error") or not first_read.get("open"):
            return True
    for _ in range(tries):
        time.sleep(0.3)
        st = d.eval(probe("modal_state.js")) or {}
        if st.get("error") or not st.get("open"):
            return True
    return False
