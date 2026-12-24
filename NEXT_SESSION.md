# NEXT_SESSION — Session 18 Plan (`EXP-007i`: Prospectively Frozen, Centered, $D_4$+Exchange-Complete Two-Body Soliton Scattering Census)

**Prepared**: 2026-12-24 (Post-Session 17 Role 6 Audit; Credited Evidence Ledger `10/28`)  
**Policy**: No additional weekly `GPT-6.3-Astra High` cross-model audit before `2026-12-30 17:32 UTC` (`logs/astra_weekly_audit_ledger.json`). Enforce all 5 Golden Library verification rules in `AGENTS.md`. Keep all public repository files 100% English. Publish each completed session to `origin/main` after routine independent Role 6 review and full verification.

## Session 18 Primary Objective — `EXP-007i` (`H042a` & `H042b`, Stage 5 `OBJECTS`)

Directly fulfills every Session 17 Role 6 requirement (`reports/negative_results/adversarial_review_session17.md`) to resolve whether `OBJECTS` earns promotion from `1/4 -> 2/4`:

1. **Frozen Detector + Decoupled Full-Orbit Verifier**: Use the already-frozen repaired verify-before-claim detector *and* an independent tracker-free full-orbit classifier (`t in [56, 96]`, exact support match across every tick, separating `exact_unperturbed`, `exact_full_pair`, `single_orbit_plus_oscillator`, `single_orbit_plus_debris`, and `annihilation_or_trapping`) as co-primary endpoints.
2. **Multi-Rule Comparator Panel (Zero Single-Rule Overclaiming)**:
   - Reversible mass-conserving: **`Critters`** (Toffoli–Margolus 1987, 4-cell composite glider, exact even-tick mass conservation) + **`Margolus BBM`** (1984 Billiard-Ball Model, 2-cell disconnected composite pair / diagonal elastic benchmark — explicitly testing whether a second reversible rule exhibits 2-to-2 elastic scattering or only trivial 1-cell scattering, keeping 8-connected vs disconnected scope crystal clear!).
   - Dissipative non-conserving benchmarks: **`Conway Life` (`B3/S23`)** AND **`HighLife` (`B36/S23`)** (both supporting the canonical 5-cell glider, plus prospective held-out droplet spontaneous emission census on fresh seeds!).
3. **Centered, Boundary-Free, Complete Collision Sweeps**:
   - Compute exact center-of-mass trajectory midpoints at target tick `t* = 24` so `b = 0` aligns with the true collision axis for every rule, angle (`90°` crossing and `180°` head-on), and relative temporal phase shift `dl in {0, 1, ..., P-1}` (`dl in {0, 1}` for even-parity Margolus `Critters`, `dl in {0, 1, 2, 3}` for `Life`/`HighLife`).
   - Expand transverse offset `b` automatically until **at least 2 consecutive zero-contact offsets** exist at BOTH `b_min` and `b_max` (proving zero sweep truncation!).
4. **Exact Unordered $D_4$ + Particle-Exchange Deduplication**:
   - Deduplicate every colliding geometry on its last pre-contact frame modulo full rule-preserving symmetry (unordered `{A, B}`, $D_4$ rotations/reflections preserving Margolus `2×2` block parity where applicable, and torus translations).
   - Report **both** per-assignment rates (over the complete symmetric bounding sweep) AND contact-conditioned rates (over unique $D_4$+exchange contact classes), using pre-registered deterministic survival thresholds rather than an uncalibrated exchangeable Fisher test.
5. **Bystander Immunity Across All Tested Rules**:
   - Verify `0` false contacts and `100%` intact target recovery on non-interacting bystander placements for BOTH `Critters` AND `Conway Life` / `HighLife`.
