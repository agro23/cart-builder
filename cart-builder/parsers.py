"""
parsers.py — Document text extraction for Cart Builder GUI
"""
import os
from pathlib import Path


def parse_pdf(filepath: Path) -> list[dict]:
    import fitz  # PyMuPDF
    doc = fitz.open(str(filepath))
    results = []
    for i, page in enumerate(doc):
        text = page.get_text().strip()
        if text:
            results.append({"text": text, "page": i + 1, "source": filepath.name})
    doc.close()
    return results


def parse_docx(filepath: Path) -> list[dict]:
    import docx
    doc = docx.Document(str(filepath))
    text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    if not text.strip():
        return []
    return [{"text": text, "page": None, "source": filepath.name}]


def parse_xlsx(filepath: Path) -> list[dict]:
    import openpyxl
    wb = openpyxl.load_workbook(str(filepath), read_only=True, data_only=True)
    results = []
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        rows = []
        for row in ws.iter_rows(values_only=True):
            cells = [str(c) if c is not None else "" for c in row]
            line = " | ".join(c for c in cells if c)
            if line.strip():
                rows.append(line)
        if rows:
            text = f"Sheet: {sheet_name}\n" + "\n".join(rows)
            results.append({"text": text, "page": None, "source": f"{filepath.name}:{sheet_name}"})
    wb.close()
    return results


def parse_markdown(filepath: Path) -> list[dict]:
    text = filepath.read_text(encoding="utf-8", errors="replace")
    sections = []
    current = []
    for line in text.split("\n"):
        if line.startswith("## ") and current:
            sections.append("\n".join(current))
            current = [line]
        else:
            current.append(line)
    if current:
        sections.append("\n".join(current))

    results = []
    for i, section in enumerate(sections):
        if section.strip():
            results.append({"text": section.strip(), "page": i + 1, "source": filepath.name})
    return results


def parse_text(filepath: Path) -> list[dict]:
    text = filepath.read_text(encoding="utf-8", errors="replace")
    if not text.strip():
        return []
    return [{"text": text.strip(), "page": None, "source": filepath.name}]


def parse_rtf(filepath: Path) -> list[dict]:
    from striprtf.striprtf import rtf_to_text
    raw = filepath.read_text(encoding="utf-8", errors="replace")
    text = rtf_to_text(raw)
    if not text.strip():
        return []
    return [{"text": text.strip(), "page": None, "source": filepath.name}]


def parse_file(filepath: Path) -> list[dict]:
    ext = filepath.suffix.lower()
    parsers = {
        ".pdf": parse_pdf,
        ".docx": parse_docx,
        ".doc": parse_docx,
        ".xlsx": parse_xlsx,
        ".xls": parse_xlsx,
        ".md": parse_markdown,
        ".txt": parse_text,
        ".rtf": parse_rtf,
    }
    parser = parsers.get(ext)
    if parser:
        return parser(filepath)
    # Fallback: try as text
    return [{"text": filepath.read_text(errors="replace"), "page": None, "source": filepath.name}]


def chunk_texts(sections: list[dict], chunk_size: int = 300, overlap: int = 50) -> list[dict]:
    """Split parsed sections into overlapping word-based chunks."""
    chunks = []
    for section in sections:
        words = section["text"].split()
        if len(words) <= chunk_size:
            chunks.append(section)
            continue
        start = 0
        part = 0
        while start < len(words):
            end = start + chunk_size
            chunk_text = " ".join(words[start:end])
            if chunk_text.strip():
                chunks.append({
                    "text": chunk_text.strip(),
                    "page": section.get("page"),
                    "source": section["source"],
                    "part": part,
                })
                part += 1
            start += chunk_size - overlap
    return chunks
