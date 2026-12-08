#!/usr/bin/env python3
"""Measure pointer target size (SC 2.5.8, 24 CSS px minimum) with spacing, inline, label-union,
enlarged-hit-area and unmodified-UA-control exceptions. Native checkbox/radio/select controls are
exempt unless the author restyled them (appearance != none)."""

from __future__ import annotations

from typing import Any, Dict, Tuple

from a11y_browser import Driver, probe


def check(d: Driver) -> Tuple[Dict[str, Any], str]:
    data = d.eval(probe("target_size.js"))
    fails = data["failures"]
    result = {"check": "target_size", "sc": "2.5.8", "pass": not fails, **data}
    lines = [f"target size: {data['checked']} targets, {data['undersized']} under 24px, {len(fails)} fail the exceptions"]
    lines += [f"  {f['size'][0]}x{f['size'][1]}  {f['selector']}" for f in fails]
    return result, "\n".join(lines)
