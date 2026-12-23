# Project Emergence — Research Roadmap

## Phase 1: Foundation & Geometry from Information (Session 1)
- [x] Environment inspection & reproducible repository bootstrap
- [ ] Verified literature index (>= 25 primary papers across 6 theoretical domains, including critical literature)
- [ ] Initial machine-readable knowledge graph (`knowledge/knowledge_graph.json`)
- [ ] **EXP-001: Emergent Geometry from Information** (RQ01, RQ14, RQ15)
  - Binary interacting agents on 7 graph families (ER random, regular, Watts-Strogatz small-world, Barabási-Albert scale-free, trees, 2D lattices as positive control, dynamically evolving graphs).
  - Metric axiom verification across 5 candidate distance families.
  - Geometry & graph reconstruction from state histories alone vs. shuffled-history and randomized-graph negative controls.
  - System-size, coupling-strength, and observation-horizon sensitivity analysis (>= 30 seeds).
- [ ] **EXP-002: Emergent Dimensionality** (RQ02, RQ15)
  - Coordinate-free local graph rewriting rules across rule families, initial conditions, system sizes, and observation scales.
  - Multi-estimator dimension profiles: volume-growth (Hausdorff-like) dimension, spectral dimension (heat kernel / random-walk return probability), and local neighborhood scaling.
  - Full distribution reporting (zero cherry-picking of $d \approx 3$).
- [ ] Interactive visualizations & v1 local Streamlit dashboard (`dashboard/app.py`).
- [ ] Independent adversarial review and Russian daily reports.

## Phase 2: Reversibility, Observers & Discrete Curvature (Sessions 2–3)
- [ ] **EXP-003: Emergent Arrow of Time** (RQ05) — explicitly reversible cellular automata (Margolus / Fredkin / Q2R Ising), coarse-grained vs. fine-grained entropy, mutual information, recurrence.
- [ ] **EXP-004: Observer-Dependent Reality** (RQ06, RQ13, RQ14) — bounded-memory/range/resolution embedded observers inferring effective geometries and predictive laws.
- [ ] **EXP-005: Information and Curvature** (RQ08) — Ollivier-Ricci & Forman-Ricci curvature vs. local information flow and transport, controlled against degree-preserving configuration models.

## Phase 3: Universality, Persistent Objects & Self-Organizing Locality (Sessions 4–5)
- [ ] **EXP-006: Universality** (RQ09, RQ10) — cross-substrate scaling comparisons (CA, graph rewriting, RBN, spin systems).
- [ ] **EXP-007: Emergence of Persistent Objects** (RQ11) — spontaneous localized persistent/mobile structures vs. Conway/CA controls.
- [ ] **EXP-008: Emergence of Locality** (RQ03, RQ04, RQ15) — coordinate-free adaptive interaction networks testing whether locality arises without being hard-coded in update rules.

## Phase 4: Synthesis, Formalization & Stress-Testing
- [ ] Formal verification of selected discrete metric/graph theorems (if Lean 4 is installed later) or SymPy/algebraic proofs.
- [ ] Synthesis of failure boundaries (RQ15): explicit characterization of regimes where emergent geometry fails or reduces to circular encoding.
