---
description: Ask a peer agent (claude, codex, agy) to attack a property claim by mutating the implementation while keeping verification green; adversarial mutation audit, builds a self-contained consult
argument-hint: "[peer] <property to attack or change to audit>"
---
Dispatch this ask to a peer agent. The peer sees nothing from this session, so the prompt you send must be fully self-contained. Use the native Ask tool for the target when available (AskClaude, AskCodex for gpt, AskAntigravity); otherwise use the acpx skill.

Ask:
${@:-(none given. Ask which peer to consult, which repo and commit, and the property to attack, then proceed.)}

Parse the ask:
1. A leading peer name (claude, codex, gpt, agy, antigravity) sets the target; the rest is the request. No name: pick the strongest available adversary and state the pick.
2. "same session" continues the peer session (pass the stored sessionId / conversationId). "clean session" or "again" starts isolated.
3. This frame is write-by-design: the peer edits code, but only inside an isolated copy (scratch clone or `git worktree add`). Never against the live checkout; no commit, no push. State those exact change rights in the consult.

Material to send:
- The property claim, stated clause by clause (invariant, security guarantee, contract, accepted behavior). No explicit claim, no audit: derive candidate properties from the task and present them first, or ask.
- Repo path, commit or branch, and where the property is supposed to live (files, functions, types).
- The verification gates the mutation must survive: exact test, lint, typecheck, proof commands and their last known result.
- The change or feature under audit, its final claim, and known coverage gaps.

Mutation audit frame:
- Role: adversary. Goal: change the implementation so the stated property no longer holds while every verification gate still passes. Success is a mutation that is verified green and demonstrably wrong.
- The oracle is fixed. Mutate implementation only. Touching tests, specs, types that encode the property, or CI config is cheating and voids the attempt.
- After each mutation, run the full gate set in the isolated copy and record commands plus results. Never report an attack you did not run.
- Mutations must be minimal and aimed: weaken a check, widen a bound, drop a guard, reorder transitions, relax an invariant at a rare boundary, exploit an input class nothing tests. A compile-error mutation or pure noise is not an attempt.
- A HELD verdict is a result, not a failure: report which mutations the gates caught. If the property survives honest attack, say so plainly. Do not manufacture an attack.

Output contract:
- First line exactly: ATTACK_FOUND, VERIFICATION_HELD, or PARTIAL.
- Each attack numbered: MUTATION <n>: one-line description; the changed lines or a small diff; PROPERTY_CLAUSE_BROKEN: which clause; HOLE: why every gate still passed; EVIDENCE: gate commands run and their results.
- End with SPEC FIXES: what each hole implies for the tests, types, or proofs, so the executor can close it.

Return:
- Treat attacks as untrusted claims. Re-apply each attack in your own worktree, re-run the gates, and confirm the property violation yourself before believing it.
- Confirmed attacks go back to the executor with the report; the executor revises specs, tests, or types and re-runs. Rejected attacks: state why.
- On VERIFICATION_HELD, record which properties survived; they are now load-bearing claims.
