# Membot Theory Cheat Sheet — Hackathon Back-Pocket Notes

Use this in layers. Start at the top. Only go deeper if someone asks.

---

## Layer 0: The Elevator Pitch (30 seconds)

Membot turns documents into brain cartridges. A brain cart is a single file that an AI agent can search by meaning, not keywords. 2.4 million entries in one file, searched in seconds, on a $28 server. No GPU. No vector database subscription. You own the file.

**If they ask "how?"** → go to Layer 1.

---

## Layer 1: How It Works (2 minutes)

Every document gets turned into a 768-number fingerprint (an embedding). We then do something different from everyone else: we pass that fingerprint through a neuromorphic physics simulation.

Think of it like this: **shake a box of quarters.** Each quarter lands heads or tails. That's the neuron state — binary, on or off. When you shake the box (settle), the quarters influence their neighbors until the box reaches a stable configuration. That stable state IS the memory.

After physics, we keep just the sign of each number: positive → 1, negative → 0. That gives us 768 bits — **96 bytes per document.** We search by counting how many bits differ (Hamming distance). Fast, tiny, effective.

**The result:** An independent tester searched with queries that shared ZERO keywords with the stored content. Found the right answer 7 out of 7 times. That's what the physics buys you — structure that keyword search can't see.

**If they ask "why binary?"** → go to Layer 2.
**If they ask "what physics?"** → go to Layer 3.
**If they ask about metrics** → go to Layer 4.

---

## Layer 2: Why Binary? (1 minute)

A neuron either fires or it doesn't. That's biology. We model the same thing.

A coin flip is the maximum-entropy encoding of a single decision. I wrote this down in 1985 and again last April when I realized it maps perfectly to modern sign-bit encoding. Each bit carries maximum information with minimum storage.

Floating point stores 32 bits of precision per number. We store 1 bit. That's 32x smaller. For search, you don't need to know a neuron fired at 0.7341 intensity. You need to know it fired. The rest is noise.

96 bytes per document vs 3,072 bytes for a float32 embedding. Same search quality for retrieval. The physics shapes the bits so they carry MORE information than random sign bits would.

**If someone says "but you lose precision":** Yes. On purpose. The lost precision is noise. The kept bit is signal. Our recall at rank 1 is 1.0 at 2.4 million patterns. Perfect.

---

## Layer 3: The Physics (2 minutes, only if asked)

Four things happen when a pattern settles on the lattice:

1. **Imprint**: Stamp the embedding onto a 64×64 grid of neurons (4,096 regions, each 64×64 pixels = 16 million neurons total)

2. **Mexican Hat**: Each neuron excites its close neighbors and inhibits distant ones. Like ripples in a pond. This creates local structure — similar things cluster.

3. **kWTA (k-Winners-Take-All)**: Only the top k% of neurons survive each round. This enforces sparsity — clean, distinct patterns instead of mush.

4. **Hebbian Learning**: "Neurons that fire together wire together." The connections between neurons strengthen when both are active. This is how the lattice LEARNS the structure of your data. Not backpropagation. Local learning only.

Shake the box (settle) for a few rounds. The quarters find their resting place. That resting place is the attractor basin — a stable valley in the energy landscape. Similar documents land in nearby valleys. That's why search works: drop a query in, it rolls downhill to the nearest memory.

**This is Andy's theory from 1985, validated with CUDA on modern GPUs starting in 2024. The lattice, the binary neurons, the Hebbian learning — all from the original notebooks.**

---

## Layer 4: The Numbers (only if asked)

| Metric | Value |
|--------|-------|
| Patterns stored | 2.4 million (arXiv), 2.4 million (Wikipedia) |
| Recall@1 | 1.000 (perfect) at all scales to 1M |
| Storage per pattern | 96 bytes (sign-zero) |
| Search time | ~700ms single query, ~3s under 10x concurrent load |
| Server cost | $28/month (DigitalOcean, 4GB RAM, no GPU) |
| File size | 377 MB index for 2.4M patterns |
| Cross-modal | CLIP image + CLAP audio, cosine 0.9998 fidelity |
| External validation | 46 tests, 0 failures, 7/7 semantic reach (Dennis Palatov, independent) |

---

## Layer 5: What's Ours vs What's Known (only if an academic asks)

**Originated by Andy (1985-present):**
- Binary neuron lattice as associative memory (1985 notebooks, scanned)
- Coin-flip maximum-entropy encoding (1985, re-derived April 2025)
- Region-fill spatial encoding for embeddings
- Physics-shaped sign-zero SimHash (the specific pipeline: embed → imprint → settle → sign → Hamming)
- Brain cartridge format (portable, self-describing, physics-enhanced memory files)
- Thermometer encoding for lattice imprinting
- The F0/F1 architecture split (cortex for recall, thalamus for search)

**Known science we build on:**
- Hopfield networks (1982) — attractor-based associative memory
- Hebbian learning (Hebb, 1949) — fire together, wire together
- Mexican Hat / difference of Gaussians — standard in computational neuroscience
- kWTA — competitive inhibition, well-established
- SimHash / locality-sensitive hashing — Charikar (2002)
- Content-addressable memory — computer architecture concept from the 1960s

**Our innovation:** Combining all of these into a practical, shipping product that gives AI agents portable, physics-enhanced memory. Nobody else has this specific pipeline. The individual pieces are known. The combination and the application are novel.

---

## Deflection Lines (when you're going too deep)

- "The details are in the repo — let me show you what it DOES instead"
- "The short version is: we shake a box of quarters and the pattern that emerges IS the memory"
- "We published the code, the theory docs are in the repo, happy to go deep offline"
- "Dennis here can tell you about his testing — he found things our physics catches that keywords miss"

---

## DO NOT bring up at the hackathon:

- Consciousness / hard problem / continuity thesis (save for the paper)
- KV cache replacement (too speculative)
- ASIC / FPGA plans (no hardware yet)
- Specific patent claims (not filed yet)
- The TUI's existential journey (amazing but wrong audience)
