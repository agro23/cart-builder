# Laptop File List — Hackathon GoFlex Sync

## From C:\Users\andyg\.claude\ → C:\Users\lara2\.claude\

```
settings.json                    # permissions (auto-allow membot, session-memory, git push)
```

## From C:\Users\andyg\.claude\projects\d--...project-you\ → same structure on laptop

```
memory/MEMORY.md                 # prompt primer (THE identity file)
memory/*.md                      # all topic files (continuity-thesis, search-architecture, etc.)
```

## From project-you repo → laptop project dir

```
.mcp.json                        # USE hackathon version (tools/agents/hackathon-mcp.json)
CLAUDE_DO_NOT_RUN_TESTS.md       # prevents test-running crashes
tools/session_mcp_server.py      # MCP wrapper for session memory REST API
tools/memory_server.py           # session memory server (in case needed locally)
tools/agents/HACKATHON-RUNBOOK.md
tools/agents/THEORY-CHEATSHEET.md
tools/agents/AUDIENCE-HANDOUT.md
tools/agents/membot-qr.png       # QR code for MCP endpoint
tools/agents/hackathon-mcp.json  # the .mcp.json for the laptop
```

## Membot repo (freshly pulled with Dennis's fixes)

```
membot/                          # entire repo — cart builder backend
```

## Sample demo documents (5 files, create or gather)

```
demo-docs/sample-report.pdf
demo-docs/meeting-notes.md
demo-docs/project-plan.docx
demo-docs/budget.xlsx
demo-docs/readme.txt
```

## Settings.json for laptop (adjusted permissions)

Copy from desktop but add membot-cloud permissions:

```json
{
  "permissions": {
    "allow": [
      "Bash(npm run build:*)",
      "Bash(gh api:*)",
      "Bash(git push:*)",
      "mcp__membot__mount_cartridge",
      "mcp__membot__get_status",
      "mcp__membot__memory_search",
      "mcp__membot__list_cartridges",
      "mcp__membot__memory_store",
      "mcp__membot__save_cartridge",
      "mcp__session-memory__session_status",
      "mcp__session-memory__session_recent",
      "mcp__session-memory__session_search",
      "mcp__session-memory__session_store"
    ]
  }
}
```

## .mcp.json for laptop (copy hackathon-mcp.json → .mcp.json)

```json
{
  "mcpServers": {
    "membot-cloud": {
      "type": "streamable-http",
      "url": "http://137.184.227.79:8000/mcp"
    },
    "session-memory": {
      "type": "stdio",
      "command": "python",
      "args": [
        "tools/session_mcp_server.py"
      ],
      "env": {
        "MEMORY_URL": "https://project-you.app/tui-memory",
        "MEMORY_API_KEY": "YOUR_SESSION_MEMORY_API_KEY"
      }
    }
  }
}
```

## NOT needed

- JSONL session transcripts (brain is on droplet)
- todos/ plans/ cache/ (fresh session)
- .git history (save space, just copy files)
- vector-benchmark-demo/ cuda/ (not demoing physics)
- heartbeat-extension/ (not demoing Heartbeat)

## AFTER hackathon — copy BACK

- C:\Users\lara2\.claude\projects\*\*.jsonl (session transcripts!)
- Any code written (the cart builder GUI)
- Any carts built during demo
- Screenshots
