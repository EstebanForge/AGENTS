#!/usr/bin/env python3
"""Check reflow at 320px (SC 1.4.10), text spacing clipping (SC 1.4.12), and zoom-blocking viewport meta (SC 1.4.4).

The text-spacing probe verifies the override actually applied (CSP can silently block style
injection); when it cannot, the SC 1.4.12 result becomes a review item, not a pass.
"""

from __future__ import annotations

from typing import Any, Dict, Tuple

from a11y_browser import BASE_VIEWPORT, Driver, probe

SPACING_CSS = ("(() => { const s = document.createElement('style'); s.id = '__a11y_spacing';"
               " s.textContent = '*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important}"
               " p{margin-bottom:2em!important}'; document.head.appendChild(s); return true; })()")


def check(d: Driver) -> Tuple[Dict[str, Any], str]:
    issues = []
    needs_human = 0
    meta = d.eval(probe("viewport_meta.js"))
    if meta["blocksZoom"]:
        issues.append({"sc": "1.4.4", "severity": "P1", "issue": f"viewport meta blocks zoom: {meta['content']}"})
    d.set_viewport(*BASE_VIEWPORT)
    before = {c["uid"] for c in d.eval(probe("clipping_probe.js"))}
    d.eval(SPACING_CSS)
    sample = d.eval("(() => { const el = document.querySelector('p,li,span,div') || document.body;"
                    " const cs = getComputedStyle(el);"
                    " return { lh: parseFloat(cs.lineHeight) / parseFloat(cs.fontSize), ls: cs.letterSpacing }; })()")
    applied = sample.get("lh", 0) >= 1.5 and sample.get("ls") != "normal"
    if not applied:
        needs_human += 1
        issues.append({"sc": "1.4.12", "severity": "P3", "issue": "text-spacing override did not apply (CSP style-src?); check text clipping by hand"})
    else:
        after = d.eval(probe("clipping_probe.js"))
        for c in after:
            if c["uid"] not in before:
                issues.append({"sc": "1.4.12", "severity": "P1", "issue": "text clipped after text-spacing override", "selector": c["selector"]})
        d.eval("(() => { document.getElementById('__a11y_spacing')?.remove(); return true; })()")
    d.set_viewport(320, 640)
    reflow = d.eval(probe("reflow_probe.js"))
    if reflow["overflowX"]:
        issues.append({"sc": "1.4.10", "severity": "P1", "issue": f"horizontal scroll at 320px (scrollWidth {reflow['scrollWidth']}); data tables, maps and images may be exempt, confirm by hand"})
        for o in reflow["offenders"]:
            issues.append({"sc": "1.4.10", "severity": "P3", "issue": f"extends to x={o['right']}", "selector": o["selector"]})
    d.set_viewport(*BASE_VIEWPORT)
    fails = [i for i in issues if i["severity"] != "P3"]
    result = {"check": "reflow_zoom", "pass": not fails, "needsHuman": needs_human,
              "viewport_meta": meta, "reflow": reflow, "issues": issues}
    lines = [f"reflow/zoom: {len(fails)} issues"] + [f"  [{i['severity']}] SC {i['sc']}: {i['issue']} {i.get('selector', '')}" for i in issues]
    return result, "\n".join(lines)
