#!/usr/bin/env python3
"""Crawl a URL list, snapshot each page's structure, and diff.

Per page: lang, title, h1, landmarks, heading outline, nav link set (order included), and help
mechanisms (mailto, tel, contact, chat). Missing lang or title are findings. Cross-page diffs
are review items only: missing help mechanisms map to SC 3.2.6, structural and navigation drift
are unlabeled signals for 3.2.3/1.3.1 and need a strict majority baseline. Diffing needs at
least three loaded pages; with fewer, only the per-page checks run. The sitemap fetch obeys the
same host allowlist as page loads (one index level is followed; reads capped at 5 MB).
"""

from __future__ import annotations

import re
import urllib.request
from collections import Counter
from html import unescape
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

from a11y_browser import BrowserError, Driver, probe, validate_url

WAIT = "(() => new Promise((r) => setTimeout(r, 350)))()"
ASSET_EXT = (".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".pdf", ".zip", ".mp4", ".mp3")
READ_CAP = 5 * 1024 * 1024
LOC_RE = re.compile(r"<loc>(.*?)</loc>", re.S)


def _fetch_text(url: str, extra_hosts: List[str]) -> str:
    """Fetch with allowlist, same-host redirect check, and a read cap. Raises BrowserError."""
    validate_url(url, extra_hosts)
    if url.startswith("file://"):
        p = Path(url[7:])
        if p.stat().st_size > READ_CAP:
            raise BrowserError(f"sitemap larger than {READ_CAP // (1024 * 1024)} MB: {url}")
        return p.read_text(encoding="utf-8", errors="replace")
    req = urllib.request.Request(url, headers={"User-Agent": "a11y-audit-crawl"})
    with urllib.request.urlopen(req, timeout=15) as r:
        final_host = urlparse(r.geturl()).hostname
        if final_host and final_host != urlparse(url).hostname:
            raise BrowserError(f"sitemap fetch redirected off-host to {final_host}")
        data = r.read(READ_CAP + 1)
        if len(data) > READ_CAP:
            raise BrowserError(f"sitemap larger than {READ_CAP // (1024 * 1024)} MB: {url}")
        return data.decode("utf-8", errors="replace")


def _locs(text: str) -> List[str]:
    try:
        return [unescape(m).strip() for m in LOC_RE.findall(text)]
    except Exception:
        return []


def _is_sitemap(u: str) -> bool:
    return urlparse(u).path.lower().rstrip("/").endswith((".xml", ".xsl")) or "sitemap" in urlparse(u).path.lower()


def _sitemap_urls(sitemap: str, max_pages: int, extra_hosts: List[str]) -> List[str]:
    host = urlparse(sitemap).hostname
    seen: set[str] = set()
    out: List[str] = []
    level = [sitemap]
    for _ in range(2):  # one index level
        nxt: List[str] = []
        for u in level:
            try:
                locs = _locs(_fetch_text(u, extra_hosts))
            except BrowserError:
                continue
            for loc in locs:
                if loc in seen:
                    continue
                seen.add(loc)
                try:
                    p = urlparse(loc)
                except ValueError:
                    continue
                if host and p.hostname != host:
                    continue
                if _is_sitemap(loc):
                    nxt.append(loc)
                elif not p.path.lower().endswith(ASSET_EXT):
                    out.append(loc)
                    if len(out) >= max_pages:
                        return out
        if not nxt:
            break
        level = nxt[:16]
    return out


def check(d: Driver, urls: Optional[str] = None, sitemap: Optional[str] = None,
          max_pages: int = 8, extra_hosts: Optional[List[str]] = None) -> Tuple[Dict[str, Any], str]:
    extra_hosts = extra_hosts or []
    targets: List[str] = []
    sitemap_note = ""
    if urls:
        targets = [u.strip() for u in urls.split(",") if u.strip()]
    if sitemap:
        try:
            found = _sitemap_urls(sitemap, max_pages, extra_hosts)
        except (BrowserError, OSError) as exc:
            found = []
            sitemap_note = f"sitemap fetch failed: {str(exc)[:100]}"
        targets.extend(found)
    seen: set[str] = set()
    clean: List[str] = []
    issues: List[Dict[str, str]] = []
    for u in targets:
        if u in seen:
            continue
        seen.add(u)
        try:
            clean.append(validate_url(u, extra_hosts))
        except BrowserError as exc:
            issues.append({"sc": "-", "severity": "P2", "issue": f"URL not crawled: {str(exc)[:120]}", "selector": u})
    ordered = clean[:max_pages]
    if not ordered:
        detail = sitemap_note or ("no URLs given (--urls or --sitemap)" if not (urls or sitemap)
                                  else "the URL list was empty after filtering")
        issues.append({"sc": "-", "severity": "P3", "issue": f"crawl diff not run: {detail}; pass --urls or --sitemap",
                       "selector": "-"})
        result = {"check": "crawl_diff", "pass": True, "needsHuman": 1, "pages": [], "issues": issues}
        return result, "crawl diff: nothing crawled (" + detail + ")"

    pages: List[Dict[str, Any]] = []
    for u in ordered:
        try:
            d.open(u)
            d.eval(WAIT)
            snap = d.eval(probe("crawl_snapshot.js")) or {}
            final = d.eval("location.href") or u
            if urlparse(final).hostname != urlparse(u).hostname:
                raise BrowserError(f"page redirected off-host to {urlparse(final).hostname}")
        except BrowserError as exc:
            issues.append({"sc": "-", "severity": "P2", "issue": f"page failed to load: {str(exc)[:120]}", "selector": u})
            continue
        snap["url"] = u
        pages.append(snap)
        if not snap.get("lang"):
            issues.append({"sc": "3.1.1", "severity": "P2", "issue": "no lang attribute on <html>", "selector": u})
        if not snap.get("title"):
            issues.append({"sc": "2.4.2", "severity": "P2", "issue": "empty <title>", "selector": u})
        if snap.get("h1") == 0:
            issues.append({"sc": "-", "severity": "P3", "issue": "no h1 on the page (best practice signal)", "selector": u})
        if not snap.get("landmarks", {}).get("main"):
            issues.append({"sc": "-", "severity": "P3", "issue": "no main landmark (best practice signal)", "selector": u})

    if len(pages) >= 3:
        loaded = len(pages)
        sig = lambda p: (tuple(sorted(k for k, v in p.get("landmarks", {}).items() if v)), tuple(p.get("headingLevels", [])[:12]))
        sigs = [(p, sig(p)) for p in pages]
        groups = Counter(s for _, s in sigs)
        (majority, majority_count) = groups.most_common(1)[0]
        if majority_count <= loaded / 2:
            issues.append({"sc": "-", "severity": "P3",
                           "issue": f"no structural majority across {loaded} pages; templates differ too much to flag drift", "selector": "-"})
        else:
            for p, s in sigs:
                if s != majority:
                    issues.append({"sc": "-", "severity": "P3",
                                   "issue": f"structural drift: heading outline or landmarks differ from {majority_count} of {loaded} pages (signal for 3.2.3/1.3.1)",
                                   "selector": p["url"]})
        help_sets = [(p, tuple(sorted(k for k, v in p.get("help", {}).items() if v))) for p in pages]
        help_groups = Counter(h for _, h in help_sets)
        help_majority, help_count = help_groups.most_common(1)[0]
        if help_count > loaded / 2 and len(help_majority) > 0:
            for p, hs in help_sets:
                missing = [m for m in help_majority if m not in hs]
                if missing:
                    issues.append({"sc": "3.2.6", "severity": "P3",
                                   "issue": f"help mechanism(s) missing that {help_count} other page(s) have: {', '.join(missing)}; relative order is also part of SC 3.2.6, confirm placement by hand",
                                   "selector": p["url"]})
        navs = [(p, tuple(p.get("navLinks") or [])) for p in pages]
        nav_groups = Counter(n for _, n in navs if n)
        if nav_groups:
            nav_majority, nav_count = nav_groups.most_common(1)[0]
            if nav_count > loaded / 2:
                for p, ns in navs:
                    if not ns:
                        continue
                    if ns == nav_majority:
                        continue
                    have, want = set(ns), set(nav_majority)
                    dropped = [l for l in nav_majority if l not in have]
                    added = [l for l in ns if l not in want]
                    if ns[:-1] == nav_majority[:-1] and len(ns) == len(nav_majority):
                        issues.append({"sc": "3.2.6", "severity": "P3",
                                       "issue": "same nav links, different order; SC 3.2.6 wants repeating mechanisms in the same relative order",
                                       "selector": p["url"]})
                    elif len(dropped) >= 2 or len(added) >= 2 or len(dropped) + len(added) >= 3:
                        issues.append({"sc": "-", "severity": "P3",
                                       "issue": f"navigation drift vs {nav_count} of {loaded} pages: missing {', '.join(dropped[:3]) or '-'}; extra {', '.join(added[:3]) or '-'} (signal for 3.2.3)",
                                       "selector": p["url"]})
    else:
        issues.append({"sc": "-", "severity": "P3", "issue": f"only {len(pages)} page(s) loaded; diff needs 3 or more"})

    fails = [i for i in issues if i["severity"] in ("P0", "P1", "P2")]
    needs_human = sum(1 for i in issues if i["severity"] == "P3")
    result = {"check": "crawl_diff", "pass": not fails, "needsHuman": needs_human,
              "requested": len(ordered), "pages": pages, "issues": issues}
    lines = [f"crawl diff: {len(pages)} of {len(ordered)} requested page(s) snapshotted, {len(fails)} finding(s), {needs_human} review item(s)"]
    lines += [f"  [{i['severity']}] SC {i['sc']}: {i['issue']} {i.get('selector', '')}" for i in issues]
    return result, "\n".join(lines)
