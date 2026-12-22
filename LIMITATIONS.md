# Limitations

- **No end-to-end formal proof:** `Merge.lean` and `Tags.lean` check two self-contained algebraic identities in characteristic 5. Comparison inequalities, analytic rounding, high-moment estimates, arbitrary prime fields $p > 5$, and Theorems 1.1 and 6.1 are **not** formalized in Lean.
- **Fixed finite field only:** Every theorem in `paper/paper.pdf` is over $G = \mathbb{F}_p^n$ with fixed prime $p \ge 5$; constants depend on $p$. There is no transfer to integer intervals $\{1, \dots, N\}$.
- **No external peer review:** This manuscript is an AI-assisted research draft released openly so readers can inspect, challenge, or refute its arguments directly.
- **Exact-avoidance converse open:** As stated in Section 1 of the paper, the counterexamples in Theorem 6.1 contain four-term progressions (with normalized count tending to zero), leaving the exact-avoidance version of that converse open.
