#!/usr/bin/env python3
"""Submit each form with empty required fields and check error handling (SC 3.3.1, 3.3.3, 4.1.3).

Submission mutates state on the target site, so it only runs with submit=True (audit.py
--submit-forms; refused together with --session). Forms that are still valid after clearing
(prefilled or preselected) are not submitted. Forms whose action points outside the host
allowlist are skipped. Native constraint validation (UA bubble, not DOM text) counts as error
identification; suggestion quality stays manual, so every form with errors adds one review item.
Programmatically unassociated error text is a 1.3.1 review item, not a 3.3.1 failure.
"""

from __future__ import annotations

import re
import time
from typing import Any, Dict, List, Tuple
from urllib.parse import urlparse

from a11y_browser import BrowserError, Driver, probe, validate_url


def _s(x: Any, n: int = 80) -> str:
    """Untrusted page text for reports: collapse whitespace, defuse backticks, cap length."""
    if x is None:
        return ""
    return re.sub(r"\s+", " ", str(x)).replace("`", "'")[:n]


def check(d: Driver, submit: bool = False, extra_hosts: List[str] | None = None) -> Tuple[Dict[str, Any], str]:
    scan = d.eval(probe("form_scan.js")) or {}
    forms = scan.get("forms") or []
    total = scan.get("formsTotal", len(forms))
    issues: List[Dict[str, str]] = []
    if not forms:
        result = {"check": "form_submit", "pass": True, "needsHuman": 0, "formsFound": total, "issues": []}
        return result, "form submit: no forms with required fields found"
    if not submit:
        result = {"check": "form_submit", "pass": True, "needsHuman": 1, "skipped": True,
                  "formsFound": total,
                  "forms": [{"name": _s(f.get("name")), "selector": _s(f.get("selector")), "required": f.get("requiredCount", 0)} for f in forms],
                  "issues": [{"sc": "-", "severity": "P3", "issue": "form error handling not tested (submission mutates state); pass --submit-forms to test",
                              "selector": _s(forms[0].get("selector"))}]}
        lines = [f"form submit: {total} form(s) with required fields found (not submitted)"]
        lines += [f"  {f.get('name') or f.get('selector')} ({f.get('requiredCount')} required)" for f in forms]
        if total > len(forms):
            lines.append(f"  ({total - len(forms)} more candidate form(s) beyond the 3-form cap; not listed)")
        return result, "\n".join(lines)

    url_page = d.eval("location.href")
    forms_report = []
    for i in range(len(forms)):
        # re-scan before every form: opening the page between forms resets the markers
        scan = d.eval(probe("form_scan.js")) or {}
        if i >= len(scan.get("forms") or []):
            break
        f = scan["forms"][i]
        fsel = _s(f.get("selector"))
        rep: Dict[str, Any] = {"name": _s(f.get("name")) or fsel, "selector": fsel,
                               "required": f.get("requiredCount", 0), "outcome": "", "issues": 0}
        fissues: List[Dict[str, str]] = []

        # submission safety: never click through to a host outside the allowlist
        action = f.get("action") or ""
        try:
            if urlparse(action).hostname and urlparse(url_page).hostname != urlparse(action).hostname:
                validate_url(action, extra_hosts)
        except BrowserError:
            rep["outcome"] = "skipped: form action targets a host outside the allowlist"
            fissues.append({"sc": "-", "severity": "P3",
                            "issue": "form action targets a host outside the allowlist; form skipped and not submitted; test its error handling by hand",
                            "selector": fsel})
            _finish(rep, fissues, issues, forms_report)
            d.open(url_page)
            continue

        live_before = sorted([r.get("text", "") for r in scan.get("liveRegions", [])] + list(scan.get("alertTexts", [])))
        focus_before = scan.get("focusSelector")
        try:
            d.eval(f"window.__a11yFormMarker = {f['marker']!r}")
            act = d.eval(probe("form_submit_action.js")) or {}
        except BrowserError:
            act = {"submitted": True}

        if act.get("skipped"):
            rep["outcome"] = _s(act.get("skipped"), 120)
            fissues.append({"sc": "-", "severity": "P3",
                            "issue": "could not produce an invalid state safely (form valid after clearing); test required-field errors by hand",
                            "selector": fsel})
        elif act.get("error"):
            rep["outcome"] = f"not submitted: {_s(act.get('error'), 100)}"
            fissues.append({"sc": "3.3.1", "severity": "P3",
                            "issue": "form has required fields but no enabled submit button to test with", "selector": fsel})
        else:
            navigated = _wait_outcome(d, url_page)
            state = None
            if navigated:
                # a new document has no markers; form_errors falls back to a page-wide read
                time.sleep(0.8)
                try:
                    state = _read_state(d)
                except BrowserError:
                    state = None
            else:
                state = _try_state(d)
                if state is not None and not state.get("fields") and not state.get("errorTextNodes") and state.get("valid"):
                    late = _try_state(d, wait=0.7)
                    if late is not None and (late.get("fields") or late.get("errorTextNodes")):
                        state = late
            if state is None:
                rep["outcome"] = "submitted; result page has no readable form state"
                fissues.append({"sc": "3.3.1", "severity": "P3",
                                "issue": "submit navigated and the result page has no readable error state; check error handling by hand",
                                "selector": fsel})
            elif state.get("markerLost"):
                rep["outcome"] = "submitted and navigated; result page read page-wide"
                _classify(rep, fissues, state, navigated=True)
            else:
                _classify(rep, fissues, state, navigated=False)
                if state.get("fields") or state.get("errorTextNodes"):
                    live_after = sorted(list(state.get("liveTexts") or []) + list(state.get("alertTexts") or []))
                    alerts_now = state.get("alertTexts") or []
                    focus_moved = state.get("focusSelector") not in (None, focus_before)
                    if live_after != live_before:
                        rep["announced"] = "status region changed after submit"
                    elif alerts_now:
                        rep["announced"] = "alert region appeared"
                    elif focus_moved:
                        rep["announced"] = "focus moved to error"
                    else:
                        fissues.append({"sc": "4.1.3", "severity": "P2",
                                        "issue": "errors appeared but no status region changed and focus did not move; screen readers get no announcement",
                                        "selector": fsel})
        rep["issues"] = len(fissues)
        issues.extend(fissues)
        forms_report.append(rep)
        d.open(url_page)

    fails = [i for i in issues if i["severity"] in ("P0", "P1", "P2")]
    needs_human = sum(1 for i in issues if i["severity"] in ("P2", "P3"))
    result = {"check": "form_submit", "pass": not fails, "needsHuman": needs_human,
              "formsFound": total, "forms": forms_report, "issues": issues}
    lines = [f"form submit: {len(forms_report)} form(s) submitted, {len(fails)} finding(s), {needs_human} review item(s)"]
    lines += [f"  {r['name']}: {r['outcome']}" for r in forms_report]
    lines += [f"  [{i['severity']}] SC {i['sc']}: {i['issue']} {i.get('selector', '')}" for i in issues]
    return result, "\n".join(lines)


def _finish(rep: Dict[str, Any], fissues: List[Dict[str, str]], issues: List[Dict[str, str]], forms_report: List[Dict[str, Any]]) -> None:
    rep["issues"] = len(fissues)
    issues.extend(fissues)
    forms_report.append(rep)


def _wait_outcome(d: Driver, url_page: str, seconds: float = 3.6) -> bool:
    """Poll location.href until it changes (navigation) or the window closes. Never raises."""
    polls = max(2, int(seconds / 0.4))
    for _ in range(polls):
        time.sleep(0.4)
        try:
            if d.eval("location.href") != url_page:
                return True
        except BrowserError:
            return True
    return False


def _try_state(d: Driver, wait: float = 0.0) -> Dict[str, Any] | None:
    if wait:
        time.sleep(wait)
    try:
        return _read_state(d)
    except BrowserError:
        return None


def _classify(rep: Dict[str, Any], fissues: List[Dict[str, str]], state: Dict[str, Any], navigated: bool) -> None:
    fields = state.get("fields") or []
    error_nodes = state.get("errorTextNodes") or []
    valid = state.get("valid")
    if not fields and not error_nodes and valid:
        if navigated:
            rep["outcome"] = "accepted the empty submit (navigated, no error state on the result page)"
            fissues.append({"sc": "3.3.1", "severity": "P3",
                            "issue": "empty submit navigated with no error state; the server may accept missing required fields, confirm by hand",
                            "selector": rep["selector"]})
        else:
            rep["outcome"] = "no error shown and page unchanged; JS may have swallowed the submit"
            fissues.append({"sc": "3.3.1", "severity": "P1",
                            "issue": "invalid submit produced no errors anywhere (silent accept or dead handler)",
                            "selector": rep["selector"]})
        return
    if valid is False and not fields and not error_nodes:
        rep["outcome"] = "submit blocked with no persistent error in the DOM"
        fissues.append({"sc": "3.3.1", "severity": "P2",
                        "issue": "invalid submit shows no persistent error text (native bubble or swallowed handler); confirm an error is actually shown and named",
                        "selector": rep["selector"]})
        return
    untied = [fl for fl in fields if not fl.get("described")]
    for fl in untied:
        fissues.append({"sc": "1.3.1", "severity": "P3",
                        "issue": "field marked aria-invalid but no aria-describedby error text found; screen readers may not hear the message with the field",
                        "selector": _s(fl.get("selector"))})
    if fields and not untied:
        rep["outcome"] = f"{len(fields)} invalid fields, all errors tied via aria-describedby"
    elif fields:
        rep["outcome"] = f"{len(fields)} invalid fields, {len(untied)} without tied error text"
    if error_nodes and not fields:
        rep["outcome"] = rep["outcome"] or "error text found, no aria-invalid markers"
        fissues.append({"sc": "1.3.1", "severity": "P3",
                        "issue": "visible error text present but no field carries aria-invalid; errors are not programmatically associated",
                        "selector": _s(error_nodes[0].get("selector"))})
    if fields:
        rep["fieldErrors"] = [_s(fl.get("described") or fl.get("validationMessage") or "(no text)", 100) for fl in fields]
        fissues.append({"sc": "3.3.3", "severity": "P3",
                        "issue": "error text found; confirm each message names the problem and how to fix it (suggestion quality is manual)",
                        "selector": rep["selector"]})


def _read_state(d: Driver) -> Dict[str, Any]:
    return d.eval(probe("form_errors.js")) or {}
