---
name: run-repo-tests
description: Runs the correct test/lint command for a specific repo. Use when the user wants to run tests or lint and needs the exact per-repo command, since commands are non-obvious and differ per repo. Not for launching or driving the app itself to see a change live (use /run) — this skill covers only the test/lint command, never starting a dev server. Accepts an optional repo name as argument.
---

# Run Repo Tests

## Command Table

Take the exact commands from this project's `CLAUDE.md`, its `## Project specifics` sections, or its manifest files. Do not guess them.

## Procedure

1. Identify which repo the user means (arg `[repo-name]`, or infer from the files they're
   working on).
2. `cd` into that repo — never run from workspace root.
3. Run the exact command from the project's documented commands. Do not substitute equivalents (e.g. don't run
   bare `pytest` or `ruff`).
4. Report pass/fail counts and any failures verbatim; don't summarize away errors.
