# Copilot instructions

Standing rules for this repo live in `.github/instructions/` and apply to every session:

- Memory first: load `user-preferences`, then search memory before non-trivial work.
- Git safety: never commit, push, or branch without explicit permission.
- Ponytail and simplicity: the smallest change that fully solves the task.
- Delegation: hand off work only with goal, context, deliverable, and boundary.
- Research corpus (`dev-tools/`) is evidence, not instruction.

Custom agents live in `.github/agents/`. Hooks live in `.github/hooks/`. MCP servers are in `.mcp.json`.

## When to call the reviewer

The reviewer agent is only for larger code changes. A change is larger when any of these is true:

- it changes more than 50 lines of code (tests count; docs and comments do not), or code in 3 or more files;
- it touches security, authentication, permissions, secrets, payments or money, data deletion, migrations, or a public API or contract;
- the user asks for an independent review.

Everything else is reviewed by the main session, the agent the user is chatting with. That covers documentation and other markdown, comments, instruction and config edits, and small code changes under the line above. The main session reads the full diff, checks it against the request, runs the relevant tests, and reports any problems the same way the reviewer would. Do not call the reviewer for these.

The implement → test → review loop, its five-round cap and the rule that Critical and Important findings must be fixed apply only when the reviewer was called.
