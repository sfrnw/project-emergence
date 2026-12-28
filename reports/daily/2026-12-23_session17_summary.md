# Session 17 Summary — Exhaustive $C_4$ Reversible Soliton Screen, Post-Hoc Solver & Detector Repairs, and Independent Role 6 Audit

**Date**: 2026-12-23 / 2026-12-24  
**Credited Evidence Ledger**: `10/28` (unchanged; `Metric 3/4, Space 2/4, Locality 2/4, Time 1/4, Objects 1/4, Scale 1/4, Reality 0/4`)  
**Automated Verification**: `103/103` pytest tests passed; `17` independent Role 6 reviews completed.

## Key Outcomes

1. **Exhaustive $C_4$ Mass-Conservative 2×2 Margolus Census (`EXP-007h`, `H041a [REFUTED]`)**:
   - Enumerated all **128** $C_4$-equivariant exact particle-number-conserving bijective 2×2 Margolus block-CA rules (`4 × 2 × 4 × 4 = 128`).
   - Across 4 shared localized droplets (`64 × 64`, `160` ticks), **`0/128`** rules produced even a single 8-connected composite (`s in [2, 16]`) periodic mobile soliton.
   - The morphology-locked periodic detector achieved **`0/120`** false positives on primary nulls (`60` white-noise + `60` frame-shuffled) and **`0/60`** on independent-source shuffled trajectories, while Gate B0 achieved **`0/23` false contacts and `23/23` intact recoveries** on Session 11's inert Conway Life bystanders.
   - Scope bound: does not exclude disconnected composite patterns, 1-cell free particles (present in `32/128` `r1=2` rules), or alternative initial densities.

2. **Two Critical Numerical Bugs Caught & Repaired (`reports/verification/README.md`)**:
   - **`EXP-008k/l` Entropic OT Solver**: Fixed vertex-order asymmetry in the archived 120-step Sinkhorn solver by adding damped-Newton log-domain acceleration with explicit `<= 1e-13` uniform marginal checks (raising an error on non-convergence). Replaying all 144 runs reduced reversal/permutation discrepancy to `<= 4.56e-13` (`<= 3.15e-13` on Role 6's 6-graph audit; exact HiGHS LP bias `mean 3–7e-5`, `0` flatness-threshold crossings). All four hypotheses (`H039a/b`, `H040a/b`) remain **`[REFUTED]`**; `LOCALITY` stays `2/4`.
   - **`EXP-007h` Critters Phase-Dependent Detector Bug**: Fixed premature node claiming before isolated vacuum verification, which had hidden Critters' 4-cell glider in its 2-cell disconnected phase (`0 -> 2` Phase-1 tracks; `13 -> 40` Phase-2 tracks across `15/20` droplets vs `0/20` uniform).

3. **Provisional Two-Body Scattering Contrast (`H041b` Provisional `PARTIAL [OBSERVED]`)**:
   - Independent standalone pure-NumPy Role 6 replay verified **`96/96`** placements bit-for-bit and **`23/23`** Session-11 bystanders.
   - Under full unordered $D_4$ + particle-exchange symmetry, ordered contacts collapse from `16 -> 9` unique Critters collision classes (`9/9` any outgoing glider, **`5/9` exact 2-to-2 elastic pairs**, and **`4/9` clean 1-glider + stationary 4-cell periodic oscillator captures** with zero chaotic debris and exact even-tick mass conservation) vs. `27 -> 19` unique Conway Life collision classes (**`1/19`** single-glider recoil, **`0/19` exact pairs**).
   - **Why `OBJECTS` stays `1/4`**: Role 6 identified four blockers requiring a fresh prospective confirmation (`EXP-007i` in Session 18): post-hoc repair status, unordered $D_4$+exchange duplication, off-center sweep truncation missing `4` Life `90°` contacts (`b = -6, -7`), and non-exchangeable Fisher testing across mismatched velocity/offset grids.

4. **Lab Protocol Upgrade (`AGENTS.md`)**:
   - Codified the 5-point **Golden Library Mathematical & Verification Discipline** adapted from Anthropic & David Jordan (Dec 2026): spec-vs-implementation separation, definition-fidelity/anti-vacuity guards, hard numerical convergence certificates (zero-`sorry` rule), independent kernel/comparator replay, and immutable provenance separation.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
