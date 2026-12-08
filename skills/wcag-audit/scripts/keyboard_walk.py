#!/usr/bin/env python3
"""Walk the page with Tab and check focus order, visible focus, traps, obscured focus, skip link.

Covers SC 2.1.1, 2.1.2, 2.4.1, 2.4.3, 2.4.7, 2.4.11. The walk forces scroll-behavior:auto so each
sample lands after the browser finished scrolling; indicator detection compares the ring before and
after blur, so pre-existing shadows do not count.
"""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, Tuple

from a11y_browser import Driver, probe


def check(d: Driver, max_stops: int = 150) -> Tuple[Dict[str, Any], str]:
    static = d.eval(probe("keyboard_static.js"))
    d.eval("(() => { document.documentElement.style.scrollBehavior = 'auto';"
           " document.activeElement && document.activeElement.blur(); window.scrollTo(0, 0); return true; })()")
    stops, issues, seen = [], [], Counter()
    focus_js = probe("focus_state.js")
    for i in range(min(static["tabbableCount"] + 3, max_stops)):
        st = d.press_probe("Tab", focus_js)
        if st.get("body"):
            break
        stops.append(st)
        seen[st["uid"]] += 1
        if seen[st["uid"]] >= 3:
            issues.append({"sc": "2.1.2", "severity": "P0", "issue": "keyboard trap suspected", "selector": st["selector"]})
            break
        if not st["indicator"]:
            issues.append({"sc": "2.4.7", "severity": "P1", "issue": "no focus indicator (outline or focus-only shadow)", "selector": st["selector"]})
        if st["obscured"]:
            issues.append({"sc": "2.4.11", "severity": "P1", "issue": "focused element fully covered by other content", "selector": st["selector"]})
        elif st["partlyObscured"] and static["hasStickyOrFixed"]:
            issues.append({"sc": "2.4.11", "severity": "P3", "issue": "focused element partly covered (sticky/fixed content?)", "selector": st["selector"]})
        if not st["inView"]:
            issues.append({"sc": "2.4.7", "severity": "P1", "issue": "focused element outside viewport after Tab", "selector": st["selector"]})
    if static["tabbableCount"] and len(stops) < min(static["tabbableCount"], max_stops) - 1 and not any(i["sc"] == "2.1.2" for i in issues):
        issues.append({"sc": "2.1.1", "severity": "P2", "issue": f"Tab reached {len(stops)} of {static['tabbableCount']} tabbable elements (focus left the document or skipped content)"})
    sk = static["skipLink"]
    if not sk["firstIsAnchor"]:
        issues.append({"sc": "2.4.1", "severity": "P3", "issue": "first tab stop is not an in-page skip link (landmarks or headings may satisfy SC 2.4.1)", "selector": sk["firstSelector"]})
    elif not sk["targetExists"]:
        issues.append({"sc": "2.4.1", "severity": "P1", "issue": f"skip link target {sk['href']} not found"})
    for sel in static["positiveTabindex"]:
        issues.append({"sc": "2.4.3", "severity": "P2", "issue": "tabindex > 0 breaks natural focus order", "selector": sel})
    for sel in static["notFocusable"]:
        issues.append({"sc": "2.1.1", "severity": "P1", "issue": "interactive role/onclick without tabindex (not keyboard reachable)", "selector": sel})
    if static["outlineRemovedInCss"]:
        issues.append({"sc": "2.4.7", "severity": "P3", "issue": "stylesheet has :focus rule with outline none/0; confirm a replacement indicator exists"})
    if static["hasStickyOrFixed"] and static["scrollPaddingTop"] in ("auto", "0px"):
        issues.append({"sc": "2.4.11", "severity": "P3", "issue": "sticky/fixed element present but html scroll-padding-top unset"})
    fails = [i for i in issues if i["severity"] in ("P0", "P1", "P2")]
    result = {"check": "keyboard_walk", "pass": not fails, "tabbable": static["tabbableCount"],
              "stops": [{k: s[k] for k in ("uid", "selector", "name", "indicator")} for s in stops], "issues": issues}
    lines = [f"keyboard walk: {len(stops)} stops of {static['tabbableCount']} tabbable, {len(issues)} issues"]
    lines += [f"  [{i['severity']}] SC {i['sc']}: {i['issue']} {i.get('selector', '')}" for i in issues]
    return result, "\n".join(lines)
