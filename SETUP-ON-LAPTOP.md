# Hackathon Laptop Setup

## 1. Copy this entire folder to the laptop
```
E:\hackathon-2026-03-29\ → C:\hackathon\ (or wherever)
```

## 2. Install Claude settings + memory
```
Copy claude-settings/settings.json → C:\Users\lara2\.claude\settings.json

Create directory:
C:\Users\lara2\.claude\projects\c--hackathon\memory\

Copy memory\*.md → C:\Users\lara2\.claude\projects\c--hackathon\memory\
```

## 3. Set up the project
```
Open VS Code
Open folder: C:\hackathon\
```

## 4. Install .mcp.json
```
Copy mcp.json → C:\hackathon\.mcp.json
```

Contents should be:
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
      "args": ["tools/session_mcp_server.py"],
      "env": {
        "MEMORY_URL": "https://project-you.app/tui-memory",
        "MEMORY_API_KEY": "YOUR_SESSION_MEMORY_API_KEY"
      }
    }
  }
}
```

## 5. Restart Claude Code extension in VS Code

## 6. Verify
Ask Claude: "Check membot status and session memory status"

Should see:
- Membot: connected, cartridges available
- Session memory: ready, 14800+ passages

## 7. Quick test
Ask Claude: "Mount the arxiv cart and search for attention schema theory"

## Files on this drive
```
hackathon-2026-03-29/
├── SETUP-ON-LAPTOP.md          ← you are here
├── CLAUDE_DO_NOT_RUN_TESTS.md  ← prevents test-running crashes
├── mcp.json                    ← rename to .mcp.json in project root
├── claude-settings/
│   └── settings.json           ← → C:\Users\lara2\.claude\
├── memory/                     ← → .claude/projects/.../memory/
│   ├── MEMORY.md
│   └── *.md (38 topic files)
├── tools/
│   ├── session_mcp_server.py   ← MCP wrapper for session memory
│   └── agents/
│       ├── HACKATHON-RUNBOOK.md
│       ├── THEORY-CHEATSHEET.md
│       ├── AUDIENCE-HANDOUT.md
│       ├── membot-qr.png
│       └── research-bot/SOUL.md
├── membot/                     ← full repo with Dennis's fixes
├── demo-docs/                  ← 5 sample files for the cart builder demo
│   ├── meeting-notes.md
│   ├── project-plan.md
│   ├── security-policy.md
│   ├── api-reference.md
│   └── readme.txt
└── docs/
    └── cart-builder-gui-spec.md
```
