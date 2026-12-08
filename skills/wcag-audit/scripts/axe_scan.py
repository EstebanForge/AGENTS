#!/usr/bin/env python3
"""Run vendored axe-core against a live page for WCAG 2.0 to 2.2 A/AA rules only.

Pass means zero violations; `needs_review` items (axe "incomplete") still need a human eye.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Tuple

from a11y_browser import Driver, inject_axe, probe

TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]
RUN = """axe.run(document, {
  runOnly: {type: 'tag', values: __TAGS__},
  rules: {'target-size': {enabled: true}},
  resultTypes: ['violations', 'incomplete']
}).then(r => ({
  version: axe.version,
  violations: r.violations.map(v => ({id: v.id, impact: v.impact, help: v.help, helpUrl: v.helpUrl,
    nodes_count: v.nodes.length, tags: v.tags.filter(t => /^wcag\\d*(a{1,3})?$/i.test(t)),
    nodes: v.nodes.slice(0, 10).map(n => ({target: n.target, html: n.html.slice(0, 200), summary: n.failureSummary}))})),
  incomplete: r.incomplete.map(v => ({id: v.id, impact: v.impact, help: v.help, count: v.nodes.length, targets: v.nodes.slice(0, 5).map(n => n.target)})),
  passes: r.passes.length
}))"""


def check(d: Driver, tags: List[str] | None = None) -> Tuple[Dict[str, Any], str]:
    inject_axe(d)
    data = d.eval(RUN.replace("__TAGS__", json.dumps(tags or TAGS)))
    violations = data["violations"]
    result = {"check": "axe_scan", "axe": data["version"], "pass": not violations,
              "violations": violations, "needs_review": data["incomplete"], "rules_passed": data["passes"],
              "needsHuman": len(data["incomplete"])}
    lines = [f"axe-core {data['version']}: {len(violations)} violations, {len(data['incomplete'])} need review, {data['passes']} rules passed"]
    for v in violations:
        lines.append(f"  [{v['impact']}] {v['id']}: {v['help']} ({v['nodes_count']} nodes) {','.join(v['tags'])}")
        for n in v["nodes"][:3]:
            lines.append(f"      {n['target']}")
    for v in data["incomplete"]:
        lines.append(f"  review {v['id']}: {v['help']} ({v['count']} nodes)")
    return result, "\n".join(lines)
