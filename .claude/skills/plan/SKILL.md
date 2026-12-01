---
name: plan
description: "Plans a task using the default session under the orchestration rules, without implementing it. Use when the user invokes /plan, or asks for a plan, a breakdown, an approach, or an investigation of how to build something. The default session does the planning and orchestration itself and routes research, code, tests, review, docs and memory only to registered project roles (researcher, implementer, tester, reviewer, scribe, memory-updater), in foreground sync. A planning-only request ends with the plan and does not auto-implement. Not for trivial one-file edits, and not for running tests or lint (use run-repo-tests)."
---

# Plan a task (default session)

There is no planner agent. The default session plans and orchestrates this task itself,
under `.claude/rules/orchestration.md`. Do not delegate planning to any agent.

## Input

Treat any text the user typed after the command as the task, and keep the user's intent intact.
If it is empty, or a required detail cannot be inferred, ask the user what to plan. Do not invent scope.

## Planning (default session)

- Run STEP 1 memory load and STEP 4 sequential thinking from the orchestrator file.
- Gather context through `researcher`, one per area in parallel. Do not read or
  conclude from the codebase directly beyond what the orchestrator file permits.
- Produce the plan: Problem Statement, Requirements (EARS), Architecture Impact, Task Breakdown
  (ordered, each step verifiable, with the tests that validate it), Risks & Questions.
- Track outcomes in the session todo list with bare kebab-case ids. Never use the reserved
  `impl-`, `doc-` or `tst-` prefixes.

## Scope

- A planning-only request ends with the plan. Do not implement, edit, or write code or config.
- Implement only when the user explicitly asks to build or change something. Then run:
  research → `implementer` → `tester` (must report `EDGE CASES: ALL COVERED`)
  → `reviewer` (once, after tester sign-off, only for a larger code change; otherwise the default session reviews it) → `memory-updater` (only if durable facts exist).
- Docs (specs, ADRs, research notes, plans to disk) go to `scribe`.
- Memory writes go only to `memory-updater`, batched into one final stage.

## Delegation

- Every `Agent` call uses `run_in_background: false`, foreground only.
- Use only the roles in the orchestrator allowlist table. No generic or built-in fallback:
  never `general-purpose`, `Explore`, `Plan`, built-in review or research agents, or plugin agents.
- If a matching project role is unavailable, stop and report the blocker. Do not substitute an agent
  and do not do the work yourself.

Relay the plan and progress back to the user without editorialising.

### From .github/skills/plan/SKILL.md

Former settings (not active):

```yaml
description: "Hands a task to the planner custom agent for structured planning and delegation before any code is written. Use when the user invokes /plan, or asks for a plan, breakdown, or approach. Not for trivial one-file edits."
```

# Plan a task via the planner agent

Delegate to the `planner` custom agent with the `task` tool and `mode: "sync"`.

Pass the text the user typed after `/plan` to the planner verbatim. If it is empty, ask what
should be planned before delegating.

Do not plan or implement the task yourself. Relay the planner's plan and progress without
editorialising.
