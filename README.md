# SAME Memory for Hermes Agent

**Local-first agent memory you can trust.**

A [Hermes Agent](https://github.com/NousResearch/hermes-agent) memory provider plugin powered by [SAME](https://github.com/sgx-labs/statelessagent) — a persistent knowledge vault with provenance tracking, trust state, and content-aware decay.

---

## Why SAME

When your agent recalls a fact, you can trace it back to the session that wrote it, see how confident the system is in it, and know if it's been superseded by a newer decision.

- **Provenance** — every note records who wrote it, when, and from what session
- **Trust state** — `validated`, `unknown`, `stale`, `contradicted`. Stale notes get a 25% confidence penalty, contradicted notes get 60% off
- **Content-aware decay** — decisions never decay, research lasts 90 days, handoffs decay in 30, notes in 60. Half-life is exponential
- **Local-first** — no cloud, no API keys, no telemetry. SQLite + local embeddings via Ollama
- **Cross-agent** — one vault works across Hermes, Claude Code, Cursor, and any MCP client

## Install

**Prerequisites:**

1. **SAME binary** — `brew install sgx-labs/tap/same` (or [other install methods](https://statelessagent.com))
2. **Initialized vault** — `same init`
3. **Hermes Agent v0.7.0+**

**Clone the plugin:**

```bash
git clone https://github.com/sgx-labs/hermes-same-memory \
  ~/.hermes/plugins/memory/same
```

**Activate:**

```bash
hermes memory setup            # interactive wizard
# or
hermes config set memory.provider same
export SAME_VAULT_PATH=/path/to/your/vault
```

That's it. The plugin starts working on the next session.

## Configuration

| Variable | Default | Purpose |
|----------|---------|---------|
| `SAME_VAULT_PATH` | _(required)_ | Path to your initialized SAME vault |
| `SAME_BINARY` | `same` | Path to the `same` binary if not on PATH |
| `SAME_AGENT` | `hermes` | Attribution name written to provenance |

Or use `~/.hermes/same/config.json`:

```json
{
  "vault_path": "/path/to/vault",
  "binary": "same",
  "agent": "hermes"
}
```

## How it works

```
┌─────────────┐    prefetch     ┌──────────────┐    JSON-RPC     ┌──────────┐
│   Hermes    │────────────────▶│   plugin     │────────────────▶│ same mcp │
│   Agent     │◀────context─────│              │◀────results─────│          │
└─────────────┘                 └──────────────┘                 └──────────┘
                                                                       │
                                                                       ▼
                                                                  ┌─────────┐
                                                                  │  vault  │
                                                                  └─────────┘
```

The plugin starts `same mcp` as a persistent subprocess and communicates over stdio. One process per session, no repeated startup cost. If the subprocess dies between turns, it auto-restarts.

**Lifecycle hooks (automatic):**

| Hook | What it does |
|------|--------------|
| `prefetch` | Searches vault before every turn, injects ranked context with trust metadata |
| `on_session_end` | Generates structured handoff notes (requested, done, pending) |
| `on_pre_compress` | Persists context to vault before compression discards it |
| `on_memory_write` | Mirrors `MEMORY.md` / `USER.md` writes to the vault |
| `on_turn_start` | Auto-restarts the MCP subprocess if it died |

**Agent tools:**

| Tool | Description |
|------|-------------|
| `same_search` | Semantic search with trust state metadata |
| `same_save_note` | Save markdown notes with provenance tracking |
| `same_save_decision` | Structured decision logging with attribution |
| `same_get_note` | Read full note content by path |
| `same_health` | Vault health and index status |

## Vault setup tip

Add a `.sameignore` to your vault root before your first index. Without it, framework docs and `node_modules` will dominate search results.

Templates for common project types are at:
https://github.com/sgx-labs/statelessagent/tree/main/templates/sameignore

## Security

- **Secret redaction** in prefetch output (API keys, tokens, JWTs)
- **Prompt injection filtering** — notes matching instruction patterns are excluded from auto-recall
- **Minimal subprocess env** — only `PATH`, `HOME`, `TMPDIR`, `LANG`, `OLLAMA_URL` passed to `same mcp`
- **Path traversal blocked** at the SAME binary level

## Dependencies

**Zero new pip dependencies.** The plugin uses only Python stdlib. The `same` binary handles SQLite storage, embeddings, and search — installed separately via Homebrew, npm, or curl.

## Links

- **SAME**: https://github.com/sgx-labs/statelessagent
- **Documentation**: https://statelessagent.com
- **Issues**: https://github.com/sgx-labs/hermes-same-memory/issues

## License

MIT (this plugin) · BUSL-1.1 (SAME binary)
