---
name: remember
description: "Consolidates the current session's durable facts into the persistent memory knowledge graph via the memory-updater custom agent. Use when the user invokes /remember, says 'remember this', or asks to persist decisions, findings, root causes or conventions so they survive a context reset. memory-updater is the sole writer of the graph and owns the ontology, dedup and search-before-write rules. Not for writing documentation files (use scribe) and not for reading memory back."
argument-hint: "[specific facts to persist]"
disable-model-invocation: true
---

# Persist session facts via memory-updater

Delegate to the `memory-updater` custom agent using the `Agent` tool with `run_in_background: false`.

Pass it a concise summary of this session: repo(s) touched, files changed, decisions made,
bugs found and their root causes, findings, and any plan produced. If the user typed specific
facts after the command, include those explicitly as the priority items to persist.

**Do not write to the knowledge graph yourself.** `memory-updater` owns the fixed
10-entity / 8-relation ontology, dedup, and the search-before-write rule. Surface candidate
facts; let it decide what to keep.

Filter before you surface: only pass along facts that would change a future decision or
action — when in doubt, leave it out.

Long-form content does **not** go on the graph. Investigation transcripts, audit reports,
config dumps and research notes exceed the 200-char observation cap — route those to
`scribe` under `docs/research/<topic>/`, and let the graph store only a
≤200-char fact plus the absolute path to that file.

### From .github/skills/remember/SKILL.md

Former settings (not active):

```yaml
description: "Saves a durable fact to the knowledge graph by delegating to the memory-updater agent. Use when the user invokes /remember or asks to store a fact, decision, or root cause."
```

# Save a fact via the memory-updater agent

Delegate to the `memory-updater` custom agent with the `task` tool and `mode: "sync"`. Pass the
text the user typed after `/remember` verbatim as "What to save".

The memory-updater decides whether the fact is durable. If it is not, it skips it and says why.
Do not write to the knowledge graph yourself.

### From .claude/commands/remember.md

Delegate to the `memory-updater` agent to consolidate the following into the project's knowledge graph.

**What to save:** $ARGUMENTS

**Instructions for memory-updater:**
1. Use `sequentialthinking` to decide if this is a durable fact worth storing (would a future session pay to rediscover it?).
2. Search the graph first with `search_nodes` using a SHORT keyword — never a long phrase.
3. If the entity already exists, use `add_observations`. If it's new, `create_entities` and wire it to the repo hub.
4. Follow the fixed ontology (Repo, Component, Feature, BugPattern, Investigation, Decision, Process, Config, Rule, Agent).
5. Keep each observation atomic and under 250 characters, prefixed with today's date.
6. If this fact is not durable (one-off status, something the code already says), skip it and say why.
