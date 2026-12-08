#!/usr/bin/env python3
"""Run all deterministic browser checks against one URL and print a combined verdict.

Exit 0 all pass, 1 any fail, 2 tooling error. Checks that crash do not stop the others; a crashed
check sets the exit code to 2. State (viewport, color scheme) resets to the baseline between checks.
The verdict says PASS only when nothing needs human review; otherwise PASS WITH GAPS.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import axe_scan
import computed_contrast
import crawl_diff
import form_submit
import keyboard_walk
import modal_walk
import reflow_zoom
import target_size
from a11y_browser import BASE_VIEWPORT, BrowserError, detect_backend, make_driver, validate_url


def build_checks(args):
    return {
        "axe": axe_scan.check,
        "keyboard": keyboard_walk.check,
        "target-size": target_size.check,
        "reflow": reflow_zoom.check,
        "contrast": lambda d: computed_contrast.check(d, ["light", "dark"]),
        "form-submit": lambda d: form_submit.check(d, submit=args.submit_forms, extra_hosts=args.extra_hosts),
        "modal-walk": modal_walk.check,
        "crawl-diff": lambda d: crawl_diff.check(d, urls=args.urls, sitemap=args.sitemap,
                                                 max_pages=args.max_pages, extra_hosts=args.extra_hosts),
    }


def reset_state(d) -> None:
    d.set_viewport(*BASE_VIEWPORT)
    d.set_media("light")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--url", help="page to audit (not needed for a crawl-only run)")
    ap.add_argument("--backend", choices=["auto", "agent-browser", "playwright"], default=None)
    ap.add_argument("--only", help=f"comma-separated subset of: {','.join(build_checks(argparse.Namespace(submit_forms=False, urls=None, sitemap=None, max_pages=0, extra_hosts=None)))}")
    ap.add_argument("--out", help="write combined JSON here")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--session", help="reuse this agent-browser session (log in first; the human owns credentials)")
    ap.add_argument("--allow-host", help="comma-separated extra hosts or *.suffix entries allowed besides staging/local")
    ap.add_argument("--submit-forms", action="store_true", help="actually submit forms (mutates state on the target; staging junk possible)")
    ap.add_argument("--urls", help="crawl diff: comma-separated URLs")
    ap.add_argument("--sitemap", help="crawl diff: sitemap.xml URL")
    ap.add_argument("--max-pages", type=int, default=8, help="crawl diff: page cap (default 8)")
    args = ap.parse_args()
    args.extra_hosts = [h.strip() for h in args.allow_host.split(",")] if args.allow_host else []
    if args.submit_forms and args.session:
        print("error: --submit-forms with --session would submit and overwrite the logged-in user's real data; use an unauthenticated run", file=sys.stderr)
        return 2
    CHECKS = build_checks(args)
    names = args.only.split(",") if args.only else list(CHECKS)
    unknown = [n for n in names if n not in CHECKS]
    if unknown:
        print(f"error: unknown checks {unknown}", file=sys.stderr)
        return 2
    if not args.url and set(names) != {"crawl-diff"}:
        print("error: --url is required unless the run is crawl-only (--only crawl-diff)", file=sys.stderr)
        return 2
    report = {"url": args.url, "backend": None, "checks": {}}
    try:
        if args.url:
            validate_url(args.url, args.extra_hosts)
        with make_driver(args.backend, args.session) as d:
            report["backend"] = d.name
            reset_state(d)
            for name in names:
                try:
                    if args.url and name != "crawl-diff":
                        d.open(args.url)
                    result, human = CHECKS[name](d)
                    report["checks"][name] = result
                    if not args.json:
                        # page-supplied strings (names, selectors) go under this fence: defuse ``` in them
                        print(f"== {name} (untrusted page data)\n```\n{human.replace('`' * 3, "'''")}\n```")
                except Exception as exc:
                    report["checks"][name] = {"check": name, "pass": False, "error": str(exc)}
                    print(f"== {name}\n  error: {exc}", file=sys.stderr)
                finally:
                    reset_state(d)
    except BrowserError as exc:
        print(f"error: {exc} (detected backend: {detect_backend()})", file=sys.stderr)
        return 2
    errored = any("error" in c for c in report["checks"].values())
    gaps = sum(c.get("needsHuman", 0) for c in report["checks"].values())
    report["pass"] = all(c.get("pass") for c in report["checks"].values())
    report["needsHuman"] = gaps
    text = json.dumps(report, indent=2)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    if args.json:
        print(text)
    else:
        verdict = "FAIL" if not report["pass"] else ("PASS WITH GAPS (manual review items exist)" if gaps else "PASS (automated checks pass; see coverage matrix for what stays manual)")
        print("\nVERDICT: " + verdict)
    return 2 if errored else (0 if report["pass"] else 1)


if __name__ == "__main__":
    raise SystemExit(main())
