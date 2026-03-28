"""
builder.py — Cart building pipeline (embed + sign-zero + package)
Reuses membot's cartridge_builder for embedding and saving.
"""
import os
import sys
import time
import json
import hashlib
import threading
import numpy as np

# Add membot to path so we can import cartridge_builder
MEMBOT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "membot")
sys.path.insert(0, MEMBOT_DIR)

from cartridge_builder import (
    get_embedder, embed_texts, build_metadata, save_cartridge, chunk_text,
)

# Build state shared with Flask
build_state = {
    "status": "idle",  # idle, building, done, error
    "progress": 0.0,
    "chunks_done": 0,
    "chunks_total": 0,
    "elapsed_ms": 0,
    "cart_path": None,
    "cart_size_mb": 0,
    "error": None,
}
_lock = threading.Lock()


def get_state() -> dict:
    with _lock:
        return dict(build_state)


def _update(kv: dict):
    with _lock:
        build_state.update(kv)


def build_cart_async(chunks: list[dict], cart_name: str, output_dir: str):
    """Run cart build in a background thread."""
    t = threading.Thread(target=_build_cart, args=(chunks, cart_name, output_dir), daemon=True)
    t.start()


def _build_cart(chunks: list[dict], cart_name: str, output_dir: str):
    try:
        n = len(chunks)
        _update({"status": "building", "chunks_total": n, "chunks_done": 0, "progress": 0.0, "error": None})
        t0 = time.time()

        # Prepare texts and doc_map for cartridge_builder
        texts = []
        doc_map = []
        # Group chunks by source to build proper prev/next links
        source_counts = {}
        for c in chunks:
            src = c["source"]
            idx = source_counts.get(src, 0)
            source_counts[src] = idx + 1

        source_indices = {}
        for c in chunks:
            src = c["source"]
            idx = source_indices.get(src, 0)
            total = source_counts[src]
            label = f"{src}"
            if total > 1:
                label = f"{src} (part {idx+1}/{total})"
            texts.append(f"{label}\n{c['text']}")
            doc_map.append((src, idx, total))
            source_indices[src] = idx + 1

        # Embed
        _update({"status": "building", "progress": 0.05})
        embeddings = embed_texts(texts, batch_size=32)
        _update({"chunks_done": n, "progress": 0.7})

        # Sign-zero signatures (768 bits = 96 bytes each)
        sign_bits = (embeddings > 0).astype(np.uint8)
        packed_signs = np.packbits(sign_bits, axis=1)  # (n, 96)

        # Build hippocampus metadata
        metadata, pattern0 = build_metadata(texts, doc_map, cart_name=cart_name)
        _update({"progress": 0.85})

        # Save cartridge
        os.makedirs(output_dir, exist_ok=True)
        cart_path, size_mb, fingerprint = save_cartridge(
            output_dir, cart_name, embeddings, texts,
            metadata=metadata, pattern0=pattern0,
        )

        # Also save sign-zero index alongside
        sign_path = os.path.join(output_dir, f"{cart_name}_signzero.npz")
        np.savez_compressed(sign_path, signs=packed_signs)

        elapsed = (time.time() - t0) * 1000
        _update({
            "status": "done",
            "progress": 1.0,
            "chunks_done": n,
            "elapsed_ms": int(elapsed),
            "cart_path": cart_path,
            "cart_size_mb": round(size_mb, 2),
        })

    except Exception as e:
        _update({"status": "error", "error": str(e)})


def search_cart(cart_path: str, query: str, top_k: int = 5) -> list[dict]:
    """Search a built cart with cosine similarity."""
    model = get_embedder()
    q_emb = model.encode([f"search_query: {query}"], convert_to_numpy=True).astype(np.float32)

    data = np.load(cart_path, allow_pickle=True)
    embeddings = data["embeddings"]
    passages = data["passages"]

    # Cosine similarity
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    norms[norms == 0] = 1
    normed = embeddings / norms
    q_norm = q_emb / (np.linalg.norm(q_emb) or 1)
    scores = (normed @ q_norm.T).flatten()

    top_idx = np.argsort(scores)[::-1][:top_k]
    results = []
    for rank, idx in enumerate(top_idx):
        passage = str(passages[idx])
        # Extract source from first line
        first_line = passage.split("\n")[0] if "\n" in passage else ""
        results.append({
            "rank": rank + 1,
            "score": round(float(scores[idx]), 4),
            "text": passage,
            "source": first_line,
        })
    return results
