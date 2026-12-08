#!/usr/bin/env python3
"""Contrast of every visible text node and form-control border, from computed styles (SC 1.4.3, 1.4.11).

Composites alpha over the real ancestor background stack. Colors the canvas cannot resolve
(oklch, color-mix on some engines), backgrounds behind images or gradients, and dark-scheme
pages with no author background are `review` items, not failures. Hover, focus and active
states are not forced; check them by hand or with keyboard_walk.
"""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

from a11y_browser import Driver, probe
from contrast_checker import contrast_ratio, find_passing_color


def evaluate(data: Dict[str, Any]) -> Dict[str, Any]:
    fails: List[Dict[str, Any]] = []
    review: List[Dict[str, Any]] = []
    seen = set()
    for t in data["texts"]:
        need = 3.0 if t["large"] else 4.5
        ratio = contrast_ratio(t["fg"], t["bg"])
        if ratio >= need:
            continue
        row = {"sc": "1.4.3", "selector": t["selector"], "text": t["text"], "fg": t["fg"], "bg": t["bg"], "ratio": round(ratio, 2), "required": need}
        if t["indeterminate"]:
            review.append(row)
            continue
        key = (t["fg"], t["bg"], need)
        if key in seen:
            continue
        seen.add(key)
        row["suggested_fg"] = find_passing_color(t["fg"], t["bg"], need)
        fails.append(row)
    for u in data["ui"]:
        row = {"sc": "1.4.11", "selector": u["selector"], "border": u["border"], "fill": u["fieldBg"], "parent_bg": u["parentBg"]}
        if u["indeterminate"]:
            review.append(row)
            continue
        candidates = list(u.get("edges") or ([u["border"]] if u["border"] else []))
        fill = u["fieldBg"]
        candidates += [fill] if fill else []
        best = max((contrast_ratio(c, u["parentBg"]) for c in candidates), default=1.0)
        if best < 3.0:
            fails.append({**row, "ratio": round(best, 2), "required": 3.0})
    return {"fails": fails, "review": review}


def check(d: Driver, schemes: List[str]) -> Tuple[Dict[str, Any], str]:
    per: Dict[str, Any] = {}
    lines = []
    for scheme in schemes:
        d.set_media(scheme)
        data = d.eval(probe("contrast_probe.js"))
        res = evaluate(data)
        res["text_nodes"] = data["textCount"]
        res["truncated"] = data.get("textsTruncated") or data.get("uiTruncated")
        res["unparsed"] = data.get("unparsed", 0)
        per[scheme] = res
        lines.append(f"[{scheme}] {res['text_nodes']} text nodes, {len(res['fails'])} fail, {len(res['review'])} review (image background, modern color, clipped?)")
        for f in res["fails"]:
            lines.append(f"  SC {f['sc']} {f['ratio']}:1 < {f['required']}:1  {f['selector']}  {f.get('fg', f.get('border'))} on {f.get('bg', f.get('parent_bg'))}")
        for f in res["review"]:
            lines.append(f"  review SC {f['sc']}  {f['selector']}")
        if res["truncated"]:
            lines.append("  note: element list truncated at the 1500/300 caps; run single templates for full coverage")
    d.set_media("light")
    needs_human = sum(r["unparsed"] + (1 if r["truncated"] else 0) + len(r["review"]) for r in per.values())
    result = {"check": "computed_contrast", "pass": all(not r["fails"] for r in per.values()),
              "needsHuman": needs_human, "schemes": per}
    return result, "\n".join(lines)
