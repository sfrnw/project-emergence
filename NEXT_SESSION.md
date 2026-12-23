# NEXT_SESSION — Session 17 Plan (Stage 5 `OBJECTS` — 2024–2025 ASAL / Flow-Lenia Frontier Pivot)

**Prepared**: 2026-12-23 (Post-Session 16 Role 6 Audit; Credited Evidence Ledger `10/28`)  
**Policy**: No additional weekly `GPT-6.3-Astra High` cross-model audit before `2026-12-30 17:32 UTC` (`logs/astra_weekly_audit_ledger.json`). Keep all public repository files 100% English. Publish each completed session to `origin/main` after routine independent Role 6 review and full verification.

## Session 17 Primary Objective — `EXP-007h` (`H041a` & `H041b`)

- **Frontier Motivation (2024–2025)**:
  - Kumar et al. / Sakana AI (2024–2025), *ASAL: Automating the Search for Artificial Life with Foundation Models* ([arXiv:2412.17799](https://arxiv.org/abs/2412.17799)) — automated search over discrete/continuous local rule spaces rather than manual rule hand-picking.
  - Plantec et al. / *Flow-Lenia* (2025) ([arXiv:2505.15998](https://arxiv.org/abs/2505.15998), [arXiv:2506.08569](https://arxiv.org/abs/2506.08569)) — mass-conservative spatially localized patterns (solitons) that survive genuine two-body collisions.
  - Directly resolves all three assay limitations identified by Role 6 in Session 11 (`adversarial_review_session11.md`) on `EXP-007g`:
    1. **Bystander-safe & shift-tolerant recovery metric**: separate true physical contact (excess XOR against bare superposition $\max(\text{ref}, \text{obstacle})$!) from inert bystanders entering a bounding box, AND allow surviving deflected/phase-shifted solitons to be recognized as **surviving coherent solitons** rather than falsely lumped with mutual annihilation!
    2. **Zero false positives on white-noise / shuffled nulls (`0/60`)**: replace greedy `max_jump=3.2` linking (`EXP-007f` had 1 false white-noise glider!) with an **exact periodic-template / morphology-locked ballistic soliton detector** (requiring exact shape/mass recurrence modulo periodic translation at period $p \in \{1, 2, 4\}$ over $\ge 24$ steps!).
    3. **ASAL-style Automated Search over Reversible 2×2 Margolus Block-CA Rule Space** (there are $16!$ bijections, and specifically all **particle-number-conserving / complement-symmetric** local reversible block rules like Critters, BBM/Billiard-Ball Model, Tron, Single-Rotation, plus systematic search over **mass-conservative 2×2 permutation rules**!):
       - Screen a clean, pre-registered library of **mass-conservative / reversible 2×2 Margolus rules** (including exact **Margolus Billiard-Ball Model (BBM)**, **Critters**, **Single Rotation**, **Margolus Gas**, plus **50 randomly sampled mass-conserving block permutations** — automated ASAL-style rule discovery!) on `vacuum_droplet` vs matched-mass permuted vs `iid_white_noise_null`!
       - Run the **bystander-safe, shift-tolerant two-body soliton scattering assay** across multiple impact parameters (`offset d in {-2, -1, 0, +1, +2}`) on discovered mobile solitons — testing directly whether **reversible mass-conserving rules** produce **genuine non-annihilating elastic / inelastic soliton survival after verified two-body contact** (contrast with Conway Life's 0/16 annihilation in `EXP-007g`!)!
