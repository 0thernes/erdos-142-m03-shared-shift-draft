# What Three-Term Counts on Intersections Detect (M03 v6 Working Draft)

[![CI](https://github.com/0thernes/erdos-142-m03-shared-shift-draft/actions/workflows/ci.yml/badge.svg)](https://github.com/0thernes/erdos-142-m03-shared-shift-draft/actions/workflows/ci.yml) · [Lean 4.36.0](lean-toolchain) · [Apache-2.0](LICENSE) · [Citation](CITATION.cff) · [Paper PDF (24 pp.)](paper/paper.pdf)

> **Honest Scope & Status Notice:** **Erdős Problem #142 remains OPEN.** This repository publishes a **24-page unrefereed working paper (`M03 v6`)** together with its six companion Lean 4.36.0 (zero-Mathlib) and exact-arithmetic Python checks. All results in the manuscript concern a **fixed finite field $\mathbb{F}_p^n$ ($p \ge 5$)** — not the integers $\mathbb{Z}$ and not an asymptotic formula for $r_k(N)$. As documented in [CLAIMS.md](CLAIMS.md), [LIMITATIONS.md](LIMITATIONS.md), and Section 10 of [`paper/paper.pdf`](paper/paper.pdf), the executable checks verify **selected finite and algebraic auxiliary identities only**; they do **not** formalize Theorem 1.1, Theorem 6.1, comparison inequalities, rounding, or arbitrary-field separation. The manuscript is published openly for independent mathematical review.

## Contents

| Artifact | Role | Verification Boundary |
|---|---|---|
| [`paper/paper.pdf`](paper/paper.pdf) · [`paper/paper.tex`](paper/paper.tex) (+ 9 input sections) | 24-page working paper: *Common quadratic slices from four-site deficits and a separation for unrestricted counts* | Unrefereed proposed proofs over fixed $\mathbb{F}_p^n$; compiled cleanly with Tectonic (`0` warnings, `0` overfull hboxes, `0` undefined refs) |
| [`Merge.lean`](Merge.lean) | Zero-Mathlib Lean 4.36.0 (`9` theorems, `5` `#print axioms` reports, strictly standard axioms) | Verifies the finite-sum change of variables (`merged_grid`) merging paired masked grids over $\mathbb{F}_5^n$ |
| [`Tags.lean`](Tags.lean) | Zero-Mathlib Lean 4.36.0 (`11` theorems, `8` `#print axioms` reports, `some_midpoint` axiom-free) | Verifies the characteristic-5 vanishing-moment tag calculation and exact $49/50$ principal factor |
| [`bridge_checks.py`](bridge_checks.py) | Exact Python arithmetic (`512` mask checks, primes $p=5\dots 37$, $\mathbb{F}_{25}$ traces) | Finite verification of paired grids, signed terms, and direct trace examples |
| [`general_tags.py`](general_tags.py) | Exact Python arithmetic ($p = 5, 7, 11$; `219,736` affine lines + non-affine negative control) | Verifies barycentric slope-tag calculation and demonstrates failure under non-affine tag assignments |
| [`selector_checks.py`](selector_checks.py) | Exact Python arithmetic ($p = 5, 7, 11$) | Verifies Frobenius line intersections, frequency-matching bounds, and construction parameters |
| [`cube_checks.py`](cube_checks.py) | Exact Python arithmetic ($p = 5, 7, 11$; `7,172` shift subsets + negative controls) | Verifies translated-cube rank calculations, including rank loss for repeated shifts and extra directions |
| [`replay.py`](replay.py) | One-command offline verifier (`Lean 4.36.0` + `4` Python scripts + optional Tectonic rebuild) | Enforces `-DwarningAsError=true`, forbids `sorry`/`admit`/`native_decide`/`axiom`/`unsafe`, audits every `#print axioms` line |

## One-Command Reproduction

```sh
python3 -B replay.py
sha256sum --check --strict SHA256SUMS
```

With Tectonic installed, add `--paper` to recompile `paper/paper.pdf` and reject any overfull hbox, missing character, or undefined reference:

```sh
python3 -B replay.py --paper
```

## Related Audited Repositories

- [`0thernes/erdos-142-iter136-audited-lean4`](https://github.com/0thernes/erdos-142-iter136-audited-lean4) (`v1.0.0`, `0TH-2026-066`) — Sovereign audited 131/131 zero-Mathlib Lean 4.36.0 suite (`123,453` lines, `4,885` public theorems, `13` formal Lean refutations).
- [`0thernes/erdos142-battlespace-dashboard`](https://0thernes.github.io/erdos142-battlespace-dashboard/) — Live public repository observatory & audited battlespace atlas.
- [`0thernes/erdos-142-atlas`](https://github.com/0thernes/erdos-142-atlas) · [`0thernes/erdos-142-frontier-dossier`](https://github.com/0thernes/erdos-142-frontier-dossier) · [`0thernes/0thernes-research-archive`](https://github.com/0thernes/0thernes-research-archive).

## Attribution & AI Disclosure

**Author:** Alexander Stephen Donahue · Independent Researcher, Spokane, WA, USA · [ORCID `0009-0006-8168-9648`](https://orcid.org/0009-0006-8168-9648) · `0_0@0thernes.art`.  
**AI-assistance disclosure:** Drafted and checked with AI assistance (explicitly noted on the title page of `paper/paper.pdf`). Not externally peer reviewed.
