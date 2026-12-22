# Replication Guide

## Prerequisites
- Lean `leanprover/lean4:v4.36.0` (via `elan`)
- Python 3.10+ (standard library only)
- Optional: Tectonic 0.15+ (only if recompiling `paper/paper.pdf`)

## Steps
1. Verify repository integrity:
   ```sh
   sha256sum --check --strict SHA256SUMS
   ```
2. Replay both zero-Mathlib Lean 4.36.0 modules (`-DwarningAsError=true` + `#print axioms` audit) and all four Python oracle scripts:
   ```sh
   python3 -B replay.py
   ```
3. Optional PDF recompilation check (`0` overfull hboxes, `0` undefined refs):
   ```sh
   python3 -B replay.py --paper
   ```
