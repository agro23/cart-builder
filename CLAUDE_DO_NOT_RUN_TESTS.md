# CRITICAL REMINDER FOR CLAUDE

## DO NOT RUN TESTS OR COMPILES

**Andy runs ALL tests and compiles.**

This has caused session crashes 3+ times in December 2024.

## Why:
- Test output causes context window overflow
- Compile processes can trigger "prompt too long" errors
- These errors are IRRECOVERABLE - session must be restarted

## What to do instead:
1. **Write the test file** ✓
2. **Tell Andy to run it** ✓
3. **Wait for Andy to provide results** ✓
4. **Analyze the results Andy provides** ✓

## Example workflow:
- Claude: "I created test_capacity_scaling.py. Please run it and share the results."
- Andy: [runs test, provides console output file path]
- Claude: [reads the file Andy provides, analyzes results]

**NEVER use Bash to run:**
- pytest
- python test_*.py
- python -m pytest
- make
- cmake
- gcc/g++
- nvcc
- npm test
- Any command that generates large output

## Exception:
Short utility commands are OK:
- ls
- git status
- cat (small files)
- grep (targeted searches)

---

**This file exists to prevent session crashes. Do not delete it.**
