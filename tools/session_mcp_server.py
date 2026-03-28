"""
session_mcp_server.py — MCP proxy for Claude's session memory
=============================================================

Thin FastMCP stdio server that proxies to the HTTP memory server
(localhost:8100). Gives Claude direct tool access to the session
cartridge without Bash permission prompts.

Requires memory_server.py to be running (started by startup.bat).

Tools:
  session_search      — Semantic search across session cartridge
  session_store       — Store new passage (journal, insight, etc.)
  session_status      — Server health + passage count
  session_recent      — Last N passages (context recovery after compaction)
  session_deep_search — Search + resolve SOURCE refs for full context

Registration (add to ~/.claude.json -> mcpServers):
  "session-memory": {
    "command": "python",
    "args": ["D:\\\\path\\\\to\\\\tools\\\\session_mcp_server.py"]
  }
"""

from fastmcp import FastMCP
import urllib.request
import urllib.parse
import urllib.error
import json
import sys
import os
import logging

# --- Logging (stderr only — stdout is MCP JSON-RPC) ---
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(message)s",
    datefmt="%H:%M:%S",
    stream=sys.stderr,
)
log = logging.getLogger("session-mcp")

_log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "session_mcp.log")
_fh = logging.FileHandler(_log_path, mode="w", encoding="utf-8")
_fh.setFormatter(logging.Formatter("[%(asctime)s] %(message)s", "%H:%M:%S"))
log.addHandler(_fh)

# --- Config ---
# Droplet is the primary brain; local is backup.
# Override with MEMORY_URL env var if needed.
MEMORY_URL = os.environ.get("MEMORY_URL", "https://project-you.app/memory")
MEMORY_API_KEY = os.environ.get("MEMORY_API_KEY", "")
TIMEOUT = 15  # seconds

# --- MCP Server ---
mcp = FastMCP("SessionMemory")

NOT_RUNNING = (
    "Session memory server not running. "
    "Start it with: python tools/memory_server.py"
)


def _headers() -> dict:
    """Build request headers with Bearer auth if configured."""
    h = {"User-Agent": "SessionMCP/1.0"}
    if MEMORY_API_KEY:
        h["Authorization"] = f"Bearer {MEMORY_API_KEY}"
    return h


def _get(path: str, params: dict = None) -> dict:
    """GET request to the memory server. Returns parsed JSON."""
    url = f"{MEMORY_URL}{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    import ssl
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers=_headers())
    resp = urllib.request.urlopen(req, timeout=TIMEOUT, context=ctx)
    return json.loads(resp.read().decode("utf-8"))


def _post(path: str, params: dict = None) -> dict:
    """POST request to the memory server. Returns parsed JSON."""
    url = f"{MEMORY_URL}{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    import ssl
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, method="POST", data=b"", headers=_headers())
    resp = urllib.request.urlopen(req, timeout=TIMEOUT, context=ctx)
    return json.loads(resp.read().decode("utf-8"))


@mcp.tool()
def session_search(query: str, top_k: int = 5) -> str:
    """Search the session memory cartridge using semantic similarity.
    Runs the query through the Nomic embedding model and returns
    ranked results from all past Claude Code sessions.

    Args:
        query: Natural language search query
        top_k: Number of results to return (default 5)
    """
    log.info(f"session_search({query!r}, top_k={top_k})")
    try:
        data = _get("/search", {"q": query, "top_k": top_k})
    except urllib.error.URLError:
        return NOT_RUNNING

    results = data.get("results", [])
    total = data.get("total_passages", 0)
    elapsed = data.get("elapsed_ms", 0)

    if not results:
        return f"No results for '{query}' ({total} passages searched, {elapsed}ms)"

    lines = [f"Found {len(results)} results ({total} passages, {elapsed}ms):\n"]
    for r in results:
        score = r.get("score", 0)
        idx = r.get("passage_index", -1)
        passage = r.get("passage", "")
        tags = r.get("tags", [])

        tag_str = f"  tags: {', '.join(tags)}" if tags else ""
        lines.append(f"#{r['rank']} [{score:.3f}] passage #{idx}{tag_str}")
        # Truncate long passages for readability
        if len(passage) > 600:
            passage = passage[:600] + "..."
        lines.append(passage)
        lines.append("")

    return "\n".join(lines)


@mcp.tool()
def session_store(content: str, tags: str = "") -> str:
    """Store new text in the session memory cartridge.
    The text is embedded with Nomic and added to the searchable memory.
    Persisted to disk immediately.

    Args:
        content: Text content to store (max 10,000 chars)
        tags: Optional comma-separated tags (e.g. 'JOURNAL,ARCHITECTURE')
    """
    log.info(f"session_store({len(content)} chars, tags={tags!r})")
    try:
        params = {"text": content}
        if tags:
            params["tags"] = tags
        data = _post("/store", params)
    except urllib.error.URLError:
        return NOT_RUNNING

    if data.get("stored"):
        idx = data.get("passage_index", -1)
        total = data.get("total_passages", 0)
        elapsed = data.get("elapsed_ms", 0)
        return f"Stored as passage #{idx} ({total} total, {elapsed}ms)"
    else:
        return f"Store failed: {data}"


@mcp.tool()
def session_status() -> str:
    """Get session memory server status: passage count, model state,
    auto-append statistics, and cartridge info.
    """
    log.info("session_status()")
    try:
        data = _get("/status")
    except urllib.error.URLError:
        return NOT_RUNNING

    ready = data.get("ready", False)
    count = data.get("passage_count", 0)
    ann = data.get("annotation_count", 0)
    loads = data.get("load_count", 0)
    appends = data.get("auto_append_count", 0)
    last_append = data.get("last_auto_append", "never")
    cart = data.get("cartridge", "unknown")
    cooldown = data.get("cooldown", {})

    lines = [
        f"Session Memory: {'READY' if ready else 'NOT READY'}",
        f"Passages: {count} ({ann} annotated)",
        f"Cartridge: {cart}",
        f"Auto-appends: {appends} (last: {last_append})",
        f"Reloads: {loads}",
    ]
    if cooldown:
        cap = cooldown.get("max_per_cycle", "?")
        quiet = cooldown.get("quiet_period_s", "?")
        lines.append(f"Cooldown: {cap}/cycle cap, {quiet}s quiet period")

    return "\n".join(lines)


@mcp.tool()
def session_recent(count: int = 5) -> str:
    """Retrieve the most recent passages from the session cartridge.
    Useful for context recovery after compaction or session restart.

    Args:
        count: Number of recent passages to retrieve (default 5, max 20)
    """
    count = min(count, 20)
    log.info(f"session_recent({count})")
    try:
        status_data = _get("/status")
    except urllib.error.URLError:
        return NOT_RUNNING

    total = status_data.get("passage_count", 0)
    if total == 0:
        return "No passages in cartridge."

    start = max(0, total - count)
    lines = [f"Last {min(count, total)} of {total} passages:\n"]

    for idx in range(start, total):
        try:
            data = _get(f"/passage/{idx}")
            passage = data.get("passage", "")
            tags = data.get("tags", [])
            tag_str = f"  [{', '.join(tags)}]" if tags else ""
            # Truncate for readability
            if len(passage) > 400:
                passage = passage[:400] + "..."
            lines.append(f"--- #{idx}{tag_str} ---")
            lines.append(passage)
            lines.append("")
        except Exception:
            lines.append(f"--- #{idx} --- (fetch error)")
            lines.append("")

    return "\n".join(lines)


@mcp.tool()
def session_links(idx: int) -> str:
    """Get full per-pattern metadata: navigation, timestamps, perms, access stats.

    Use this to traverse conversations (follow prev/next), check permissions,
    view access frequency (hot-stacking), or inspect provenance.

    Args:
        idx: Passage index (from search results)
    """
    log.info(f"session_links({idx})")
    try:
        data = _get(f"/links/{idx}")
    except urllib.error.URLError:
        return NOT_RUNNING
    except urllib.error.HTTPError as e:
        return f"Error: {e.code} - {e.reason}"

    meta = data.get("meta")
    if meta is None:
        return data.get("message", "No metadata available")

    lines = [f"Passage #{idx} metadata:"]
    lines.append(f"  Group: {meta.get('group', 'none')}")
    lines.append(f"  Chunk: {meta.get('chunk', 1)}/{meta.get('chunks', 1)}")

    prev_idx = meta.get("prev")
    next_idx = meta.get("next")
    parent_idx = meta.get("parent")
    lines.append(f"  Prev: {'#' + str(prev_idx) if prev_idx is not None else 'none'}")
    lines.append(f"  Next: {'#' + str(next_idx) if next_idx is not None else 'none'}")
    lines.append(f"  Parent: {'#' + str(parent_idx) if parent_idx is not None else 'none'}")

    lines.append(f"  Origin: {meta.get('origin', '?')}")
    lines.append(f"  Owner: {meta.get('owner', '?')}")
    lines.append(f"  Perms: {meta.get('perms', 0):09b}")
    lines.append(f"  Lock: {meta.get('lock', 0)}")
    lines.append(f"  Tombstone: {meta.get('tombstone', False)}")
    lines.append(f"  Confidence: {meta.get('confidence', '?')}")
    lines.append(f"  Content type: {meta.get('content_type', '?')}")

    ac = meta.get("access_count", 0)
    lines.append(f"  Access count: {ac}")

    summarized = meta.get("summarized_by")
    if summarized is not None:
        lines.append(f"  Summarized by: #{summarized}")

    related = meta.get("related", [])
    if related:
        lines.append(f"  Related: {related}")

    prev_preview = data.get("prev_preview")
    if prev_preview:
        lines.append(f"\n  Prev preview: {prev_preview[:200]}")

    next_preview = data.get("next_preview")
    if next_preview:
        lines.append(f"\n  Next preview: {next_preview[:200]}")

    return "\n".join(lines)


@mcp.tool()
def session_hot_stack(top_k: int = 20) -> str:
    """Get the hottest passages from session memory — ranked by access
    frequency, recency, and cognitive flags (salience, agency, trust).

    The hot stack is working memory: passages that are frequently accessed,
    recently relevant, or marked important bubble to the surface automatically.
    Use this at session start for instant context, or to see what's been
    top-of-mind across recent conversations.

    Args:
        top_k: Number of hot passages to return (default 20, max 50)
    """
    top_k = min(top_k, 50)
    log.info(f"session_hot_stack(top_k={top_k})")
    try:
        data = _get("/hot_stack", {"top_k": top_k})
    except urllib.error.URLError:
        return NOT_RUNNING

    results = data.get("hot_stack", [])
    total = data.get("total_passages", 0)
    elapsed = data.get("elapsed_ms", 0)

    if not results:
        return f"Hot stack empty — no passages have been accessed yet ({total} total passages)"

    lines = [f"Hot Stack: {len(results)} passages ({total} total, {elapsed}ms)\n"]
    for r in results:
        idx = r.get("passage_index", -1)
        score = r.get("hot_score", 0)
        ac = r.get("access_count", 0)
        passage = r.get("passage", "")
        flags = r.get("flags", {})

        # Build a compact flag summary (only non-default values)
        flag_parts = []
        if flags.get("salience", "normal") != "normal":
            flag_parts.append(f"salience={flags['salience']}")
        if flags.get("agency", "reflective") != "reflective":
            flag_parts.append(f"agency={flags['agency']}")
        if flags.get("trust", "trusted") != "trusted":
            flag_parts.append(f"trust={flags['trust']}")
        flag_str = f"  [{', '.join(flag_parts)}]" if flag_parts else ""

        lines.append(f"#{idx} [hot={score:.3f}, hits={ac}]{flag_str}")
        if len(passage) > 400:
            passage = passage[:400] + "..."
        lines.append(passage)
        lines.append("")

    return "\n".join(lines)


@mcp.tool()
def session_deep_search(query: str, top_k: int = 3) -> str:
    """Search session memory AND resolve full exchanges from disk.
    Returns both the truncated cartridge passages and the full
    untruncated exchanges from the JSONL transcripts.

    Use this when you need the complete context of a past conversation,
    not just the summary stored in the cartridge.

    Args:
        query: Natural language search query
        top_k: Number of results to return (default 3, max 10)
    """
    top_k = min(top_k, 10)
    log.info(f"session_deep_search({query!r}, top_k={top_k})")
    try:
        data = _get("/deep_search", {"q": query, "top_k": top_k})
    except urllib.error.URLError:
        return NOT_RUNNING

    results = data.get("results", [])
    if not results:
        return f"No results for '{query}'"

    lines = [f"Deep search: {len(results)} results\n"]
    for r in results:
        idx = r.get("passage_index", r.get("index", -1))
        score = r.get("score", 0)
        truncated = r.get("truncated_passage", r.get("passage", ""))
        full = r.get("full_exchange")

        lines.append(f"=== #{idx} [{score:.3f}] ===")
        if full:
            # Full exchange available — show it
            if len(full) > 2000:
                full = full[:2000] + "\n... (truncated, use session_search for passage ref)"
            lines.append(full)
        else:
            # No SOURCE ref or resolution failed — show truncated
            lines.append("[No full exchange — showing cartridge passage]")
            lines.append(truncated[:800])
        lines.append("")

    return "\n".join(lines)


if __name__ == "__main__":
    log.info("Starting Session Memory MCP Server (stdio)")
    log.info(f"Proxying to {MEMORY_URL}")
    mcp.run(transport="stdio")
