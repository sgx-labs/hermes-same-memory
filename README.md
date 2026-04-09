# SAME Memory for Hermes Agent

**Local-first agent memory you can trust.** A [Hermes Agent](https://github.com/NousResearch/hermes-agent) memory provider plugin that wraps [SAME](https://github.com/sgx-labs/statelessagent) — a persistent knowledge vault with provenance tracking, trust state, and memory invalidation.

## Why SAME

Most agent memory systems are storage layers. SAME tracks **where memories came from, when they were last verified, and whether they've been superseded**. When your agent recalls a fact, you can trace it to the session that wrote it, see its confidence score, and know if it's been invalidated by a newer decision.

- **Provenance**: Every note records who wrote it, when, and from what session
- **Trust state**: Confidence scoring with content-type half-lives (decisions never decay, handoffs decay in 30 days)
- **Invalidation**: Contradictions are tracked, not silently overwritten
- **Local-first**: No cloud, no API keys, no telemetry — your knowledge stays on your machine
- **Cross-agent**: One vault works across Hermes, Claude Code, Cursor, and any MCP client

## Install

**Prerequisites:**
1. [SAME binary](https://statelessagent.com) — `brew install sgx-labs/tap/same` (or see [other install methods](https://statelessagent.com))
2. An initialized vault: `same init`
3. Hermes Agent v0.7.0+

**Clone the plugin into Hermes:**

```bash
git clone https://github.com/sgx-labs/hermes-same-memory \
  ~/.hermes/plugins/memory/same
```

**Activate it:**

```bash
hermes memory setup            # interactive wizard
# or
hermes config set memory.provider same
export SAME_VAULT_PATH=/path/to/your/vault
```

## Configuration

| Variable | Default | Purpose |
|----------|---------|---------|
| `SAME_VAULT_PATH` | _(required)_ | Path to your initialized SAME vault |
| `SAME_BINARY` | `same` | Path to the `same` binary if not on PATH |
| `SAME_AGENT` | `hermes` | Attribution name for vault writes |

Or use `~/.hermes/same/config.json`:

```json
{
  "vault_path": "/path/to/vault",
  "binary": "same",
  "agent": "hermes"
}
```

## What it does

**Lifecycle hooks (automatic):**
- `prefetch` — searches your vault before every turn and injects ranked context
- `on_session_end` — generates structured handoff notes (what was requested, done, pending)
- `on_pre_compress` — persists context to vault before compression discards it
- `on_memory_write` — mirrors built-in `MEMORY.md` / `USER.md` writes to the vault
- `on_turn_start` — auto-restarts the MCP subprocess if it died between turns

**Agent tools:**
| Tool | Description |
|------|-------------|
| `same_search` | Semantic search with trust state metadata |
| `same_save_note` | Save markdown notes with provenance tracking |
| `same_save_decision` | Structured decision logging with attribution |
| `same_get_note` | Read full note content by path |
| `same_health` | Vault health and index status |

## Vault setup tip

Before your first index, add a `.sameignore` to your vault root. Without it, framework docs and `node_modules` will dominate search results and your project knowledge gets buried.

Templates for common project types (Hermes, Python, Node, monorepo) are available at:
https://github.com/sgx-labs/statelessagent/tree/main/templates/sameignore

## Architecture

The plugin starts `same mcp` as a persistent subprocess and communicates via JSON-RPC 2.0 over stdio. One process per session, no repeated startup cost. If the subprocess dies between turns, it auto-restarts.

**Zero new pip dependencies** — the plugin uses only Python stdlib. The `same` binary handles all the heavy lifting (SQLite storage, embeddings, search) and is installed separately.

## Security

- **Secret redaction** in prefetch output (API keys, tokens, JWTs)
- **Prompt injection filtering** — notes matching instruction patterns are excluded from auto-recall
- **Minimal subprocess env** — only `PATH`, `HOME`, `TMPDIR`, `LANG`, `OLLAMA_URL` passed to `same mcp`
- **Path traversal blocked** at the SAME binary level

## Links

- **SAME**: https://github.com/sgx-labs/statelessagent
- **Documentation**: https://statelessagent.com
- **Issues**: https://github.com/sgx-labs/hermes-same-memory/issues
- **License**: MIT (this plugin) / BUSL-1.1 (SAME binary)
