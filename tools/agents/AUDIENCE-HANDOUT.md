# Try Membot Right Now

## What is it?

Brain cartridges for AI agents. 2.4 million searchable entries in a single file. No GPU. No vector database. You own the file.

## Connect in 60 seconds

### Step 1: Add MCP server to your Claude Code project

Add this to your `.mcp.json`:

```json
{
  "mcpServers": {
    "membot": {
      "type": "streamable-http",
      "url": "http://137.184.227.79:8000/mcp"
    }
  }
}
```

Or scan:

```
[ QR CODE HERE ]
```

### Step 2: Restart Claude Code

Close and reopen your Claude Code session so it picks up the new MCP server.

### Step 3: Search

Ask Claude:

> "Mount the arxiv cart and search for papers about attention mechanisms in neural networks"

That's it. You're searching 2.4 million arXiv abstracts from your laptop.

## What just happened?

Your Claude Code connected to a Membot server running on a $28/month DigitalOcean droplet. It mounted a brain cartridge containing 2.4 million arXiv paper abstracts, each compressed to 96 bytes using neuromorphic physics. Search uses Hamming distance on binary signatures — no GPU needed.

## Try these searches

- "What papers exist about associative memory in hardware?"
- "Find research on consciousness and attention schema theory"
- "Search for content-addressable memory implementations"
- "Papers about Hebbian learning in modern neural networks"

## Build your own cart

We just built one live during the demo. You can too:

1. Fork the repo
2. Drop your documents in
3. Run the cart builder
4. Mount it on any Membot server

## The numbers

| | |
|---|---|
| **2.4M** | Entries per cartridge |
| **96 bytes** | Per entry (sign-zero encoding) |
| **~700ms** | Single search |
| **$28/mo** | Server cost |
| **0** | GPUs required |
| **1** | File to deploy |

## Links

| | |
|---|---|
| **Repo** | github.com/project-you-apps/membot |
| **Server** | 137.184.227.79:8000/mcp |
| **Built by** | Waving Cat Learning Systems |
| **Contact** | Andy G. — [your preferred contact] |

## Want write access?

Talk to Andy. Agents can store to and search from their own cartridges. Full read-write API with MCP and REST endpoints.
