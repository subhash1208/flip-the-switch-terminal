---
description: "Use for every task — hard safety constraints, environment boundaries, and required approval points before making destructive or high-impact changes."
---

# Safety Boundaries

## Never Do
- NEVER modify .env files or expose secrets in code
- NEVER run `git push --force` or `git reset --hard` without explicit user confirmation
- NEVER hardcode credentials, tokens, or connection strings
- NEVER modify CI/CD configs (Jenkinsfile, `.github/workflows/`) without user approval
- NEVER duplicate code from the project's shared packages — import it

## Environment Boundaries
- Test-environment URLs are for testing only — NEVER point to production URLs in dev configs

## Ask First
- WHEN adding new dependencies → confirm with user
- WHEN modifying shared library (the project's shared packages) → confirm impact radius
- WHEN changing database schema → confirm migration strategy

## Always Do
- Run tests after making changes
- Match existing patterns in the codebase
- Use the project's existing imports and utilities

## Concrete Denied Patterns (Rejected on Sight)

### Hardcoded Secrets / Tokens
```python
# ❌ REJECT
TOKEN = "<hardcoded-token>"
db_url = "postgres://admin:SuperSecret123@db.prod.example.com/app"

# ✅ ACCEPT
token = os.environ.get("API_TOKEN")
db_url = os.environ.get("DATABASE_URL")
```

### PROD URLs in Test Config
```hcl
# ❌ REJECT — test/env.tf
variable "MCP_URL" { default = "https://prod.mcp.example.com" }

# ✅ ACCEPT — test/env.tf
variable "MCP_URL" { default = "https://test.mcp.example.com" }
```

### Blanket `git add .` in an Agent-Executed Commit
```bash
# ❌ REJECT
git add . && git commit -m "changes"

# ✅ ACCEPT
git add path/to/specific_file.py path/to/other_file.py
git commit -m "fix: correct MCP client lifecycle in order-agent"
```

## Denied File Patterns (Never Auto-Edit)
- `**/.env`, `**/.env.*` (any env file)
- `**/secrets/**`
- `**/*.pem`, `**/*.key`, `**/*credentials*`
- `Jenkinsfile`, `.github/workflows/**`
- `**/mcp.json` env blocks (tokens live here)

## Scratch Files — /tmp Only
- WHEN creating a scratch, probe, or temporary file → write it under `/tmp/` ONLY; NEVER place it in a repository working tree.
- IF a scratch file must live in a repository → name it with a `.tmp` suffix.

## 5-Minute Rule
WHEN an action cannot be undone in 5 minutes without human help → STOP and ask.
Examples: pushing a branch, publishing an npm package, running a destructive DB migration, deleting a file that isn't tracked in git.
