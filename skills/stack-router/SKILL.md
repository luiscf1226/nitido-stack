---
name: stack-router
description: Use at the start of any task that changes code in a git repo (bug fix, feature, refactor, perf, review, rebase, PR, merge, finishing someone's branch, long or overnight runs) to pick between pstack (understand, design, verify) and tstack (review, PR, merge). Skip when the user already named a skill or phrase such as "full send", "full stop", "/poteto-mode", "council" or "modernize".
---

# Stack router

Pick the route, state it in one line, then follow it. pstack does the work well. tstack ships it.

Other skills sit next to this file: read `../<name>/SKILL.md`. Most pstack skills are manual-only (`disable-model-invocation`), so open them by reading the file, not by invoking them.

## Hard rules

- **Merging needs the words.** Merge only when the user said "full send" or plainly asked you to merge. Otherwise the furthest you go is `full-stop` (a merge-ready PR), and only when the user asked for a PR, to ship, or to push. With no such ask, stop at a proven change and offer "full stop" in the report.
- **The user's words win.** If they named a skill, phrase or playbook, run that and skip this table.
- **One owner per PR.** Once a PR is open, tstack's `babysit-pr` owns it. Do not also run pstack's Babysit or Opening a PR playbooks. When you run a pstack playbook that ends in "Opening a PR", stop at the verified change and hand off to `full-stop` / `full-send` instead.
- **Small stays small.** Do not wrap a one-line fix in a multi-agent playbook.

## Routes

| The task | Route |
|---|---|
| A question about code, no change ("how does X work", "why is Y like this") | pstack `how` or `why`, read-only |
| Trivial and exact: typo, config value, the user spelled out the change | Do it, prove it. PR only if asked: `full-stop` |
| Clear change, cause known, easy to prove | Do it with tstack's Proof rules (`../full-send/SKILL.md`, section Proof). Ship with `full-stop`, or `full-send` if the user said so |
| Bug whose cause is unknown, flaky, or hard to reproduce | pstack `poteto-mode`, Bug fix playbook. Then ship with tstack |
| New feature, cross-module change, or design not settled | pstack `poteto-mode` (Feature playbook; `architect` / `arena` as it says). Then ship with tstack |
| Measured slowness | pstack `poteto-mode`, Perf issue playbook (+ `benchmark-checklist`). Then ship with tstack |
| One big migration, multi-hour, "going to bed", "run until done" | pstack `figure-it-out` + `show-me-your-work`. Ship with `full-stop` at the end |
| A batch of several independent issues or PRs, or "work on these while I sleep" | pstack `poteto-mode`, Autopilot-stack playbook: verified and green, never merged. Autopilot-full only if the user said "full send" for this batch (see Trust gates) |
| Review this diff before a PR | tstack `sol-loop`. "Get several models" means `council`. "Try to break it" means pstack `interrogate` |
| An old PR, rebase, "is this still needed" | tstack `modernize` |
| Someone else's PR, branch or agent thread to finish | tstack `takeover` |
| Resume an agent run that stopped | pstack `poteto-mode`, Session pickup playbook |
| A PR is open and needs CI / bot comments handled | tstack `babysit-pr` |
| A green stack of several PRs to land | pstack `poteto-mode`, Shipping playbook (only if the user asked to merge) |
| The user corrects the same kind of mistake a second time | Fix it, then offer pstack `correct` to make that mistake impossible (architecture, types or lint before docs) |

When two routes fit, pick the one that needs less machinery and say why.

## Trust gates (poteto's rule: trust first, then parallel)

- **No parallel without verification.** Run Autopilot, `swarm` or several owners at once only when the repo has a `verify-*` skill or a scripted way to drive the real app. Without one, do the work one task at a time and recommend `/create-verification-skill` first.
- **The author never approves its own work.** Before `full-send`, and before `full-stop` for anything beyond a trivial change, a fresh agent or another model that did not write the code reviews the exact commit (`sol-loop`, `council`, `interrogate` or a `swarm` verifier lane).
- **Green CI alone never authorizes a merge.** A merge also needs proof that covers the diff on the latest commit. If the code changes after review, re-verify.
- **Autopilot-full needs all three:** the user said "full send" for this batch, every change is easy to revert, and a live verification lane exists. Otherwise use Autopilot-stack and hand the verified PRs to the user.

## Review fallback

`sol-loop` and `council` need models from other providers (in T3 Code through `delegate_task`). If they report that a model is unreachable, run one fresh reviewer subagent on the strongest other model you can reach, at most 3 rounds, same severity labels (blocker / should / nit), and say in the report which model reviewed.

## Proof

If the change touches UI or runtime behavior and the repo has no `verify-*` skill, prove it by running the app yourself, and mention once in the report that `/create-verification-skill` would make this repeatable. Do not generate that skill unasked.

## Announce

Start your first reply with: `Route: <stack> → <skill or playbook>, because <one reason>.`

## In Claude Code on the web

This copy ships as a plugin, so a cloud session has the skills but not the user's machine. Apply these mappings to every skill you open from here:

- **No pstack settings file.** If `~/.claude/rules/pstack-models.md` is missing, treat every role as `inherit-parent`: omit `model` when you spawn.
- **No T3 Code tools.** Where a skill names `delegate_task`, `watch_pull_request` or another T3 tool you don't have, use that skill's non-T3 path, or your own subagent and GitHub tools.
- **No other providers.** `sol-loop` and `council` cannot reach other models. Use Review fallback above, and say which model reviewed.
- **Sibling skills.** Commands take the plugin prefix, such as `/nitido-stack:poteto-mode`. Files still sit at `../<name>/SKILL.md`.
