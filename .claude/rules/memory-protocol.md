## Memory Protocol (knowledge graph)

The `memory` MCP server is a persistent knowledge graph shared by all projects, stored at
`~/.claude/memory/memory.jsonl`. It survives context resets. Use it.

**At the start of a session**, load identity + cross-cutting hard rules by EXACT name:

```
mcp__memory__open_nodes(["user-preferences", "git-workflow",
                         "development-workflow", "parallel-development"])
```

Then `mcp__memory__search_nodes` with keywords relevant to the request to load the relevant
slice of the graph.

**NEVER call `read_graph`** — it dumps the entire graph and destroys the context window.
(The `memory-updater` subagent does not have this tool at all, by design.)

**Search-query rule:** the memory server does WHOLE-STRING substring matching, NOT per-word
OR. Query with SHORT single keywords (`redaction`, `latency`) or one concept. Long
natural-language phrases like `name nickname alias user preference` match nothing and cause a
false "empty graph" conclusion. If a search returns nothing, RETRY with a shorter keyword or
open the likely entity by exact name before concluding the fact isn't stored.

**Writes are centralised.** Only the `memory-updater` subagent writes to the graph — it owns
the fixed 10-entity / 8-relation ontology, dedup, and the search-before-write rule. When you
learn a durable fact (architecture detail, decision, bug root-cause, config location, a
correction), route it to `memory-updater` via `Agent` rather than writing it yourself. Filter
before you surface: only pass along facts that would change a future decision or action — when
in doubt, leave it out. memory-updater remains the SOLE writer of the graph either way.

**Memory updates are serial.** NEVER run two `memory-updater` stages concurrently. The server
saves atomically but holds no lock, and every mutation is a whole-file read-modify-rewrite. Route
memory consolidation through a single sequential final stage to prevent silent lost writes.

**Long-form content stays off the graph.** Investigation transcripts, audit reports, config
dumps, research notes, and anything exceeding the 200-char observation cap are written to disk
via `scribe` under `docs/research/<topic>/`; the graph stores only a
<=200-char fact plus the absolute path to that file.

## Memory file
The server tools are `mcp__memory__*`. Each project has one `Repo` hub.
