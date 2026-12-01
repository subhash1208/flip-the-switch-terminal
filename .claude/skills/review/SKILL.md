---
name: review
description: "Runs a thorough bug-hunt code review of the current uncommitted changes via the reviewer custom agent, which returns VERDICT GREEN or RED with findings ranked by severity. Use when the user invokes /review, asks for a code review, asks to check changes for bugs, or wants an audit before committing or opening a PR. Read-only - reports findings without modifying code. Not for running tests or lint (use run-repo-tests) and not for planning new work (use plan)."
argument-hint: "[files, branch, or area to review]"
disable-model-invocation: true
---

# Bug-hunt review via reviewer

## 1. Collect the changes

Scope to whatever the user typed after the command (files, a branch, or an area) if given;
otherwise review all uncommitted changes. Always disable the pager:

```bash
cd <repo> && git --no-pager status && git --no-pager diff
```

## 2. Delegate

Delegate to the `reviewer` custom agent using the `Agent` tool with `run_in_background: false`, passing
this brief plus the collected diff:

> You are performing a thorough code review to identify potential bugs. Find all potential bugs
> and code improvements in the changes below. Focus on:
> 1. Logic errors and incorrect behavior
> 2. Edge cases that aren't handled
> 3. Null/undefined reference issues
> 4. Race conditions or concurrency issues
> 5. Security vulnerabilities
> 6. Improper resource management or resource leaks
> 7. API contract violations
> 8. Incorrect caching behavior — cache staleness, cache-key bugs, incorrect invalidation,
>    ineffective caching
> 9. Violations of existing code patterns or conventions
>
> Rules:
> - Explore in parallel for efficiency. Do not over-explore.
> - Report pre-existing bugs you find too — general code quality matters.
> - Do NOT report speculative or low-confidence issues. Every conclusion must rest on a
>   complete understanding of the code.
> - If given a specific commit, note that it may not be checked out and local state may differ.
> - End with `VERDICT: GREEN` (zero Critical, zero Important) or `VERDICT: RED` plus findings
>   ranked by severity.

## 3. Report

Relay the reviewer's findings verbatim. If the verdict is RED, ask whether to spawn
`implementer` to fix them.

### From .github/skills/review/SKILL.md

Former settings (not active):

```yaml
description: "Runs a bug-hunt review of the current uncommitted changes via the reviewer custom agent, which returns VERDICT GREEN or RED with findings ranked by severity. Use when the user invokes /review or asks for a code review. Read-only."
```

# Bug-hunt review via the reviewer agent

1. Collect the changes: `git --no-pager status` and `git --no-pager diff`. Scope them to any
   files or area the user named after `/review`.
2. Delegate to the `reviewer` custom agent with the `task` tool and `mode: "sync"`. Pass the
   diff and ask for logic errors, edge cases, security issues, resource leaks, and violations of
   existing conventions. Tell it to report only confident findings and to end with `VERDICT: GREEN`
   or `VERDICT: RED`.
3. Relay the findings verbatim. If the verdict is RED, ask whether to hand them to the
   `implementer` agent.
