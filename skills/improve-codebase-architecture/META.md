# ORIGIN

source: https://github.com/mattpocock/skills/blob/main/skills/engineering/improve-codebase-architecture
upstream-category: engineering
sync-status: adapted (skill invocations use /-phrasing; report written to CWD)
last-synced: 2026-12-04
upstream-commit: 1429e4d (2026-12-04)

## Fork notes

Content-identical to upstream except:
- Skill-invocation phrasing: upstream says "Call the Skill tool with X" (Claude Code); local says "Run the `/X` skill" (pi has no Skill tool). Applied on the 2026-11-24 merge to three lines (codebase-design intro, grilling + domain-modeling combined intro, codebase-design bullet).
- Report output path (local addition, preserve on next sync): writes `./_artifacts/architecture-review-<timestamp>.html` in the current working directory instead of the OS temp directory (`SKILL.md` and `HTML-REPORT.md`).

## #1539 merge (2026-12-04)

Upstream moved the domain-modeling load into the grilling-loop intro, previously a side-effects clause. Local adopts the new structure with /-phrasing. Upstream agents/openai.yaml (Codex metadata, present since 2026-07) stays skipped per local convention.

## v1.2.0 merge (2026-08-05)

No SKILL.md change required: the #533 YAGNI scoping filter in the Explore
step ("Scope before you scan" + the named-direction / commit-history hot-spot
bullets) was already present in the local copy at the prior baseline.
