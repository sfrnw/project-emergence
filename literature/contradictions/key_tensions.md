# Key Theoretical Contradictions & Critical Fault Lines

This document tracks unresolved tensions across the verified literature in `literature/index.md`.

## 1. Discrete Rewriting Spacetime vs. Continuum Limit & Bell Non-Locality
- **Proponents**: Wolfram (`wolfram2020physics`), Gorard (`gorard2020relativistic`) argue that causal invariance in hypergraph rewriting yields discrete general covariance and, in a putative continuum limit, Einstein-like curvature constraints.
- **Critics / Limitations**: Aaronson (`aaronson2002nks`) demonstrated incompatibility between naive local deterministic CA rules with "long-range threads" and the joint constraints of special relativity and Bell inequality violations. More generally, Crowther (`crowther2021spacetime`) emphasizes that showing formal analogies in an *assumed* smooth continuum limit does not establish that generic discrete rules actually converge to a low-dimensional Lorentzian manifold (cf. Kleitman-Rothschild dominance in causal sets `bombelli1987spacetime`, and branched-polymer/crumpled phases in CDT `ambjorn2005spectral`).
- **Experimental test in Project Emergence**: EXP-002 measures the *full* distribution of volume-growth and spectral dimensions across coordinate-free graph rewriting rules without cherry-picking $d \approx 3$.

## 2. Emergent Geometry from Mutual Information vs. Classical Graphical-Model Inverse Problem
- **Proponents**: Van Raamsdonk (`vanraamsdonk2010building`) and Cao, Carroll & Michalakis (`cao2017space`) reconstruct spatial geometry from quantum mutual information $I(A:B)$ via $-\xi \log(I/I_0)$ and MDS.
- **Prior Art / Skeptical Counter-Interpretation**: In classical discrete systems, recovering an underlying interaction graph from binary spin/agent histories is an established statistical inverse problem—Chow-Liu trees (`chow1968approximating`), Ising structure learning (`santhanam2012information`, `bresler2015efficiently`). Recovering a hidden graph $G$ from dynamics that *already ran on $G$* does not prove geometry emerged from nothing; it tests *identifiability* and *metric distortion* under finite observation, non-Euclidean topology, and phase transitions.
- **Experimental test in Project Emergence**: EXP-001 separates (a) metric axiom validity, (b) edge recovery vs. geodesic distance recovery, (c) positive lattice/tree controls vs. non-Euclidean topologies (small-world, scale-free, ER, regular, dynamic), and (d) phase regimes where geometric reconstruction fails (high-noise and frozen-ordered collapse).

## 3. Discrete Graph Curvature vs. Gravitational Curvature
- **Established Result**: Van der Hoorn et al. (`vanderhoorn2021ollivier`) proved Ollivier-Ricci curvature (`ollivier2009ricci`) converges to Riemannian Ricci curvature on random geometric graphs *only* under strict mesoscopic radius-scaling assumptions on points already sampled from a smooth manifold.
- **Overclaim Risk**: Equating Ollivier-Ricci or Forman-Ricci curvature on arbitrary non-geometric graphs with physical gravitational curvature without proving a manifold limit is an unjustified `[ANALOGY]`.

## 4. Scalar Information Measures vs. Ontological Claims (IIT Debate)
- **Proponents**: Oizumi, Albantakis & Tononi (`oizumi2014phenomenology`) define integrated information $\Phi$ as a fundamental measure of system integration/consciousness.
- **Critics**: Aaronson's expander-graph counterexample and Mediano et al. (`mediano2022integrated`) show that uncritical scalar information measures can assign extreme values to trivial/unphysical structures and suffer from ambiguity across variants.
- **Operational Lesson**: Project Emergence treats every information-theoretic measure strictly as an operational statistical observable, never as a direct ontological equivalence.

## 5. Hand-Coded Locality vs. Spontaneous Locality
- **Tension**: Quantum Graphity (`konopka2008quantum`) uses engineered valence and loop penalty terms in the Hamiltonian to favor low-dimensional lattices. Critics note that encoding low-degree/short-loop preferences directly into the dynamics risks circularly programming locality rather than observing its spontaneous emergence.
- **Experimental test**: EXP-008 will quantify explicitly how much locality is injected by update rules versus spontaneously generated.
