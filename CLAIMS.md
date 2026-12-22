# Claims & Verification Boundary

1. **Kernel-checked Lean 4.36.0 theorems (`Merge.lean`, `Tags.lean` — zero Mathlib, zero `sorry`, zero `native_decide`):**
   - `M03.Merge.merged_grid` (and 8 supporting theorems): exact finite-sum change of variables over $\mathbb{F}_5^n$ merging paired masked grids with factor $5^n$.
   - `M03.Tags.triple`, `M03.Tags.four_shape`, `M03.Tags.term_table`, `M03.Tags.factor` (and 7 supporting theorems): characteristic-5 tag vanishing-moment calculation and exact $49/50$ principal factor.
   - All axioms audited strictly within `[propext, Classical.choice, Quot.sound]` (`some_midpoint` uses zero axioms).
2. **Exact-integer / exact-rational Python checks (`bridge_checks.py`, `general_tags.py`, `selector_checks.py`, `cube_checks.py`):**
   - Small-field paired-grid, tag-slope, Frobenius-line, moment, and translated-cube rank checks across $p \in \{5, 7, 11, \dots, 37\}$, including explicit negative controls.
3. **Unrefereed manuscript claims (`paper/paper.pdf`, proposed paper proofs — NOT machine-checked):**
   - Theorem 1.1 (four-site extraction of common quadratic slices over fixed $\mathbb{F}_p^n$, $p \ge 5$), Corollary 1.2, Theorem 6.1 (unrestricted three-term count separation), and Proposition 6.2 are **paper-only proposed proofs** awaiting external mathematical review.
4. **Explicitly NOT claimed:**
   - Does **not** solve Erdős Problem #142.
   - Does **not** improve Green–Tao (2017) for $r_4(N)$ over $\mathbb{Z}$ or prove an unconditional quasipolynomial upper bound for $r_4(\mathbb{F}_p^n)$ or $r_4(N)$.
   - Does **not** certify any uncompiled or raw draft outside this repository.
