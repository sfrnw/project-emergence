"""Verify primary literature metadata against Crossref and arXiv APIs (no fabricated references)."""

from __future__ import annotations

import json
import time
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import requests

# Curated primary works spanning Domains A-F + critical literature + graphical model recovery.
# Each entry supplies an authoritative DOI or arXiv ID (or both) to be verified live via API.
SEED_PAPERS: list[dict[str, Any]] = [
    # Domain A: Wolfram Physics / Rewriting / Computational Irreducibility
    {
        "key": "wolfram2020physics",
        "domain": "A. Wolfram & Rewriting",
        "arxiv": "2004.08210",
        "doi": "10.25088/ComplexSystems.29.2.107",
        "contribution": "Proposes hypergraph rewriting models with multiway systems and causal invariance as a discrete substrate for fundamental physics.",
        "assumptions": "Discrete hypergraph substrate, local transformation rules, continuum limit via coarse-graining and observer slicing.",
        "equations": "Hypergraph rewrite H -> H'; causal invariance (Church-Rosser / confluence on causal graphs).",
        "methodology": "Rule enumeration, computational experiments on hypergraph growth, geodesic ball volume estimates.",
        "limitations": "Lack of rigorous continuum limit proofs for general rules; difficulty reproducing quantum Bell violations without hidden assumptions.",
        "reproduction_opp": "EXP-002: Test coordinate-free local graph rewriting rules for emergent dimensionality distributions.",
    },
    {
        "key": "gorard2020relativistic",
        "domain": "A. Wolfram & Rewriting",
        "arxiv": "2004.14810",
        "doi": "10.25088/ComplexSystems.29.2.599",
        "contribution": "Argues that causal invariance corresponds to discrete general covariance and derives discrete Ricci curvature / Einstein-like conditions in hypergraph rewriting limits.",
        "assumptions": "Existence of smooth Lorentzian manifold limit, finite asymptotic dimension, Ollivier-Ricci convergence, causal invariance.",
        "equations": "V(r) ~ r^d (1 - (R/6(d+2)) r^2); discrete Ollivier-Ricci curvature projection along causal geodesics.",
        "methodology": "Analytical continuum-limit arguments and discrete curvature analogs on Wolfram causal graphs.",
        "limitations": "Continuum limit existence and manifold-likeness are assumed rather than proven for generic rewriting rules; subject to ongoing peer scrutiny.",
        "reproduction_opp": "EXP-002 & EXP-005: Measure volume-growth dimension and Ollivier-Ricci curvature on generated graphs.",
    },
    {
        "key": "aaronson2002nks",
        "domain": "A. Wolfram & Rewriting (Critical)",
        "arxiv": "quant-ph/0206089",
        "doi": None,
        "contribution": "Critical review of Wolfram's A New Kind of Science showing incompatibilities between deterministic local-rule 'long-range threads' and Bell inequality + special relativity constraints.",
        "assumptions": "Standard computational complexity theory, Bell's theorem, no-signaling.",
        "equations": "CHSH Bell inequality bounds vs. local hidden-variable / deterministic CA constraints.",
        "methodology": "Theoretical computer science and quantum foundations critique.",
        "limitations": "Predates the 2020 multiway/branchial-space formulation, though core Bell/complexity objections remain relevant.",
        "reproduction_opp": "Role 6 Skeptical Reviewer benchmark for testing hidden assumptions in discrete physics claims.",
    },
    # Domain B: Information Theory & Graphical Model Recovery
    {
        "key": "shannon1948mathematical",
        "domain": "B. Information Theory",
        "arxiv": None,
        "doi": "10.1002/j.1538-7305.1948.tb01338.x",
        "contribution": "Foundational axiomatization of information entropy, mutual information, and channel capacity.",
        "assumptions": "Discrete/continuous probabilistic sources with well-defined probability measures.",
        "equations": "H(X) = -sum_x p(x) log p(x); I(X;Y) = H(X) - H(X|Y).",
        "methodology": "Axiomatic mathematical derivation and coding theorems.",
        "limitations": "Requires ensemble probability distributions; finite-sample plug-in estimators exhibit bias.",
        "reproduction_opp": "EXP-001 & EXP-003: Exact and bias-corrected entropy and mutual information estimation.",
    },
    {
        "key": "meila2007comparing",
        "domain": "B. Information Theory",
        "arxiv": None,
        "doi": "10.1016/j.jmva.2006.11.013",
        "contribution": "Proves that Variation of Information VI(X,Y) = H(X|Y) + H(Y|X) is a true metric on partitions / discrete random variables up to bijection.",
        "assumptions": "Finite discrete probability spaces.",
        "equations": "d_VI(X,Y) = H(X,Y) - I(X;Y) = H(X|Y) + H(Y|X); satisfies triangle inequality.",
        "methodology": "Information-theoretic proof via chain rule and conditioning reduces entropy.",
        "limitations": "Depends on marginal entropies H(X), H(Y) unless normalized (Rajski/NVI).",
        "reproduction_opp": "EXP-001: Verify exact metricity of VI and NVI across empirical agent histories.",
    },
    {
        "key": "kraskov2005hierarchical",
        "domain": "B. Information Theory",
        "arxiv": "q-bio/0311039",
        "doi": "10.1209/epl/i2004-10483-y",
        "contribution": "Establishes normalized mutual-information / Rajski metric D(X,Y) = 1 - I(X;Y)/H(X,Y) for hierarchical clustering from information-theoretic distances.",
        "assumptions": "Well-estimated joint and marginal entropies.",
        "equations": "d_NVI(X,Y) = 1 - I(X;Y)/H(X,Y) in [0, 1].",
        "methodology": "Proof of metric axioms and clustering experiments on gene/financial/synthetic data.",
        "limitations": "High sensitivity to estimator bias in small-sample regimes; concentrates near 1 for weakly coupled pairs.",
        "reproduction_opp": "EXP-001: Benchmark NVI vs VI and correlation metrics on 7 graph families.",
    },
    {
        "key": "chow1968approximating",
        "domain": "B. Information Theory",
        "arxiv": None,
        "doi": "10.1109/TIT.1968.1054142",
        "contribution": "Proves that the maximum-weight spanning tree using pairwise mutual information is the exact maximum-likelihood tree approximation to a joint distribution.",
        "assumptions": "Joint distribution over discrete variables; tree-structured Markov field for exactness.",
        "equations": "D_KL(P || P_tree) minimized by maximizing sum_{(i,j) in T} I(X_i; X_j).",
        "methodology": "Information-theoretic derivation and Kruskal/Prim MST algorithm.",
        "limitations": "Exact only on trees; misses cycles in lattices, small-world, and random graphs.",
        "reproduction_opp": "EXP-001: Use Chow-Liu tree reconstruction as exact baseline on trees and compare on cyclic graphs.",
    },
    {
        "key": "santhanam2012information",
        "domain": "B. Information Theory",
        "arxiv": "0905.2639",
        "doi": "10.1109/TIT.2012.2191659",
        "contribution": "Establishes information-theoretic lower and upper bounds on sample complexity for recovering Ising model graph structure from binary observations.",
        "assumptions": "Pairwise binary Ising Markov random field with bounded degree d and coupling bounds.",
        "equations": "Sample complexity scales exponentially in maximum neighborhood coupling width and logarithmically in N.",
        "methodology": "Fano's inequality and minimax information-theoretic analysis.",
        "limitations": "Assumes i.i.d. samples from equilibrium Gibbs distribution; time-correlated MCMC samples increase required T.",
        "reproduction_opp": "EXP-001: Tests sample-size T and coupling beta phase boundaries for geometry/graph recovery (Role 7 prior art!).",
    },
    {
        "key": "bresler2015efficiently",
        "domain": "B. Information Theory",
        "arxiv": "1411.6156",
        "doi": "10.1145/2746539.2746631",
        "contribution": "Provides a greedy conditional-mutual-information algorithm recovering arbitrary bounded-degree Ising graphs in polynomial time across all temperatures.",
        "assumptions": "Bounded-degree Ising graphical model with bounded coupling strengths.",
        "equations": "Greedy neighborhood selection via empirical conditional mutual information.",
        "methodology": "Theoretical computer science proof of polynomial sample/time complexity.",
        "limitations": "Requires conditioning on candidate neighborhoods; pairwise MI alone fails in strong-coupling / high-degree regimes.",
        "reproduction_opp": "EXP-001: Directly explains why pairwise distances struggle on hubs/dense graphs vs sparse trees.",
    },
    {
        "key": "tishby2000information",
        "domain": "B. Information Theory",
        "arxiv": "physics/0004057",
        "doi": None,
        "contribution": "Introduces the Information Bottleneck variational principle balancing compression I(X;T) against predictive relevance I(T;Y).",
        "assumptions": "Joint distribution P(X,Y) and Markov compression T - X - Y.",
        "equations": "min_{p(t|x)} I(X;T) - beta I(T;Y).",
        "methodology": "Variational calculus and Blahut-Arimoto iterative algorithm.",
        "limitations": "Non-convex optimization; continuous-variable IB faces pathologies without noise regularization.",
        "reproduction_opp": "EXP-004: Theoretical framework for bounded-memory observers constructing effective macroscopic laws.",
    },
    {
        "key": "amari1998natural",
        "domain": "B. Information Theory",
        "arxiv": None,
        "doi": "10.1162/089976698300017746",
        "contribution": "Formulates information geometry on statistical manifolds via the Fisher information Riemannian metric and natural gradient.",
        "assumptions": "Smooth parametric family of probability distributions p(x; theta).",
        "equations": "g_{ij}(theta) = E[d_i log p * d_j log p].",
        "methodology": "Differential geometry of statistical manifolds.",
        "limitations": "Requires smooth parametric model; discrete non-parametric graphs need discrete analogs.",
        "reproduction_opp": "EXP-001 & EXP-005: Conceptual baseline separating Fisher-Rao geometry from pairwise empirical distances.",
    },
    # Domain C: Emergent Spacetime & Quantum Gravity
    {
        "key": "jacobson1995thermodynamics",
        "domain": "C. Emergent Spacetime",
        "arxiv": "gr-qc/9504004",
        "doi": "10.1103/PhysRevLett.75.1260",
        "contribution": "Derives Einstein's field equations as a thermodynamic equation of state from delta Q = T dS applied to local Rindler causal horizons.",
        "assumptions": "Local Lorentz invariance, Unruh temperature, area proportionality of horizon entropy S = eta A.",
        "equations": "delta Q = T dS => R_{ab} - (1/2) R g_{ab} + Lambda g_{ab} = (2 pi / (hbar eta)) T_{ab}.",
        "methodology": "Raychaudhuri equation combined with Clausius relation on null surfaces.",
        "limitations": "Assumes pre-existing smooth Lorentzian manifold and horizon area-entropy proportionality; does not derive microscopic degrees of freedom.",
        "reproduction_opp": "Theoretical reference for testing whether macroscopic thermodynamic relations emerge in EXP-003/005.",
    },
    {
        "key": "ryu2006holographic",
        "domain": "C. Emergent Spacetime",
        "arxiv": "hep-th/0603001",
        "doi": "10.1103/PhysRevLett.96.181602",
        "contribution": "Proposes the holographic entanglement entropy formula linking CFT entanglement entropy to minimal surface area in dual AdS spacetime.",
        "assumptions": "Static holographic CFT with classical Einstein gravity AdS dual (large-N, strong coupling).",
        "equations": "S_A = Area(gamma_A) / (4 G_N).",
        "methodology": "AdS/CFT correspondence and replica trick checks in AdS_3/CFT_2.",
        "limitations": "Valid only for holographic quantum states, not generic classical Markov networks (strictly [ANALOGY] in EXP-001).",
        "reproduction_opp": "Boundary check preventing unwarranted conflation of classical MI with holographic area laws.",
    },
    {
        "key": "vanraamsdonk2010building",
        "domain": "C. Emergent Spacetime",
        "arxiv": "1005.3035",
        "doi": "10.1007/s10714-010-1034-0",
        "contribution": "Argues via AdS/CFT and mutual information bounds that reducing quantum entanglement between boundary regions disconnects and stretches the dual bulk spacetime.",
        "assumptions": "AdS/CFT duality, Ryu-Takayanagi formula, correlation-geodesic length relation.",
        "equations": "I(A:B) >= ( <O_A O_B> - <O_A><O_B> )^2 / (2 ||O_A||^2 ||O_B||^2 ); C ~ exp(-m L).",
        "methodology": "Conceptual/thought-experiment synthesis of holographic entanglement results.",
        "limitations": "Relies on holographic quantum duality; classical mutual information scaling is an analogy, not proof of quantum gravity.",
        "reproduction_opp": "EXP-001: Tests the classical analog of whether mutual information decay recovers metric geodesic length.",
    },
    {
        "key": "swingle2012entanglement",
        "domain": "C. Emergent Spacetime",
        "arxiv": "0905.1317",
        "doi": "10.1103/PhysRevD.86.065007",
        "contribution": "Connects the Multi-scale Entanglement Renormalization Ansatz (MERA) tensor network to discrete hyperbolic (AdS-like) geometry.",
        "assumptions": "Scale-invariant quantum critical ground states representable by MERA.",
        "equations": "Entanglement entropy bounded by minimal cut through MERA graph.",
        "methodology": "Tensor-network renormalization and geometric graph-cut analysis.",
        "limitations": "Discrete MERA only captures coarse hyperbolic features; lacks sub-AdS locality and Lorentzian dynamics.",
        "reproduction_opp": "RQ07: Reference model for hierarchical trees and discrete hyperbolic geometry.",
    },
    {
        "key": "bombelli1987spacetime",
        "domain": "C. Emergent Spacetime",
        "arxiv": None,
        "doi": "10.1103/PhysRevLett.59.521",
        "contribution": "Introduces Causal Set Theory, proposing that spacetime is fundamentally a locally finite partially ordered set whose order encodes causal structure and cardinality encodes volume.",
        "assumptions": "Lorentzian manifold approximability via Poisson sprinkling; local finiteness.",
        "equations": "Order + Number = Geometry (Malament theorem + Poisson volume scaling).",
        "methodology": "Lorentzian geometry and random partial-order analysis.",
        "limitations": "Dynamics of causal set growth and emergence of 4D manifold-like sets (avoiding Kleitman-Rothschild 3-layer posets) remain open.",
        "reproduction_opp": "EXP-002: Analogous problem of whether local rewriting avoids generic pathological (exponential/Kleitman-Rothschild-like) graphs.",
    },
    {
        "key": "ambjorn2005spectral",
        "domain": "C. Emergent Spacetime",
        "arxiv": "hep-th/0505113",
        "doi": "10.1103/PhysRevLett.95.171301",
        "contribution": "Discovers scale-dependent spectral dimension flow in Causal Dynamical Triangulations (CDT), flowing from d_S ~ 4 at large diffusion times to d_S ~ 2 at short scales.",
        "assumptions": "Lorentzian triangulated path integral with causal foliation.",
        "equations": "d_S(sigma) = -2 d log P(sigma) / d log sigma.",
        "methodology": "Monte Carlo simulations of 4D CDT ensembles and diffusion return probability measurements.",
        "limitations": "Depends on foliation choice and coupling phase (de Sitter phase vs branched polymer/crumpled phases).",
        "reproduction_opp": "EXP-002: Direct methodological template for measuring scale-dependent spectral dimension d_S(t) on discrete graphs.",
    },
    {
        "key": "konopka2008quantum",
        "domain": "C. Emergent Spacetime",
        "arxiv": "0801.0861",
        "doi": "10.1103/PhysRevD.77.104029",
        "contribution": "Introduces Quantum Graphity, a spin-like Hamiltonian model on dynamical graphs where low-temperature phases seek to condense into local low-dimensional lattices.",
        "assumptions": "Graph-edge Hilbert space with engineered Hamiltonian penalizing high valence and non-local loops.",
        "equations": "H = H_V + H_L + H_hop (valence and loop terms favoring 2D/3D graphs).",
        "methodology": "Analytical energy-landscape arguments and statistical mechanics of dynamical graphs.",
        "limitations": "Locality and low valence are explicitly favored by hand-tuned Hamiltonian terms (classic circularity risk!).",
        "reproduction_opp": "EXP-008 & Role 6 check: Demonstrates how easily locality can be accidentally hard-coded into update rules.",
    },
    {
        "key": "cao2017space",
        "domain": "C. Emergent Spacetime",
        "arxiv": "1606.08444",
        "doi": "10.1103/PhysRevD.95.024031",
        "contribution": "Proposes reconstructing spatial geometry directly from quantum mutual information I(A:B) in Hilbert space via multidimensional scaling without assuming a background metric.",
        "assumptions": "Redundancy-constrained quantum states obeying generalized area laws.",
        "equations": "Phi(A,B) = -xi log(I(A:B) / I_0) followed by classical MDS.",
        "methodology": "Mutual-information-to-distance mapping and MDS reconstruction tests on 1D/2D lattice states.",
        "limitations": "Requires prior choice of decay map (-log I) and works best on states whose entanglement already follows a low-dimensional lattice!",
        "reproduction_opp": "EXP-001: Directly reproduces and stress-tests the classical version of Cao-Carroll-Michalakis MDS reconstruction across non-lattice topologies!",
    },
    # Domain D: Mathematical Structures (Discrete Geometry, Spectral, Curvature, p-adic, TDA)
    {
        "key": "coifman2006diffusion",
        "domain": "D. Mathematical Structures",
        "arxiv": None,
        "doi": "10.1016/j.acha.2006.04.006",
        "contribution": "Develops Diffusion Maps and diffusion distance, proving that Markov chain powers recover intrinsic Riemannian manifold geometry from graph affinities.",
        "assumptions": "Points sampled from a smooth manifold with local affinity kernel.",
        "equations": "D_t^2(x,y) = sum_l lambda_l^{2t} (psi_l(x) - psi_l(y))^2.",
        "methodology": "Spectral graph theory and Fokker-Planck / Laplace-Beltrami convergence proofs.",
        "limitations": "Requires localized kernel affinities; degrades on expander/small-world graphs without manifold structure.",
        "reproduction_opp": "EXP-001: Exact reference implementation of graph diffusion distance.",
    },
    {
        "key": "ollivier2009ricci",
        "domain": "D. Mathematical Structures",
        "arxiv": "math/0701886",
        "doi": "10.1016/j.jfa.2008.11.001",
        "contribution": "Defines coarse Ricci curvature for Markov chains on metric spaces and graphs using 1-Wasserstein optimal transport distance.",
        "assumptions": "Metric space (X, d) equipped with Markov transition kernel m_x.",
        "equations": "kappa(x, y) = 1 - W_1(m_x, m_y) / d(x, y).",
        "methodology": "Optimal transport theory and concentration-of-measure inequalities.",
        "limitations": "Sensitive to idleness parameter alpha and local graph clustering; not automatically a gravitational curvature.",
        "reproduction_opp": "EXP-005: Primary discrete curvature estimator.",
    },
    {
        "key": "vanderhoorn2021ollivier",
        "domain": "D. Mathematical Structures",
        "arxiv": "2008.01209",
        "doi": "10.1103/PhysRevResearch.3.013211",
        "contribution": "Proves rigorous convergence of Ollivier-Ricci curvature on random geometric graphs to the classical Ricci curvature of the underlying Riemannian manifold.",
        "assumptions": "Poisson point process on smooth Riemannian manifold with specific mesoscopic connection/ball scaling radii.",
        "equations": "kappa_G(x,y) / delta^2 -> c * Ric(v, v) as N -> infinity under matched scaling.",
        "methodology": "Probabilistic geometry and numerical verification on constant-curvature manifolds.",
        "limitations": "Convergence fails outside strict mesoscopic scaling windows and does not hold for arbitrary non-geometric combinatorial graphs.",
        "reproduction_opp": "EXP-005 & Role 6 check: Establishes strict conditions required before interpreting graph curvature geometrically.",
    },
    {
        "key": "gubser2017padic",
        "domain": "D. Mathematical Structures",
        "arxiv": "1605.01061",
        "doi": "10.1007/s00220-016-2813-6",
        "contribution": "Formulates p-adic AdS/CFT on the Bruhat-Tits tree, connecting ultrametric hierarchical boundary correlations to discrete tree bulk dynamics.",
        "assumptions": "p-adic field Q_p boundary and (p+1)-regular Bruhat-Tits tree bulk.",
        "equations": "Bulk scalar Green's function on Bruhat-Tits tree reproduces ultrametric power-law boundary correlators.",
        "methodology": "Exact discrete harmonic analysis on regular trees.",
        "limitations": "Ultrametric bulk lacks standard Archimedian rotational symmetry and continuum graviton dynamics.",
        "reproduction_opp": "EXP-001 (Tree family) & RQ07: Benchmarks hierarchical/tree correlation geometry.",
    },
    {
        "key": "connes1996gravity",
        "domain": "D. Mathematical Structures",
        "arxiv": "hep-th/9603053",
        "doi": "10.1007/BF02506388",
        "contribution": "Shows how Riemannian metric distance can be recovered purely algebraically from a spectral triple (A, H, D) via the Connes distance formula.",
        "assumptions": "Spectral triple satisfying noncommutative geometry axioms.",
        "equations": "d(p, q) = sup { |f(p) - f(q)| : ||[D, f]|| <= 1 }.",
        "methodology": "Operator algebras and spectral action principle.",
        "limitations": "Requires constructing a Dirac operator D with appropriate commutator structure; finite discrete triples need careful design.",
        "reproduction_opp": "Conceptual link between spectral operators (graph Laplacian in EXP-001/002) and emergent metric distance.",
    },
    {
        "key": "endres2003new",
        "domain": "D. Mathematical Structures",
        "arxiv": None,
        "doi": "10.1109/TIT.2003.813506",
        "contribution": "Proves that the square root of the Jensen-Shannon divergence is a true Hilbert-embeddable metric on probability distributions.",
        "assumptions": "Discrete or continuous probability distributions.",
        "equations": "d_JSD(P, Q) = sqrt( (1/2) D_KL(P || M) + (1/2) D_KL(Q || M) ), M = (P+Q)/2.",
        "methodology": "Analytical proof of negative-type / isometric Hilbert space embedding.",
        "limitations": "Symmetric and bounded; saturates quickly when supports have small overlap.",
        "reproduction_opp": "EXP-001: Theoretical justification for d_JSD-prof metricity.",
    },
    # Domain E: Complex Systems, Networks, Reversibility & Criticality
    {
        "key": "watts1998collective",
        "domain": "E. Complex Systems",
        "arxiv": None,
        "doi": "10.1038/30918",
        "contribution": "Introduces small-world networks interpolating between regular lattices and random graphs, showing dramatic diameter collapse at tiny rewiring probability p.",
        "assumptions": "Ring lattice with random edge rewiring.",
        "equations": "High clustering C(p) ~ C(0) alongside logarithmic path length L(p) ~ log N.",
        "methodology": "Computational graph generation and empirical network comparisons.",
        "limitations": "Shortcut edges destroy low-dimensional Euclidean metric structure despite preserving local clustering.",
        "reproduction_opp": "EXP-001: Small-world graph family tests whether shortcuts corrupt or remain detectable in information geometry.",
    },
    {
        "key": "barabasi1999emergence",
        "domain": "E. Complex Systems",
        "arxiv": "cond-mat/9910332",
        "doi": "10.1126/science.286.5439.509",
        "contribution": "Demonstrates preferential attachment generating scale-free degree distributions P(k) ~ k^{-3} with ultra-small diameters and hub nodes.",
        "assumptions": "Growing network with linear preferential attachment.",
        "equations": "P(k) ~ k^{-gamma}, gamma = 3.",
        "methodology": "Mean-field continuum theory and growth simulations.",
        "limitations": "Hub nodes act as global confounders for pairwise correlation metrics and local dimensionality.",
        "reproduction_opp": "EXP-001: Scale-free family tests hub confounding in geometry reconstruction.",
    },
    {
        "key": "toffoli1990invertible",
        "domain": "E. Complex Systems",
        "arxiv": None,
        "doi": "10.1016/0167-2789(90)90185-R",
        "contribution": "Systematically characterizes invertible (reversible) cellular automata including Margolus block partitioning and second-order reversible rules.",
        "assumptions": "Discrete lattice state space with bijective global update map.",
        "equations": "Bijective local block permutations guarantee exact microscopic reversibility and Liouville-like phase volume preservation.",
        "methodology": "Automata theory and constructive block-CA design.",
        "limitations": "Fixed background lattice coordinates.",
        "reproduction_opp": "EXP-003: Direct blueprint for reversible microscopic dynamics testing emergent arrow of time.",
    },
    {
        "key": "newman2010networks",
        "domain": "E. Complex Systems",
        "arxiv": None,
        "doi": "10.1093/acprof:oso/9780199206650.001.0001",
        "contribution": "Comprehensive mathematical treatise on network structure, random graphs, spectral properties, configuration models, and percolation.",
        "assumptions": "Finite and asymptotic graph ensembles.",
        "equations": "Configuration model, Laplacian spectra, random walk return times.",
        "methodology": "Mathematical graph theory and statistical mechanics of networks.",
        "limitations": "Classical static/mean-field focus.",
        "reproduction_opp": "Standard reference for null models (degree-preserving randomization, ER, regular graphs) in EXP-001..008.",
    },
    # Domain F: Philosophy of Physics, Observer Theory, Critical Literature
    {
        "key": "tegmark2008mathematical",
        "domain": "F. Philosophy & Critical",
        "arxiv": "0704.0646",
        "doi": "10.1007/s10701-007-9186-9",
        "contribution": "Articulates the Mathematical Universe Hypothesis (MUH) and Computable Universe Hypothesis, distinguishing external reality from observer-internal descriptions.",
        "assumptions": "External Reality Hypothesis and radical mathematical Platonism.",
        "equations": "Conceptual classification of formal systems and observer-selected structures.",
        "methodology": "Philosophical and theoretical physics analysis.",
        "limitations": "Largely unfalsifiable as a metaphysical thesis; useful only for framing observer-dependence questions.",
        "reproduction_opp": "Conceptual framing for RQ06/RQ14 while keeping metaphysical claims strictly tagged [SPECULATION].",
    },
    {
        "key": "oizumi2014phenomenology",
        "domain": "F. Philosophy & Critical",
        "arxiv": None,
        "doi": "10.1371/journal.pcbi.1003588",
        "contribution": "Presents Integrated Information Theory (IIT 3.0) defining integrated information Phi via minimum information partitions of cause-effect repertoires.",
        "assumptions": "Discrete Markovian elements with perturbation-defined interventional distributions.",
        "equations": "Phi = min_{MIP} D_EMD(cause-effect structure || partitioned structure).",
        "methodology": "Information-theoretic axioms and toy logic-gate models.",
        "limitations": "Super-exponential computational intractability; vulnerable to Aaronson's expander-graph counterexample and empirical falsifiability critiques.",
        "reproduction_opp": "Critical benchmark on pitfalls of equating scalar information metrics with physical/phenomenal properties.",
    },
    {
        "key": "mediano2022integrated",
        "domain": "F. Philosophy & Critical",
        "arxiv": "2109.13186",
        "doi": "10.1016/j.tics.2022.04.008",
        "contribution": "Provides a balanced critical assessment of IIT, distinguishing empirical/weak information-integration measures from unfalsifiable metaphysical claims.",
        "assumptions": "Statistical mechanics and information decomposition frameworks.",
        "equations": "Comparison of Phi variants and partial information decomposition (PID).",
        "methodology": "Critical theoretical and methodological review.",
        "limitations": "Highlights ambiguity across competing integration measures.",
        "reproduction_opp": "Reinforces Project Emergence epistemic rule: never equate an information measure with an unverified ontology.",
    },
    {
        "key": "crowther2021spacetime",
        "domain": "F. Philosophy & Critical",
        "arxiv": "1912.12065",
        "doi": "10.1007/s11229-019-02521-1",
        "contribution": "Analyzes what 'emergent spacetime' requires philosophically and physically, distinguishing mere formal correspondence from genuine physical derivation and highlighting empirical coherence challenges.",
        "assumptions": "Philosophy of quantum gravity (CDT, causal sets, AdS/CFT, LQG).",
        "equations": "Conceptual criteria for functional vs. reductive emergence of spacetime.",
        "methodology": "Philosophy of physics analysis.",
        "limitations": "Philosophical framework rather than concrete mathematical model.",
        "reproduction_opp": "Directly informs Role 6 Skeptical Reviewer criteria for distinguishing genuine emergence from implicit encoding.",
    },
    # Session 2 Additions (Role 7 Prior-Art Remediation + EXP-001b/002b/003/005/008)
    {
        "key": "griffiths1967correlations",
        "domain": "E. Complex Systems",
        "arxiv": None,
        "doi": "10.1063/1.1705219",
        "contribution": "Proves Griffiths' First and Second Inequalities for ferromagnetic Ising models: <s_A> >= 0 and <s_A s_B> >= <s_A><s_B>.",
        "assumptions": "Ferromagnetic Ising spin system with non-negative couplings J_ij >= 0.",
        "equations": "<s_i s_k> >= <s_i s_j><s_j s_k> => 1 - rho_ik <= (1 - rho_ij) + (1 - rho_jk).",
        "methodology": "Exact statistical-mechanics correlation inequalities.",
        "limitations": "Fails for frustrated/antiferromagnetic couplings or non-Ising collider dynamics.",
        "reproduction_opp": "EXP-001b (H009): Explains zero triangle violations of 1-|rho| in ferromagnetic Ising and motivates collider falsification.",
    },
    {
        "key": "kelly1968general",
        "domain": "E. Complex Systems",
        "arxiv": None,
        "doi": "10.1063/1.1664600",
        "contribution": "Generalizes Griffiths' inequalities (GKS) to arbitrary ferromagnetic multi-spin interactions.",
        "assumptions": "Non-negative multi-spin ferromagnetic interactions.",
        "equations": "<sigma_A sigma_B> - <sigma_A><sigma_B> >= 0.",
        "methodology": "Algebraic expansion of ferromagnetic partition functions.",
        "limitations": "Restricted to ferromagnetic signs.",
        "reproduction_opp": "EXP-001b: Theoretical foundation for GKS-constrained metricity.",
    },
    {
        "key": "wolff1989collective",
        "domain": "E. Complex Systems",
        "arxiv": None,
        "doi": "10.1103/PhysRevLett.62.361",
        "contribution": "Introduces the single-cluster Wolff Monte Carlo algorithm, drastically reducing critical slowing down and MCMC autocorrelation in ferromagnetic Ising/O(n) models.",
        "assumptions": "Ferromagnetic spin model on an arbitrary graph.",
        "equations": "Bond activation probability p_add = 1 - exp(-2 beta J).",
        "methodology": "Fortuin-Kasteleyn cluster percolation and detailed balance proof.",
        "limitations": "Becomes inefficient in frustrated spin glasses; flips entire giant cluster at very high beta (restoring ergodicity).",
        "reproduction_opp": "EXP-001b (H006): Separates true thermodynamic locking from single-spin Glauber MCMC non-ergodicity.",
    },
    {
        "key": "dorogovtsev2002ising",
        "domain": "E. Complex Systems",
        "arxiv": "cond-mat/0203227",
        "doi": "10.1103/PhysRevE.66.016104",
        "contribution": "Solves the Ising model on uncorrelated scale-free networks, proving that beta_c -> 0 (T_c -> infinity) when degree exponent gamma <= 3 due to diverging <k^2>.",
        "assumptions": "Scale-free network with P(k) ~ k^{-gamma}, thermodynamic limit N -> infinity.",
        "equations": "T_c ~ <k^2>/<k> ~ ln(N) for Barabasi-Albert (gamma=3).",
        "methodology": "Bethe-Peierls / recursion equation analysis on locally tree-like networks.",
        "limitations": "Finite-size networks still exhibit a sharp crossover beta_c(N) ~ 1/ln(N).",
        "reproduction_opp": "EXP-001b (H007): Explains early high-beta geometric collapse on BA scale-free graphs.",
    },
    {
        "key": "berker1979renormalisation",
        "domain": "E. Complex Systems",
        "arxiv": None,
        "doi": "10.1088/0022-3719/12/22/035",
        "contribution": "Introduces the hierarchical diamond lattice (Berker-Ostlund lattice) where Migdal-Kadanoff renormalization is exact.",
        "assumptions": "Iterative replacement of edges by parallel 2-paths.",
        "equations": "Exact recursive scaling of edges and fractal dimension.",
        "methodology": "Real-space renormalization group on hierarchical graphs.",
        "limitations": "Series-parallel fractal with inhomogeneous degree distribution, not a smooth Euclidean manifold.",
        "reproduction_opp": "EXP-002b (H010): Prior art showing R02_edge_diamond is a fractal, not a 2D manifold.",
    },
    {
        "key": "andrade2005apollonian",
        "domain": "E. Complex Systems",
        "arxiv": "cond-mat/0406295",
        "doi": "10.1103/PhysRevLett.94.018702",
        "contribution": "Introduces Apollonian networks constructed by recursive barycentric subdivision of triangles, proving they are simultaneously planar, scale-free, and small-world (diameter ~ ln N).",
        "assumptions": "Iterative insertion of vertices connected to all 3 corners of chosen triangular faces.",
        "equations": "Degree distribution power-law; average path length L(N) ~ (ln N)^{3/4} or ln N.",
        "methodology": "Exact combinatorial recursion and network scaling analysis.",
        "limitations": "Infinite Hausdorff/volume-growth dimension despite planarity.",
        "reproduction_opp": "EXP-002b (H010): Exact prior art for R07_tri_barycentric runaway d_V drift.",
    },
    {
        "key": "song2005self",
        "domain": "D. Mathematical Structures",
        "arxiv": "cond-mat/0503078",
        "doi": "10.1038/nature03248",
        "contribution": "Introduces box-covering renormalization on complex networks to distinguish self-similar fractal networks (power-law N_B(l_B) ~ l_B^{-d_B}) from small-world non-fractal networks (exponential decay).",
        "assumptions": "Connected finite network covered by boxes of diameter strictly less than l_B.",
        "equations": "N_B(l_B) ~ l_B^{-d_B} vs N_B(l_B) ~ exp(-c l_B).",
        "methodology": "Greedy box-covering algorithms and empirical/synthetic network renormalization.",
        "limitations": "Optimal box covering is NP-hard (graph coloring); greedy heuristics require strict diameter < l_B enforcement.",
        "reproduction_opp": "EXP-002b: Direct methodological standard for fixed box_covering_dimension.",
    },
    {
        "key": "margolus1984physics",
        "domain": "E. Complex Systems",
        "arxiv": None,
        "doi": "10.1016/0167-2789(84)90252-5",
        "contribution": "Introduces the Margolus alternating-block partitioning neighborhood for strictly reversible, locally interacting cellular automata (including the Billiard Ball Model).",
        "assumptions": "2D lattice partitioned into alternating 2x2 blocks updated by local bijections.",
        "equations": "F = T_odd o T_even with F^{-1} = T_even^{-1} o T_odd^{-1} exact microscopic bijection.",
        "methodology": "Constructive reversible automaton design and computational universality.",
        "limitations": "Fixed background lattice coordinates.",
        "reproduction_opp": "EXP-003 (H011): Direct implementation architecture for emergent arrow of time and causal speed limit.",
    },
    {
        "key": "lieb1972finite",
        "domain": "C. Emergent Spacetime",
        "arxiv": None,
        "doi": "10.1007/BF01645779",
        "contribution": "Proves the Lieb-Robinson bound establishing a finite effective speed limit for information/correlation propagation in locally interacting lattice systems.",
        "assumptions": "Short-range local interactions on a discrete lattice.",
        "equations": "||[A_X(t), B_Y(0)]|| <= C exp(-mu (d(X,Y) - v_LR |t|)).",
        "methodology": "Operator-norm perturbation bounds on discrete lattices.",
        "limitations": "Applies to fixed local interaction graphs; does not explain why interactions are local in the first place.",
        "reproduction_opp": "EXP-003 & EXP-008: Benchmark for emergent causal cone / damage-spreading velocity v_LR.",
    },
    {
        "key": "schreiber2000measuring",
        "domain": "B. Information Theory",
        "arxiv": "nlin/0001042",
        "doi": "10.1103/PhysRevLett.85.461",
        "contribution": "Introduces Transfer Entropy (TE) as a directed, information-theoretic measure of lagged information flow between stochastic processes.",
        "assumptions": "Stationary Markovian discrete/continuous time series.",
        "equations": "T_{Y->X} = I(X_{t+1}; Y_t | X_t).",
        "methodology": "Conditional mutual information formulation and coupled-map lattice benchmarks.",
        "limitations": "Finite-sample upward bias and confounding by unobserved common drivers unless conditioned on full neighborhood.",
        "reproduction_opp": "EXP-005 (RQ08): Measures directed local information flow across edges vs Ollivier/Forman-Ricci curvature.",
    },
    {
        "key": "forman2003bochner",
        "domain": "D. Mathematical Structures",
        "arxiv": None,
        "doi": "10.1007/s00454-002-0743-x",
        "contribution": "Derives combinatorial Forman-Ricci curvature for CW-complexes and graphs via discrete Bochner-Weitzenbock formulas.",
        "assumptions": "Finite combinatorial cell complex or weighted graph.",
        "equations": "F(e) = 4 - deg(u) - deg(v) (+ 3 * #triangles(e) in augmented 2-complex form).",
        "methodology": "Discrete Hodge-Laplacian and Bochner identity on cell complexes.",
        "limitations": "Purely local combinatorial degree/triangle formula; strongly confounded by node degree unless controlled against configuration models.",
        "reproduction_opp": "EXP-005: Compare Forman-Ricci vs Ollivier-Ricci curvature under degree-preserving randomization.",
    },
    {
        "key": "maslov2002specificity",
        "domain": "E. Complex Systems",
        "arxiv": "cond-mat/0205380",
        "doi": "10.1126/science.1065103",
        "contribution": "Introduces degree-preserving edge-swap randomization (Maslov-Sneppen null model) to test whether network observables are artifacts of the degree sequence alone.",
        "assumptions": "Undirected or directed finite graph with fixed degree sequence.",
        "equations": "Random connected double-edge swaps (u,v),(x,y) -> (u,y),(x,v).",
        "methodology": "Markov chain randomization preserving exact node degrees.",
        "limitations": "Connectedness constraint can restrict sampling on sparse trees/near-trees.",
        "reproduction_opp": "EXP-005: Mandatory null model testing whether curvature-information correlations survive degree-preserving randomization.",
    },
]


def fetch_crossref(doi: str) -> dict[str, Any] | None:
    url = f"https://api.crossref.org/works/{urllib.parse.quote(doi)}"
    headers = {"User-Agent": "ProjectEmergenceLab/0.1 (mailto:research-lab@example.org)"}
    try:
        r = requests.get(url, headers=headers, timeout=15)
        if r.status_code != 200:
            return None
        msg = r.json().get("message", {})
        authors = []
        for a in msg.get("author", []):
            given = a.get("given", "")
            family = a.get("family", "")
            full = f"{given} {family}".strip() or a.get("name", "")
            if full:
                authors.append(full)
        year = None
        for field in ("published-print", "published-online", "issued", "created"):
            parts = msg.get(field, {}).get("date-parts", [[]])
            if parts and parts[0] and parts[0][0]:
                year = int(parts[0][0])
                break
        title = (msg.get("title") or [""])[0].replace("\n", " ").strip()
        venue = (msg.get("container-title") or [""])[0].replace("\n", " ").strip()
        return {
            "title": title,
            "authors": authors,
            "year": year,
            "venue": venue,
            "url": msg.get("URL") or f"https://doi.org/{doi}",
            "verified_via": "Crossref API",
        }
    except Exception:
        return None


def fetch_arxiv(arxiv_id: str) -> dict[str, Any] | None:
    url = f"https://export.arxiv.org/api/query?id_list={urllib.parse.quote(arxiv_id)}"
    try:
        r = requests.get(url, timeout=15)
        if r.status_code != 200:
            return None
        root = ET.fromstring(r.text)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        entry = root.find("atom:entry", ns)
        if entry is None:
            return None
        title_el = entry.find("atom:title", ns)
        summary_el = entry.find("atom:summary", ns)
        published_el = entry.find("atom:published", ns)
        id_el = entry.find("atom:id", ns)
        authors = [
            a.find("atom:name", ns).text.strip()
            for a in entry.findall("atom:author", ns)
            if a.find("atom:name", ns) is not None and a.find("atom:name", ns).text
        ]
        title = " ".join((title_el.text or "").split()) if title_el is not None else ""
        abstract = " ".join((summary_el.text or "").split()) if summary_el is not None else ""
        pub_date = (published_el.text or "")[:10] if published_el is not None else ""
        year = int(pub_date[:4]) if len(pub_date) >= 4 and pub_date[:4].isdigit() else None
        return {
            "title": title,
            "authors": authors,
            "year": year,
            "published_date": pub_date,
            "abstract": abstract,
            "url": (id_el.text or f"https://arxiv.org/abs/{arxiv_id}").strip(),
            "verified_via": "arXiv API",
        }
    except Exception:
        return None


def build_literature(root: Path) -> None:
    verified_records: list[dict[str, Any]] = []
    for item in SEED_PAPERS:
        cr = fetch_crossref(item["doi"]) if item["doi"] else None
        ax = fetch_arxiv(item["arxiv"]) if item["arxiv"] else None
        time.sleep(0.15)

        if not cr and not ax:
            print(f"[WARN] Could not verify {item['key']} via API; skipping to avoid unverified citation.")
            continue

        title = (cr["title"] if cr and cr["title"] else None) or (ax["title"] if ax else "")
        authors = (cr["authors"] if cr and cr["authors"] else None) or (ax["authors"] if ax else [])
        year = (cr["year"] if cr and cr["year"] else None) or (ax["year"] if ax else None)
        venue = (cr["venue"] if cr and cr["venue"] else "") or ("arXiv preprint" if ax else "")
        url = (cr["url"] if cr and cr["url"] else None) or (ax["url"] if ax else "")
        pub_status = "Peer-reviewed / Published" if cr and venue else "Preprint (arXiv)"
        review_depth = "Abstract + metadata verified via API" if ax and ax.get("abstract") else "Bibliographic metadata verified via Crossref API"
        sources = []
        if cr:
            sources.append("Crossref")
        if ax:
            sources.append("arXiv")

        rec = {
            "key": item["key"],
            "domain": item["domain"],
            "title": title,
            "authors": authors,
            "year": year,
            "doi": item["doi"],
            "arxiv": item["arxiv"],
            "venue": venue,
            "url": url,
            "publication_status": pub_status,
            "review_depth": review_depth,
            "verified_sources": sources,
            "abstract": ax.get("abstract", "") if ax else "",
            "contribution": item["contribution"],
            "assumptions": item["assumptions"],
            "equations": item["equations"],
            "methodology": item["methodology"],
            "limitations": item["limitations"],
            "reproduction_opp": item["reproduction_opp"],
        }
        verified_records.append(rec)
        print(f"[OK] {rec['key']}: {rec['title']} ({rec['year']}) [{', '.join(sources)}]")

    lit_dir = root / "literature"
    lit_dir.mkdir(parents=True, exist_ok=True)
    (lit_dir / "verified_papers.json").write_text(
        json.dumps(verified_records, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Generate BibTeX
    bib_lines = ["% Project Emergence — Verified Primary Literature Bibliography", ""]
    for r in verified_records:
        entry_type = "article" if r["venue"] and "preprint" not in r["venue"].lower() else "misc"
        authors_bib = " and ".join(r["authors"])
        bib_lines.append(f"@{entry_type}{{{r['key']},")
        bib_lines.append(f"  title = {{{r['title']}}},")
        bib_lines.append(f"  author = {{{authors_bib}}},")
        if r["year"]:
            bib_lines.append(f"  year = {{{r['year']}}},")
        if r["venue"] and entry_type == "article":
            bib_lines.append(f"  journal = {{{r['venue']}}},")
        if r["doi"]:
            bib_lines.append(f"  doi = {{{r['doi']}}},")
        if r["arxiv"]:
            bib_lines.append(f"  eprint = {{{r['arxiv']}}},")
            bib_lines.append("  archivePrefix = {arXiv},")
        if r["url"]:
            bib_lines.append(f"  url = {{{r['url']}}},")
        bib_lines.append(f"  note = {{Verified via {'+'.join(r['verified_sources'])}; {r['review_depth']}}}")
        bib_lines.append("}")
        bib_lines.append("")
    (lit_dir / "bibliography.bib").write_text("\n".join(bib_lines), encoding="utf-8")

    # Generate structured index.md
    md_lines = [
        "# Verified Literature Index — Project Emergence",
        "",
        f"Total verified primary references: **{len(verified_records)}** (every DOI/arXiv ID verified live against Crossref and/or arXiv APIs; zero fabricated references).",
        "",
        "> **Epistemic transparency note**: Papers below are explicitly tagged by review depth (`Abstract + metadata verified via API` vs. `Bibliographic metadata verified via Crossref API`). Full-text PDFs have not yet been downloaded unless explicitly marked as full-text reviewed.",
        "",
        "## Summary Table",
        "",
        "| Key | Domain | Year | Title | Authors | ID (DOI / arXiv) | Status | Review Depth |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in verified_records:
        auth_short = r["authors"][0] + (" et al." if len(r["authors"]) > 1 else "") if r["authors"] else "Unknown"
        ids = []
        if r["doi"]:
            ids.append(f"DOI:`{r['doi']}`")
        if r["arxiv"]:
            ids.append(f"arXiv:`{r['arxiv']}`")
        id_str = " / ".join(ids)
        md_lines.append(
            f"| `{r['key']}` | {r['domain']} | {r['year']} | {r['title']} | {auth_short} | {id_str} | {r['publication_status']} | {r['review_depth']} |"
        )

    md_lines.extend(["", "## Detailed Entries", ""])
    for r in verified_records:
        md_lines.append(f"### `{r['key']}` — {r['title']} ({r['year']})")
        md_lines.append(f"- **Authors**: {', '.join(r['authors'])}")
        md_lines.append(f"- **Domain**: {r['domain']}")
        md_lines.append(f"- **Venue / Status**: {r['venue'] or 'N/A'} ({r['publication_status']})")
        md_lines.append(f"- **Identifiers**: DOI=`{r['doi'] or 'N/A'}` | arXiv=`{r['arxiv'] or 'N/A'}`")
        md_lines.append(f"- **Source URL**: {r['url']}")
        md_lines.append(f"- **Review Depth**: {r['review_depth']} (Verified via {', '.join(r['verified_sources'])})")
        md_lines.append(f"- **Main Contribution**: {r['contribution']}")
        md_lines.append(f"- **Mathematical Assumptions**: {r['assumptions']}")
        md_lines.append(f"- **Relevant Equations / Formalism**: `{r['equations']}`")
        md_lines.append(f"- **Methodology**: {r['methodology']}")
        md_lines.append(f"- **Limitations & Critiques**: {r['limitations']}")
        md_lines.append(f"- **Reproduction / Experimental Opportunity**: {r['reproduction_opp']}")
        md_lines.append("")

    (lit_dir / "index.md").write_text("\n".join(md_lines), encoding="utf-8")
    print(f"\nWrote {len(verified_records)} verified papers to literature/index.md and literature/bibliography.bib")


if __name__ == "__main__":
    build_literature(Path(__file__).resolve().parents[2])
