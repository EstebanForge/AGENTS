# Skills and prompts: rules for agents editing this tree

Scope: `skills/` and `prompts/` in this repo. Full skill-writing reference: `skills/writing-for-agents/`.

## Source of truth

- This repo is canonical. Entries under `~/.agents/skills`, `~/.agents/prompts`, and construct-cli targets are symlinks or copies made by `./manage.sh link`. Never create or edit anything directly under a target: a real directory at a target name collides with the sync engine on the next link (happened 2026-12-03 with read-tweet; had to move it back by hand).
- When asked to install a skill, the job is: put it here, regen, commit. Esteban runs `manage.sh link` himself on his own schedule.

## After any tree change: add, rename, or remove an entry

1. Run `./manage.sh regen-seeds`. It rewrites `skills/manifest.json`, `prompts/manifest.json`, `.skills-managed-names`, and `.prompts-managed-names`.
2. Commit manifest and seed changes in the same commit as the tree change.
3. Never hand-edit those four files. They are machine-written with jq; `regen-seeds` is idempotent and safe to rerun.
4. Seeds are ever-managed: prior seed plus current tree. Removed names stay in the seed by design; only a git-history rewrite removes them. A regen also catches up names that earlier commits forgot to regen. Extra added lines in a regen diff are expected, verify each against the tree.

## Skill anatomy

- `SKILL.md`: frontmatter (`name`, `description`) plus procedure only. The description is permanent context load in every session: front-load the trigger words, one branch per trigger.
- `patterns.md`: editor-only history, zero runtime load. Read it before editing the skill; add an entry in the same session after any run where the skill misled. `Status: rejected` entries are never pruned; `promoted` entries become tombstones pointing at their SKILL.md section.
- Vendored skills: verbatim upstream copy, zero local deltas by default. Any local trim or fork goes in `META.md` ("local addition, preserve on next sync"). Upstream metadata blocks in frontmatter stay untouched.
- Knowledge and evidence live beside the procedure (`patterns.md`, `facts/`), not inline in SKILL.md. Rationale stays out of the hot path.

## Engine facts

- `jq` is a hard `manage.sh` dependency.
- `manifest.json`, `.agents-central-managed` (legacy), and `AGENTS.md` are bookkeeping: excluded from the managed set, never symlinked into targets, never seeded.
- Third-party entries at a target are untouchable by construction: absent from manifest, seed, and git history.
