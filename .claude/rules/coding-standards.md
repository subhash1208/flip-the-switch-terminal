---
description: "Use when writing Python or FastAPI code — enforces type hints, async I/O, 3-tier architecture, and testing conventions."
paths: ["**/*.py"]
---

# Coding Standards

## Python
- 100% type hint coverage on all functions
- `async def` for ALL DB queries, LLM calls, network requests
- Specific exception handling → map to HTTPException in routers
- Never block the FastAPI event loop with sync calls
- Module-level state: immutable constants only — see Module-Level State below.

## Architecture (3-Tier)
- Routers: Validate via Pydantic, delegate to services via Depends(). ZERO business logic.
- Services: Business logic, orchestrates repos/agents
- Repositories: Data access only. Parameterized SQL. Never raw string interpolation.

## Testing
- pytest + pytest-asyncio
- Mock configuration reads in ALL tests (reads env vars that don't exist in CI)
- Co-locate tests in `app/tests/` directory

## Naming
- Files: snake_case (`order_agent.py`)
- Classes: PascalCase (`OrderAgent`)

## Error Handling
- WHEN catching exceptions in services → raise HTTPException with appropriate status code
- WHEN LLM/MCP calls fail → log error, return graceful fallback message
- NEVER leak stack traces to the client
- NEVER use bare `except Exception` without logging

## Canonical Code Patterns

### Async I/O (REQUIRED for DB / LLM / MCP)
```python
# ✅ CORRECT
async def fetch_conversation(session_id: str) -> Conversation | None:
    async with pool.acquire() as conn:
        row = await conn.fetchrow("SELECT * FROM conversations WHERE session_id = $1", session_id)
        return Conversation(**row) if row else None

# ❌ WRONG — blocks event loop
def fetch_conversation(session_id: str) -> Conversation | None:
    with pool.acquire() as conn:
        row = conn.fetchrow("SELECT * FROM conversations WHERE session_id = $1", session_id)
```

### Exception → HTTPException Mapping
```python
# service.py
async def get_user(user_id: str) -> User:
    user = await user_repo.get(user_id)
    if user is None:
        raise UserNotFoundError(user_id)  # specific service-layer exception
    return user

# router.py
@router.get("/users/{user_id}")
async def read_user(user_id: str, svc: UserService = Depends()) -> UserOut:
    try:
        return UserOut.from_domain(await svc.get_user(user_id))
    except UserNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
```

### Test with Mocked `get_config()`
```python
import pytest
from unittest.mock import patch

@pytest.fixture
def mock_config():
    with patch("my_module.get_config") as m:
        m.return_value = {"MCP_URL": "http://localhost:8080"}
        yield m

@pytest.mark.asyncio
async def test_agent_uses_config(mock_config):
    result = await MyAgent.create_and_execute(event=..., user_input="hi")
    assert result.text
    mock_config.assert_called()
```

### Type Hint Discipline
```python
# ✅ CORRECT
async def process(items: list[Item], limit: int = 10) -> dict[str, int]:
    ...

# ❌ WRONG — loose Any, missing return type
def process(items, limit=10):
    ...
```

## Simplicity First
- Prefer the smallest implementation that is complete, readable, and production-grade. Fewer lines is a tiebreaker — never an excuse to drop type hints, async I/O, error handling, or logging.
- Before writing non-trivial logic, search BOTH the local codebase (stdlib, existing dependencies) AND the web for an existing or simpler approach. "Look it up" means the web too, not just grep — verify the current library API and the idiomatic pattern against real sources, preferring the last 12–18 months. Never invent an approach from memory.
- Two modules with the same shape (get token → HTTP call → parse → validate → log) should share a base class or helper, not be copy-edited. Duplicated structure is a defect, caught at review.
- Tests should land near 1–2× production lines. Past ~2×, you are testing the test suite. Cover each behaviour once, at the lowest level that can fail.
- Reserve mutation testing for security- and correctness-critical paths, named up front. Applying it to every string literal and log level costs hours and buys nothing.
- Treat over-engineering as a defect, caught at review. Do not add an abstraction, indirection, configuration knob, or layer the current requirement does not demand: no factory with one implementation, interface with one implementor, unused config knob, or generalisation for a second case that does not exist. Solve the problem in front of you.
- Rewrite any function that needs a comment to explain WHAT it does; comments explain WHY a non-obvious decision was made. Self-evident code needs none.
- Before handing off work, re-read your diff and remove every line you can without losing a type hint, error path, log line, or test. If it can be shorter, it is not finished. Length is not thoroughness — a reviewer reading 300 lines where 80 would do will miss the bug in both.

## Documentation Discipline
- Docstrings are COMPACT by house style. One line for most functions, imperative mood. Add Args/Returns/Raises primarily when a parameter, side-effect, or failure mode is non-obvious from the signature — type hints already document types, so never restate them in prose (Google style guide and Ruff D417 agree).
- No numeric line ceiling: no style guide or linter enforces one, and Google's own canonical examples run well past five lines when Args/Returns/Raises are genuinely needed. Default to short and let content decide — brevity is a preference here, not a standard.
- Function/method docstrings: no usage tutorials, no `Example:` blocks duplicating the tests, no rationale essays, no change history, no ASCII diagrams. MODULE docstrings are exempt — a brief "Typical usage example:" block is explicit Google convention, and PEP 257 allows a CLI script docstring to run several screens.
- Prefer short, single-purpose comments that explain WHY, not WHAT. Multi-line block comments are legitimate and expected for non-obvious algorithms, source citations, `# noqa` justifications, and required legal/license headers — PEP 8 explicitly sanctions multi-paragraph block comments, so never flag these.
- Doc-to-code proportion is a HUMAN REVIEW heuristic, not a machine check: if a diff's added docstring/comment lines clearly dwarf its added code lines, cut the prose. No off-the-shelf linter measures this (`interrogate` is coverage-only).
- EXCEPTION, and it is the opposite of brevity: LLM tool docstrings are the model-facing contract. Anthropic's tool-use guidance calls for detailed descriptions — purpose, every argument, and an explicit WHEN NOT TO CALL negative scope. Write these in full; the practical ceiling is the 1024-character tool-description limit, not house brevity.
- Do not create a `.md` file to explain a change unless explicitly asked.

## Module-Level State (globals)
- ALLOWED at module level: immutable constants in UPPER_SNAKE_CASE (`str`, `int`, `tuple`, `frozenset`), prompt strings in `*_prompts.py`, `logging.getLogger(__name__)`, and type/dataclass/Pydantic definitions.
- Judge module-level state by MUTATION PATTERN, not by type. A handle created once at startup and never mutated afterwards — DB engine, asyncpg pool, `httpx.AsyncClient` — is fine at module level or on `app.state`; FastAPI's own tutorials do both. A collection WRITTEN TO during request or invocation handling (cache, registry, per-request accumulator) must NOT live at bare module scope.
- `global` rebinding is discouraged (Pylint `W0603` / Ruff `PLW0603`, both off by default) but legal. Reserve it for the one-time `lifespan`-populated singleton; never for a value mutated per request.
- WHY (failure modes, not style):
  - Tests leak into each other — module state survives the whole pytest process, so ordering silently decides outcomes. Standard fix is a fixture, `monkeypatch`, or FastAPI `dependency_overrides`.
  - Import-time reads freeze values — a bare `os.environ[...]` at module level captures whatever existed at import and ignores later refresh.
  - Concurrency — FastAPI serves requests concurrently and background OS threads may run beside the event loop; unsynchronised shared state is a data race.
  - Lifecycle leaks — state set during one agent invocation survives into the next, so one user's data can surface in another user's turn.
- USE INSTEAD, in order: pass it in as a parameter or constructor argument; FastAPI `Depends()` for request scope and `app.state` + `lifespan` for process-scoped resources; instance attributes on the owning class for per-invocation state; `contextvars.ContextVar` for ambient per-request values (note: context does not propagate into `run_in_executor`/background threads); `functools.lru_cache` with a bounded `maxsize` for genuine memoisation of pure functions.
- `@lru_cache` on a zero-argument settings/config factory is FastAPI's own documented pattern, NOT an anti-pattern — tests override it via `dependency_overrides`. It only becomes a bug when the value must reflect a live runtime refresh; then add an explicit invalidate hook rather than dropping the cache. Never apply `@lru_cache` to an `async def`.
- IF a process-scoped singleton is genuinely unavoidable it MUST have: bounded size; a lock MATCHING THE CONCURRENCY MODEL — `asyncio.Lock` when every mutator is a task on the same event loop, `threading.Lock` when any mutator is a real OS thread such as a background worker thread — never held across an `await` or I/O; an explicit reset function; that reset wired into the config-refresh path; and a test asserting reset clears it.
- A single atomic dict get/set needs no lock; any check-then-act or read-modify-write sequence needs one unconditionally, including on Python 3.13 free-threaded builds.
- NEVER hold secrets, tokens, user ids, or session data in module-level state.
