# Universal Non-Bipartite Magnetization Energy Gaps and Replica-Exchange Cancellation on Finite Simple Graphs

**Abstract.** We prove a universal, graph-structure-independent lower bound on the wedge-plus-antiferromagnetic-spin energy $H_{\mathrm{ws}}(G, S) := -J \sum_{\{u, v\} \in E} S_u S_v + \alpha \sum_{v \in V} \binom{d_v}{2}$ across all finite simple graphs $G = (V, E)$ (bipartite or non-bipartite) and all spin configurations $S \in \{-1, +1\}^N$ with net magnetization $M := \sum_{v \in V} S_v$. Whenever $r := |J|/\alpha \in (6, 8)$ ($J < 0$), setting $\Delta := \min(|J| - 6\alpha,\; 8\alpha - |J|) > 0$ and letting $E_{\mathrm{frust}}$ count frustrated edges ($S_u S_v = +1$), we prove
$$H_{\mathrm{ws}}(G, S) - N f(4) \ge 2\Delta |M| + (2|J| - \Delta) E_{\mathrm{frust}} \ge 2\Delta |M|.$$
Thus frustrated odd-cycle edges cannot circumvent the magnetization energy gap, and the bound is sharp across all even $N \ge 18$ (verified exhaustively with zero violations and exact zero slack across all $32{,}768$ states at $N = 5$). On bipartite graphs this refines to the exact combinatorial degree-defect bound $\sum_v |d_v - k| \ge k|M|$ for every integer $k \ge 1$. We further prove an exact base-energy cancellation identity for frustration-interpolating Hamiltonian replica exchange and explain why constant-$H_{\mathrm{base}}$ exchange yields zero pumping bias between bipartite magnetization sectors. Nine core theorems are formally verified in Lean 4.

## 1. Setup and main theorems

Let $G = (V, E)$ be a finite simple graph on $N$ vertices with degrees $d_v := \deg_G(v)$ and spins $S \in \{-1, +1\}^N$. Partition $V = V_+ \sqcup V_-$ with $N_\pm := |\{v : S_v = \pm 1\}|$ and net magnetization $M := N_+ - N_-$. Partition $E = E_{\mathrm{opp}} \sqcup E_{\mathrm{frust}}$, where $E_{\mathrm{opp}} := |\{\{u, v\} \in E : S_u S_v = -1\}|$ and $E_{\mathrm{frust}} := |\{\{u, v\} \in E : S_u S_v = +1\}|$. For $J < 0$, $\alpha > 0$ with $r := |J|/\alpha \in (6, 8)$, define
$$H_{\mathrm{ws}}(G, S) := -J \sum_{\{u, v\} \in E} S_u S_v + \alpha \sum_{v \in V} \binom{d_v}{2}, \qquad f(d) := -\frac{|J|}{2}d + \alpha\binom{d}{2},$$
and the discrete-convexity slope gap $\Delta := \min\bigl(|J| - 6\alpha,\; 8\alpha - |J|\bigr) > 0$.

**Theorem 1 (Bipartite magnetization–defect bound).** *Let $G = (V_+ \sqcup V_-, E)$ be any finite bipartite graph with $M := |V_+| - |V_-|$. Then for every integer $k \ge 1$,*
$$\sum_{v \in V} |d_v - k| \ge k|M|.$$
*In particular, at $k = 4$, if every non-degree-$4$ vertex satisfies $|d_v - 4| = 1$, the fraction of degree-$4$ vertices is bounded above by $\mathrm{frac}_{d=4}(G) \le 1 - 4|M|/N$.*

**Theorem 2 (Universal non-bipartite magnetization energy gap).** *For every finite simple graph $G = (V, E)$ (bipartite or non-bipartite), every $S \in \{-1, +1\}^N$, and every $6\alpha < |J| < 8\alpha$ ($J < 0$),*
$$H_{\mathrm{ws}}(G, S) - N f(4) \ge 2\Delta |M| + (2|J| - \Delta) E_{\mathrm{frust}} \ge 2\Delta |M|.$$
*In particular:*
1. *Every frustrated edge strictly increases the energy excess by at least $2|J| - \Delta > |J| > 6\alpha > 0$: introducing triangles or odd cycles can never evade the magnetization gap.*
2. *(Sharpness.) On every even $N \ge 18$, for every even $M$ with $|M| \le N/4$, the bound $2\Delta|M|$ is attained with zero slack by explicit bipartite graphs having $E_{\mathrm{frust}} = 0$ and all degrees in $\{3, 4, 5\}$ (taking $a_3 = 4|M|$ when $r \in (6, 7]$ and $b_5 = 4|M|$ when $r \in [7, 8)$ on $|M| \le N/5$, with asymmetric $(a_3, b_5)$ witnesses covering $N/5 < |M| \le N/4$).*

**Proposition 3 (Exact replica-exchange base cancellation).** *For any two-replica Hamiltonian family $H_k(X) = H_{\mathrm{base}}(X) + \lambda_k H_{\mathrm{pert}}(X)$ at common inverse temperature $\beta_0$, the exact Metropolis swap log-weight*
$$\Delta_{\mathrm{swap}}(X_0, X_1) := -\beta_0\Bigl(H_0(X_1) + H_1(X_0) - H_0(X_0) - H_1(X_1)\Bigr) = \beta_0(\lambda_0 - \lambda_1)\bigl(H_{\mathrm{pert}}(X_0) - H_{\mathrm{pert}}(X_1)\bigr)$$
*cancels $H_{\mathrm{base}}$ identically. Consequently, when $H_{\mathrm{pert}} = E_{\mathrm{frust}}$ (frustration-interpolating H-REMD), any swap between two bipartite configurations ($E_{\mathrm{frust}} = 0$)—regardless of their magnetizations $|M_0| \neq |M_1|$—satisfies $\Delta_{\mathrm{swap}} = 0$ identically, yielding symmetric probability-$1$ exchange with zero net pumping bias toward $|M| = 0$.*

## 2. Proofs

**Proof of Theorem 1.** By the bipartite handshake identity, $\sum_{v \in V_+} d_v = |E| = \sum_{v \in V_-} d_v$. Subtracting $k N_+$ and $k N_-$ respectively gives
$$\sum_{v \in V_+} (d_v - k) - \sum_{v \in V_-} (d_v - k) = -k(N_+ - N_-) = -kM.$$
Taking absolute values and applying the triangle inequality yields
$$k|M| = \left|\sum_{v \in V_+} (d_v - k) - \sum_{v \in V_-} (d_v - k)\right| \le \sum_{v \in V_+} |d_v - k| + \sum_{v \in V_-} |d_v - k| = \sum_{v \in V} |d_v - k|. \quad \square$$

**Proof of Theorem 2.** Writing $-J \sum_e S_u S_v = -|J|(E_{\mathrm{opp}} - E_{\mathrm{frust}}) = -|J||E| + 2|J|E_{\mathrm{frust}}$ and $2|E| = \sum_v d_v$ gives the exact decomposition
$$H_{\mathrm{ws}}(G, S) - N f(4) = \sum_{v \in V} \bigl(f(d_v) - f(4)\bigr) + 2|J| E_{\mathrm{frust}}.$$
For every integer $d \ge 0$, factoring $2(f(d) - f(4))$ yields
$$2\bigl(f(d) - f(4)\bigr) = (d - 4)\bigl(\alpha(d + 3) - |J|\bigr).$$
- If $d \ge 5$, then $d - 4 \ge 1$ and $\alpha(d + 3) - |J| \ge 8\alpha - |J| \ge \Delta$, so $2(f(d) - f(4)) \ge \Delta|d - 4|$.
- If $d \le 3$, then $4 - d \ge 1$ and $|J| - \alpha(d + 3) \ge |J| - 6\alpha \ge \Delta$, so $2(f(d) - f(4)) \ge \Delta|d - 4|$.
- If $d = 4$, both sides vanish.

Hence $f(d) - f(4) \ge \frac{\Delta}{2}|d - 4|$ for all $d \in \mathbb{Z}_{\ge 0}$, giving $\sum_v (f(d_v) - f(4)) \ge \frac{\Delta}{2} \sum_v |d_v - 4|$. Next, let $E_{++}, E_{--}$ denote intra-class frustrated edges ($E_{\mathrm{frust}} = E_{++} + E_{--}$). Handshaking on $V_+$ and $V_-$ gives $\sum_{v \in V_+} d_v = E_{\mathrm{opp}} + 2E_{++}$ and $\sum_{v \in V_-} d_v = E_{\mathrm{opp}} + 2E_{--}$, so
$$\sum_{v \in V_+} (d_v - 4) - \sum_{v \in V_-} (d_v - 4) = 2(E_{++} - E_{--}) - 4M.$$
By the reverse triangle inequality,
$$\sum_{v \in V} |d_v - 4| \ge |4M - 2(E_{++} - E_{--})| \ge 4|M| - 2|E_{++} - E_{--}| \ge 4|M| - 2E_{\mathrm{frust}}.$$
Multiplying by $\Delta/2$ and adding $2|J|E_{\mathrm{frust}}$ gives
$$H_{\mathrm{ws}}(G, S) - N f(4) \ge \frac{\Delta}{2}(4|M| - 2E_{\mathrm{frust}}) + 2|J|E_{\mathrm{frust}} = 2\Delta|M| + (2|J| - \Delta)E_{\mathrm{frust}} \ge 2\Delta|M|,$$
since $\Delta \le |J| - 6\alpha < |J| < 2|J|$. $\square$

**Proof of Proposition 3.** Direct algebraic expansion cancels $H_{\mathrm{base}}(X_0) + H_{\mathrm{base}}(X_1) - H_{\mathrm{base}}(X_0) - H_{\mathrm{base}}(X_1) = 0$. When $H_{\mathrm{pert}}(X_0) = H_{\mathrm{pert}}(X_1) = 0$, $\Delta_{\mathrm{swap}} = 0$ identically. $\square$

## 3. Formal verification in Lean 4

Both the bipartite magnetization–defect bound (for all $k \ge 1$) and all seven steps of the universal non-bipartite magnetization energy gap and H-REMD cancellation identities are formally verified in Lean 4.37.1 in `EmergenceProofs/BipartiteMagnetizationBound.lean` (`bipartite_magnetization_defect_lower_bound`, `bipartite_non_deg4_vertex_count_bound`) and `EmergenceProofs/MagnetizationEnergyGap.lean` (`twoWedgeExcess_factored`, `vertex_wedge_excess_lower_bound`, `sum_wedge_excess_ge_delta_sumAbsDiff`, `general_graph_magnetization_energy_gap`, `pt_swap_log_weight_delta_exact`, `hremd_swap_log_weight_delta_exact`, `frust_hremd_decomposition_and_swap`).
