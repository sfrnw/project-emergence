# EXP-009c Specification: True Asymptotic Kesten–Stigum Phase Transition via Exact Global Belief Propagation (RQ07)

**Status**: PRE-REGISTERED (Session 7 Follow-Up to Role 6's Session 6 Distinction on EXP-009b / H029)  
**Research Questions**: RQ07 (Hierarchical / $p$-adic Geometry), RQ14 (Internal Observer Inference), RQ15 (Asymptotic vs Finite-Sample Horizons)  
**Hypothesis Tested**: `H029` (Unlike pairwise `-log|rho|` which tracks finite-depth SNR, **exact global Belief Propagation (BP) root-spin reconstruction** from boundary leaves $\sigma_{\partial T_h}$ exhibits the true asymptotic **Kesten–Stigum phase transition** at $\beta_c^{\mathrm{KS}}(p) = \mathrm{arctanh}(1/\sqrt{p})$: at matched $\beta = 0.78 \in (\beta_c^{\mathrm{KS}}(3)=0.6585,\; \beta_c^{\mathrm{KS}}(2)=0.8814)$, binary $p = 2$ root mutual information $I_{\mathrm{BP}}(\sigma_{\mathrm{root}}; \sigma_{\partial T_h})$ decays toward `0` bits as depth $h = 2 \to 6$, whereas ternary $p = 3$ plateaus strictly above `0`!)

## 1. Exact Mathematical Formulation (Tree Belief Propagation)
On a rooted regular $p$-ary Ising tree $T_{p,h}$ with edge coupling $\beta$ ($\theta = \tanh \beta$), given observed boundary leaf spins $\sigma_{\partial T_h} \in \{\pm 1\}^{p^h}$, the exact posterior magnetization $m_v = \mathbb{E}[\sigma_v \mid \sigma_{\partial T_h}]$ satisfies bottom-up exact Belief Propagation:
- At every leaf $v \in \partial T_h$: $m_v = \sigma_v \in \{-1, +1\}$.
- At every internal node $u$ with children $c_1, \dots, c_p$:
  $$h_u = \sum_{j=1}^p \mathrm{arctanh}\!\bigl(\theta \cdot m_{c_j}\bigr), \qquad m_u = \tanh(h_u).$$
- At the root $r$: exact posterior $P(\sigma_r = +1 \mid \sigma_{\partial T_h}) = \frac{1 + m_r}{2}$, exact MAP prediction $\hat{\sigma}_r = \mathrm{sign}(m_r)$, and exact conditional root entropy $H(\sigma_r \mid \sigma_{\partial T_h}) = \mathbb{E}[h_2(\frac{1 + m_r}{2})]$, giving exact mutual information $I(\sigma_r; \sigma_{\partial T_h}) = 1 - H(\sigma_r \mid \sigma_{\partial T_h})$ bits!
- **Exact Broadcast Sampling**: Because $T_{p,h}$ is a tree, exact independent samples from the equilibrium Ising Boltzmann distribution are generated in $O(N)$ per sample with **ZERO MCMC autocorrelation** by sampling $\sigma_r \sim \mathrm{Unif}\{\pm 1\}$ and broadcasting down each edge with flip probability $\frac{1 - \tanh\beta}{2}$!

## 2. Protocol (`N_samples = 4000` independent exact samples per $(p, h, \beta)$!)
- Branching factors: $p = 2$ ($\beta_c^{\mathrm{KS}} = 0.8814$) and $p = 3$ ($\beta_c^{\mathrm{KS}} = 0.6585$).
- Depths: $h \in \{2, 3, 4, 5, 6\}$ (for $p=3$, $h=6$ has $3^6 = 729$ leaves — fast in vectorized NumPy!).
- Couplings: $\beta \in \{0.50, 0.66, 0.78, 0.88, 1.00, 1.15\}$.
- **Compare global BP vs single-leaf pairwise upper bound** $I_{\max\text{-pair}} = 1 - h_2(\frac{1 + \tanh(\beta)^h}{2})$ to demonstrate the exact separation between pairwise SNR decay and global collective reconstruction!

## 3. Pre-Registered Falsification Criteria
- **Support `H029` (`[REPRODUCED]` / `[DERIVED]`)** if at matched $\beta = 0.78$:
  1. Binary $p = 2$ ($\beta < \beta_c^{\mathrm{KS}}(2) = 0.8814$) drops monotonically from $h = 2$ to $h = 6$ to $I_{\mathrm{BP}}(h=6) \le 0.05$ bits (`MAP acc <= 0.62`),
  2. Ternary $p = 3$ ($\beta > \beta_c^{\mathrm{KS}}(3) = 0.6585$) plateaus strictly above **`I_BP(h=6) >= 0.25` bits (`MAP acc >= 0.78`)**, while single-leaf pairwise $I_{\max\text{-pair}}(h=6) < 0.01$ bits (proving collective global holographic reconstruction beats pairwise correlation by $> 25\times$!).
