# Hackathon Runbook — Agent with Persistent Memory

Print this. Follow it step by step. Each section is one thing to do.

---

## BEFORE THE HACKATHON (Thursday night)

### Verify everything works
```bash
# Test droplet is up
curl -s http://137.184.227.79:8000/mcp -X POST \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}'
# Should see: protocolVersion, serverInfo

# Test session memory
curl -s -H "Authorization: Bearer YOUR_SESSION_MEMORY_API_KEY" \
  https://project-you.app/tui-memory/status
# Should see: ready: true
```

### Pack the laptop bag
- Laptop charger
- Phone (for hotspot backup)
- This runbook (printed or on phone)
- Business cards if you have them

---

## AT THE HACKATHON

### Step 1: Set up (5 min)
```bash
# Open VS Code or terminal
# Make sure you have internet access
# Verify droplet responds
ssh root@137.184.227.79 "echo 'droplet alive'"
```

### Step 2: Create the agent project (5 min)

Create a new Claude Code project (or OpenClaw agent) with this CLAUDE.md:

```markdown
# Research Agent with Persistent Memory

This agent has access to 2.4 million arXiv papers and 2.4 million
Wikipedia articles via brain cartridges on a remote Membot server.

## MCP Servers
- membot-cloud: Searchable brain carts (arXiv + wiki, 4.8M entries)
- session-memory: Persistent episodic memory across sessions

## Workflow
1. When given a topic, search the brain carts FIRST
2. If results are insufficient, fetch from the web
3. Store important findings to session memory
4. Synthesize and report with citations
```

### Step 3: Wire up MCP (5 min)

Add to `.mcp.json` in the project:
```json
{
  "mcpServers": {
    "membot-cloud": {
      "type": "streamable-http",
      "url": "http://137.184.227.79:8000/mcp"
    },
    "session-memory": {
      "type": "streamable-http",
      "url": "http://137.184.227.79:8140/mcp"
    }
  }
}
```

**NOTE:** If using Claude Code in VS Code, restart the extension after adding MCP config.

### Step 4: First research task (10 min)

Ask the agent:
> "Search the arXiv brain cart for papers about attention schema theory in neural networks. What does the research say about AI self-models?"

Watch it:
- Mount the arXiv cart (2.4M papers)
- Search via Hamming distance
- Return relevant papers with URLs
- Synthesize findings

**This is the demo moment.** 2.4 million papers searched in seconds on a $28/mo server. No GPU. No vector database subscription. One file.

### Step 5: Store and recall (5 min)

Ask it to store its findings:
> "Store your key findings about attention schema theory to session memory."

Then start a NEW session (close and reopen Claude Code, or create new agent).

Ask the new session:
> "What do we know about attention schema theory? Check session memory."

**Second demo moment.** The agent remembers across sessions. No context window tricks. Persistent memory.

### Step 6: The model swap (if using OpenClaw) (5 min)

If you brought the TUI setup:
1. Run the agent on Sonnet, do some research, store findings
2. Switch the model to a different LLM
3. Ask it what it was working on
4. It picks up where it left off from the brain cart

**Third demo moment.** Identity persists across substrate changes.

### Step 7: Show the numbers (2 min)

Pull up during presentation:
- 4.8 million entries searchable
- $28/mo server cost
- 377 MB RAM for 2.4M paper index
- 96 bytes per pattern (SimHash)
- Zero LLM calls in the memory pipeline
- Cross-modal A/V association (cosine 0.9998)

**The tagline:** "The only AI memory system that doesn't need AI to run."

---

## IF THINGS GO WRONG

### Droplet unreachable
- Check: `ping 137.184.227.79`
- SSH in: `ssh root@137.184.227.79`
- Restart services: `sudo systemctl restart membot && sudo systemctl restart tui-session-memory`

### MCP session errors
- Restart VS Code / Claude Code extension
- Or restart the gateway: `openclaw gateway stop && openclaw gateway start`

### Cart won't mount
- Check what's available: use `list_cartridges` tool
- Mount arxiv: `mount_cartridge("arxiv_2400k_index")`
- Mount wiki: `mount_cartridge("wiki_2400k_brain_index")`

### Search is slow (>15s)
- Normal for 2.4M Hamming search on CPU
- Mention it's brute-force, fixable with FAISS binary index
- "The physics is the innovation, not the search speed"

### Rate limited on web fetch
- Use the brain carts instead — that's the point
- "Our agent doesn't need the internet. It has 2.4 million papers in its pocket."

---

## PRESENTATION TALKING POINTS

### The 30-second pitch
"We built portable brain cartridges for AI agents. 2.4 million papers in a file smaller than a movie. Search it in seconds. No GPU, no cloud database, no LLM calls. The agent remembers across sessions, across devices, even across different AI models. And the memory substrate uses neuromorphic physics — the same kind of attractor dynamics that biological brains use."

### If asked "how is this different from RAG?"
"RAG finds what you search for. Our brain carts find what you didn't know to search for. The physics creates associations — show it a picture, it recalls the sound. That's not retrieval. That's memory."

### If asked "how is this different from Pinecone/Mem0/etc?"
"Three things: First, it's LLM-free — no language model in the memory pipeline. Second, it's portable — a file you own, not an API you rent. Third, the neuromorphic physics layer creates genuine associations that embedding similarity can't surface."

### If asked about the science
"We've validated at 2.4 million patterns with perfect recall. Cross-modal association works — CLIP image + CLAP audio, cosine 0.9998. The underlying physics is Hebbian learning on a 16-million-neuron lattice. We have a provisional patent to file and papers in progress."

---

## DROPLET CHEAT SHEET

```
IP: 137.184.227.79
SSH: ssh root@137.184.227.79

Membot read-only:  port 8000 (no auth)
Membot writable:   port 8040 (Bearer YOUR_MEMBOT_WRITE_KEY)
Session memory:    port 8100 (Claude Code sessions)
TUI memory:        port 8140 (TUI/agent sessions)

Restart all:
  sudo systemctl restart membot
  sudo systemctl restart membot-writable
  sudo systemctl restart session-memory
  sudo systemctl restart tui-session-memory
```

---

**Remember: the demo is the agent USING the memory, not you explaining how memory works. Let it search, let it find things, let it remember. That's the show.**
