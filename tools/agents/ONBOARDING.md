# Agent Onboarding Guide — Membot + OpenClaw

How to create a new agent with persistent memory via Membot.

## Prerequisites

- OpenClaw installed and gateway running (`openclaw gateway start`)
- Membot server accessible (read-only on port 8000, writable on port 8040)
- Session memory server accessible (port 8140 for TUI agents)
- Python 3.11+ in WSL for scanner/monitor tools

## Step 1: Create the Agent Directory

```bash
mkdir -p tools/agents/YOUR-AGENT-NAME/
```

## Step 2: Write the SOUL.md

Every agent needs a SOUL.md — its persistent instructions. This file tells the agent:
- What it does (mission)
- What tools it has (Membot endpoints, Membraine, etc.)
- How to behave (workflow, priorities, constraints)
- Where its memory lives (session memory endpoint, API key)

See `tools/agents/research-bot/SOUL.md` for a complete example.

Key sections:
- **Mission**: One paragraph, clear and specific
- **Tools table**: What MCP servers it can access
- **Workflow**: Step-by-step process (check existing → fetch new → store → synthesize)
- **Sources**: Prioritized list of where to look
- **Behavior**: Guardrails and preferences
- **Connection Info**: Endpoints, API keys, auth headers

## Step 3: Register with the TUI Scanner

The TUI scanner automatically captures all agent exchanges and pushes them
to session memory. No per-agent setup needed — it watches ALL agents in
`~/.openclaw/agents/*/sessions/`.

Your agent's exchanges will be tagged with the agent name from the directory
structure (e.g., `TUI-research-bot`).

## Step 4: Give It Access to Membot

### Read-only access (search existing carts)
No setup needed. The read-only Membot on port 8000 requires no auth.
Any agent can search the arXiv, wiki, and other knowledge carts.

### Write access (store findings to its own cart)
The writable Membot on port 8040 requires an API key:
```
Auth: Bearer YOUR_MEMBOT_WRITE_KEY
```

To store findings:
1. Mount a cart (or create one by storing to an existing cart and saving with a new name)
2. Use `memory_store` to add entries
3. Use `save_cartridge` to persist to disk

### Session memory access (episodic memory)
Each agent can store to and search from session memory:
```
Endpoint: https://project-you.app/tui-memory/
Auth: Bearer YOUR_SESSION_MEMORY_API_KEY
Store: POST /store?text=CONTENT&tags=TAG1,TAG2
Search: GET /search?q=QUERY&top_k=5
```

## Step 5: Launch the Agent

### Via OpenClaw TUI
```bash
openclaw tui  # then use the agent's SOUL.md as context
```

### Via OpenClaw agent dispatch (future)
```bash
openclaw agent start research-bot --soul tools/agents/research-bot/SOUL.md
```

## Step 6: Monitor and Export

### Live monitor
```bash
python3 tools/tui_monitor.py --all
```

### Export session to markdown
```bash
python3 tools/tui_monitor.py --export
```

## Architecture

```
┌─────────────────────────────────────────────┐
│                  Agent (TUI)                 │
│                  SOUL.md                     │
├──────────┬──────────┬───────────┬───────────┤
│ membot   │ membot   │ session   │ membraine │
│ (read)   │ (write)  │ memory    │ (web)     │
│ :8000    │ :8040    │ :8140     │ :8300     │
├──────────┴──────────┴───────────┴───────────┤
│              Droplet (DO)                    │
│  arXiv 2.4M │ wiki 2.4M │ agent carts      │
└─────────────────────────────────────────────┘
        ▲                          ▲
        │                          │
   TUI Scanner              TUI Monitor
   (auto-capture)           (clean display)
```

## Creating Additional Agents

1. Copy `tools/agents/research-bot/` as a template
2. Modify the SOUL.md for the new agent's mission
3. Launch via TUI with the new SOUL.md
4. The scanner automatically captures the new agent's exchanges

## Future: Self-Registration (Planned)

Eventually agents will self-register via `POST /api/register`:
- Agent provides a name and requested access level
- Server creates a cart, generates a unique API key
- Returns connection info
- Agent starts recording automatically

See `docs/RFC/agent-onboarding-spec.md` for the full design.

## Existing Agents

| Agent | Mission | SOUL.md |
|-------|---------|---------|
| research-bot | AI/ML research, competitive intel | `tools/agents/research-bot/SOUL.md` |

## Tips

- **Check before you fetch**: Always search existing carts before going to the web
- **Tag everything**: Future-you (on any model) will thank you
- **Store incrementally**: Don't wait until the end to save findings
- **Be honest about sources**: Never fabricate citations
- **Respect rate limits**: Back off on 429s, note what you couldn't access
