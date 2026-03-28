# Cart Builder GUI — Hackathon Spec

## Overview
Drag-and-drop web app that builds Membot brain cartridges from documents.
Flask backend + vanilla HTML/JS frontend. Built at the hackathon in 4-5 hours.

## User Flow

```
1. UPLOAD    → Drag files into drop zone (or click to browse)
2. PREVIEW   → Files appear as cards with type icons, size, preview
3. METADATA  → Click a card to add: owner, description, tags
4. PATTERN 0 → Auto-generated TOC/manifest, viewable as a "document" card
5. BUILD     → Click "Build Cart" → progress bar → embedding + packaging
6. TEST      → Built-in search panel: type a query, see results from new cart
7. DEPLOY    → Click "Upload to Server" → cart goes to droplet Membot
```

## File Structure

```
cart-builder/
├── app.py                 # Flask backend
├── templates/
│   └── index.html         # Single-page app
├── static/
│   ├── style.css          # Styling
│   └── app.js             # Drag-drop, fetch calls, UI logic
├── parsers.py             # Document text extraction
├── builder.py             # Cart building (embed + package)
└── uploads/               # Temp storage for uploaded files
```

## Backend API (Flask)

### POST /upload
Accept multipart files. Parse each file, extract text, return file list.
```json
Request: multipart/form-data (files[])
Response: {
  "files": [
    {"id": "abc123", "name": "report.pdf", "type": "pdf", "pages": 12,
     "chunks": 8, "chars": 15234, "preview": "First 200 chars..."}
  ]
}
```

### POST /metadata
Set per-file metadata.
```json
Request: {"file_id": "abc123", "owner": "Legal Team", "description": "Q4 report", "tags": ["legal", "quarterly"]}
Response: {"ok": true}
```

### GET /pattern0
Preview the Pattern 0 manifest.
```json
Response: {
  "cart_name": "Q4 Legal Review",
  "file_count": 5,
  "total_chunks": 42,
  "files": [{"name": "report.pdf", "chunks": 8, "owner": "Legal"}, ...],
  "created": "2026-03-29T10:30:00"
}
```

### POST /build
Trigger cart build. Embeds all chunks with Nomic, creates sign-zero signatures,
packages into .pkl cart with Pattern 0 header.
```json
Request: {"cart_name": "Q4 Legal Review"}
Response: {"status": "building", "task_id": "xyz"}
```

### GET /build/status
Poll build progress.
```json
Response: {"status": "done"|"building"|"error", "progress": 0.75,
           "chunks_done": 32, "chunks_total": 42, "elapsed_ms": 3400}
```

### POST /search
Test search against the newly built cart.
```json
Request: {"query": "What were Q4 margins?", "top_k": 5}
Response: {"results": [{"rank": 1, "score": 0.82, "text": "...", "source": "report.pdf"}]}
```

### POST /deploy
Upload the built cart to the droplet Membot server.
```json
Request: {"target": "137.184.227.79:8040"}
Response: {"deployed": true, "cart_name": "Q4 Legal Review", "passages": 42}
```

## File Parsers (parsers.py)

```python
def parse_file(filepath: Path) -> list[dict]:
    """Extract text chunks from a document file.
    Returns list of {"text": str, "page": int|None, "source": str}
    """
    ext = filepath.suffix.lower()
    if ext == ".pdf":
        return parse_pdf(filepath)       # PyMuPDF (fitz)
    elif ext in (".docx", ".doc"):
        return parse_docx(filepath)      # python-docx
    elif ext in (".xlsx", ".xls"):
        return parse_xlsx(filepath)      # openpyxl
    elif ext == ".md":
        return parse_markdown(filepath)  # split on ## headers
    elif ext == ".txt":
        return parse_text(filepath)      # split on paragraphs
    elif ext == ".rtf":
        return parse_rtf(filepath)       # striprtf
    else:
        return [{"text": filepath.read_text(errors="replace"), "page": None, "source": filepath.name}]
```

Chunking: split into ~300 token chunks with 50 token overlap. Use simple sentence-boundary splitting.

## Cart Builder (builder.py)

```python
def build_cart(chunks: list[dict], cart_name: str, model) -> Path:
    """Build a Membot cart from text chunks.

    1. Embed all chunks with Nomic (search_document: prefix)
    2. Compute sign-zero signatures (768 bits = 96 bytes each)
    3. Build Pattern 0 header (cart name, file manifest, checksums)
    4. Build per-pattern metadata (source file, page, chunk index)
    5. Package as .pkl cart
    6. Return path to built cart
    """
```

## Frontend (index.html + app.js)

### Drop Zone
- Full-width dashed border area
- Drag files or click to browse
- Shows file type icons: PDF, DOCX, XLSX, TXT, MD
- Animated upload progress per file

### File Cards
- Card per file showing: icon, name, size, chunk count, preview snippet
- Click to open metadata modal
- Delete button (tombstones the file)

### Pattern 0 Panel
- Document-styled card showing the cart manifest
- Updates live as files are added/removed
- Shows: cart name, file count, total chunks, creator, timestamp

### Build Button
- Big "Build Cart" button
- Progress bar during build (polls /build/status)
- Shows: chunks embedded, time elapsed, estimated remaining

### Search Panel (appears after build)
- Text input for query
- Results list with score, source file, text snippet
- Highlights matching terms

### Deploy Button
- "Upload to Server" button
- Shows deployment status and confirmation
- Displays the MCP connection string for the audience

## Styling
- Clean, professional, dark mode (matches Membot/project-you branding)
- Membot logo in header if available
- Responsive but desktop-first (hackathon is laptops)
- Minimal CSS — no framework, just flexbox/grid

## Dependencies (pip install at hackathon)
```
flask
pymupdf          # PDF parsing (fitz)
python-docx      # DOCX parsing
openpyxl         # XLSX parsing
striprtf         # RTF parsing
sentence-transformers  # Nomic embedding (likely already installed)
```

## What We Build At The Hackathon (priority order)

### Hour 1: Skeleton
- Flask app with /upload and /build routes
- Basic HTML with drop zone
- File parser stubs (txt/md working, PDF if fitz available)

### Hour 2: Core pipeline
- Full parser pipeline (PDF, DOCX, XLSX)
- Nomic embedding + sign-zero signature generation
- Cart packaging as .pkl

### Hour 3: UI polish
- File cards with metadata
- Pattern 0 preview
- Build progress bar

### Hour 4: Search + Deploy
- Built-in search against new cart
- Upload to droplet
- Deploy confirmation

### Hour 5: Demo prep
- Test with 5 sample documents
- Practice demo flow
- Generate QR code on screen for audience

## What We Skip
- User auth (single-user demo)
- Persistent file storage (uploads are temp)
- Cart versioning (one cart per build)
- Undo/history
- Mobile layout
