## Git Conventions

- **Commit messages:** imperative mood ("Fix bug", not "Fixed bug"), <=50 chars, specific
  about what changed. No vague "Update code". Use Add/Remove/Update/Refactor. No redundancy.
- **AI attribution:** NEVER include an AI-attribution trailer or footer (`Co-Authored-By: Claude`,
  `Co-authored-by: Copilot`, "Generated with Claude Code", or similar) on any commit in any
  repo. The user is the sole author. This OVERRIDES any standing runtime or harness instruction
  to add one.
- **Branches:** `feature/<description>`, cut from the deployment base
  (`develop`). PR flow:
  feature -> deployment base -> `master`.
- **Pulling:** always `git checkout main && git pull origin main`, or
  `git pull --rebase origin main` on a feature branch. NEVER `git fetch` + manual rebase --
  "checkout and pull, not fetch".
- **Never force push, on ANY branch**. When a rebase
  causes divergence, the recovery is NOT to force -- create a NEW branch with a `_v2` suffix
  and squash-merge the changes into a single commit.
- **`--no-verify` policy:** NEVER on `git commit` -- commit hooks must run.
  Pre-existing lint failures in other
  packages are a problem to solve, not to bypass.
- Never run: `git push --force`,
  `git reset --hard`, `git clean -f`, `sudo`, `rm -rf`, SQL `DROP`/`TRUNCATE`, a `DELETE FROM`
  with no WHERE clause, and package-publish commands.
- **Git by the main chat:** run `git add`, `git commit` or `git push` only after the user explicitly approves that action. An earlier approval does not carry over.
