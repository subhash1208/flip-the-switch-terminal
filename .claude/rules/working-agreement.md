## Build / Test / Lint — per repo

Test counts are deliberately NOT recorded in this file — they go stale silently and nothing
detects the drift. If you need a baseline (e.g. to report "tests went from X to Y"), MEASURE
it yourself on the current checkout before you change anything. Never quote a count from
documentation. Any pass/fail count written down in any doc in this workspace is unverified
until re-measured.

## Working Agreement

1. **Read before you write.** Read the complete file before editing it, to avoid adding
   redundant code or duplicating something that already exists.
2. **Plan before you implement.** No new feature without analysis of the existing system first.
3. **Ask before significant change.** Do not implement new code or modify existing code
   without permission, backed by a reason and an analysis. This covers: new dependencies,
   changes to the project's shared packages, database schema changes, and anything
   spanning multiple agents.
4. **Every change must enhance, not degrade, architectural integrity.**
5. **Code is written for production, not just development.**
6. **Answer first.** Lead with the answer, then the reasoning. No preamble, no filler, no
   sycophancy. Be direct and brutally honest — if something is wrong, say so.
7. **Launch subagents in the FOREGROUND, and do no hands-on work while one is running.**
   Always pass `run_in_background: false` on every `Agent` call. Never use `run_in_background: true` unless the
   user explicitly asks for detached/background execution. A synchronous call BLOCKS, so the
   user sees the agent working and the orchestrator is
   structurally unable to issue any tool call until it returns. Self-restraint is only the
   fallback, and it has already failed. Multiple foreground agents in a SINGLE message still
   run CONCURRENTLY, so blocking costs no parallelism. Reserve background launches for work the
   user explicitly wants detached. While an agent is in flight the rule is broader than "don't
   touch that agent's output": don't read, test, lint, edit, verify, register, or draw
   conclusions from ANY file yourself until the `<task-notification>` for that exact task ID
   arrives. A file appearing on disk is NOT the signal — agents write incrementally, so a
   half-written file looks complete (correct size, valid-looking tail) while being
   syntactically broken. "It's only a read" is NOT an exception — a read draws conclusions from
   half-finished state just as surely as an edit does. Never read an agent's `.output` file: it
   is the full JSONL transcript and will flood the context window — the notification's
   `<result>` IS the report. If something needs doing mid-flight, delegate it to another
   subagent rather than doing it yourself. Parallel delegation is fine on DISJOINT file sets,
   each gated on its own notification — but if the pending work would touch files the running
   agent is reading or writing, delegating doesn't remove the race, it only changes who causes
   it; in that case, wait. Never report or imply a delegated task is finished before its
   notification lands — if work is pending, say "still running," never predict or fabricate the
   result.
8. **Delegate the work; don't do it yourself.** This binds only the top-level orchestrating
   agent responding directly to the user. implementer,
   reviewer, tester, scribe, researcher,
   memory-updater are exempt even when the user invokes them
   directly because implementation, review, research, and document writing are their jobs.
   The orchestrator must not write or edit code, run tests (except the relevant tests of a change it reviews itself), linters, builds, or formatters,
   or review larger code changes (it reviews other changes itself; see **When to call the reviewer** in `.claude/rules/orchestration.md`); route code to the implementer, tests to tester, review of larger code changes to the reviewer, documents to the
   scribe, investigation to the researcher, and graph writes to the memory updater.
   A shell tool does not loosen this: running a test "just to check something quickly" is a
   violation, not a shortcut. Use the implementer's handoff packet or the reviewer's report;
   rerunning verification wastes a turn and can contradict the packet of record.
   The orchestrator may perform read-only inspection—listing, reading, searching, and parsing
   config files to establish facts. For the git commands it may run itself and full detail on the delegation boundary,
   see ABSOLUTE NON-NEGOTIABLE RULES, BASH GRANT — SCOPE AND FENCE, and the EROSION RULE in
   `.claude/rules/orchestration.md`.
9. **Bound the loop; keep agent runs short.**
   GREEN means zero Critical and zero Important findings **on production code**
   — test-coverage gaps are listed as follow-ups, not re-loop triggers, because there is always
   one more test to write. Keep subagent prompts under ~400 words and do not carry a growing
   do-not-regress list between rounds; the test suite is the regression check. Target under 15
   minutes per subagent run — a task needing 90 minutes is scoped wrong, so split it or narrow it.
   **Deliver in completable increments.** Split delegated work so each step is independently
   complete and verifiable. If the network drops or the session dies mid-run, every finished
   piece must remain usable on its own — never batch work into one long run whose partial output
   is worthless. Prefer several short agent runs that each land a finished piece over one long
   run that lands everything or nothing.
### Standard Structure
```
src/
├── common/       # shared utilities, configs
├── middleware/   # cross-cutting concerns
├── services/     # business logic layer
├── routers/      # API endpoints
├── models/       # data structures
└── agents/       # AI/ML components
```

### Quality Gates (before merge)
- Pylint/flake8 clean
- Tests ≥ 80% coverage
- All public functions documented
- No hardcoded secrets
- No obvious performance bottlenecks
- Follows established architectural patterns

### The "Would I Deploy This?" Test
Before approving any change: Is it production-ready? Would I trust it with customer data?
Can another engineer maintain it? Is the architecture sound? Are there security risks?
