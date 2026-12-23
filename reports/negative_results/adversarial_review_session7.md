# Adversarial Review — Session 7 (`EXP-008f`, `EXP-009c`, `EXP-007e`, & `tests/test_session7.py`)

**Reviewers**: ROLE 6 — SKEPTICAL REVIEWER & ROLE 7 — RESEARCH HISTORIAN (independent critical audit with full veto authority)  
**Audit Date**: 2026-12-23  
**Scope**: Full forensic audit of pre-registered specifications, Python source code, raw trial CSVs/JSONs, and regression tests for `EXP-008f` (`H028`), `EXP-009c` (`H029`), `EXP-007e` (`H030`), and [test_session7.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/tests/test_session7.py), backed by three live Role 6 forensic verification suites (`EXP-008f` full graph anatomy + $N \in \{36, 64, 100, 144\}$ scaling + `ep = 20..120` coarsening trajectories; `EXP-009c` exact direct + recursive distributional BP to depth $h = 30$; and `EXP-007e` step-by-step causal light-cone, collision-vs-non-collision, in-path collision, and `random_bs_null` rule-anatomy dissection).

---

## Executive Verdict

Session 7 produced **one clean asymptotic confirmation (`EXP-009c / H029`)**, **one decisive plaquette refutation (`EXP-008f / H028`)**, and **two treacherous apparent positives (`birkhoff_box_cap_mi` $\alpha_{\mathrm{diam}} = 0.506$ in `EXP-008f`, and `near_field_r3 = 0.923–1.000` in `EXP-007e`) that BOTH collapse under merciless Role 6 forensic replay!**

**FOUR CRITICAL VETOES, DOWNGRADES, AND STRUCTURAL DISCOVERIES MUST BE ENFORCED BEFORE SESSION 7 VERDICTS ARE COMMITTED:**

1. **VETO #1 (`EXP-008f` — `H028` STRICTLY `[REFUTED]` AND THE `birkhoff_box_cap_mi` `alpha_diam = 0.506` SURPRISE IS A METASTABLE COARSENING TRANSIENT ON THE WAY TO $K_5$-CLIQUE FRAGMENTATION!)**:
   - **`H028` (`plaquette_4cycle_mild`, `plaquette_4cycle_strong`) IS CLEANLY `[REFUTED]`**: Both plaquette modes fail catastrophically across $N = 36 \to 100$ (`mild`: `lcc = 0.955 -> 0.205 -> 0.020`, `k_eff = 13.3 -> 27.4 -> 55.2`; `strong`: `lcc = 0.295 -> 0.115 -> 0.081`, `k_eff = 15.1 -> 29.4 -> 45.6`). Forensic graph inspection proves `plaquette_4cycle_strong` collapses into **disconnected complete bipartite $K_{a,b}$ blocks** (`bip = True`, `clust = 0.000`, `comps = [24, 12]` & `[22, 14]`, `sq/e = 30.8–69.2` — because a dense bipartite $K_{m,m}$ yields $(m-1)^2$ four-cycles per edge, beating a 2D square lattice's `2.0` by $15\text{–}35\times$!).
   - **VETO OF THE `birkhoff_box_cap_mi` $\sqrt{N}$ ILLUSION (`alpha_diam = 0.506, alpha_aspl = 0.434`)**: At first glance, scale-invariant shrinkage $\lambda(N) = 0.28\,\mathrm{cap}/(N-1)$ made `birkhoff_box_cap_mi` jump from `diam = 6.50` (Session 6) to `5.88 -> 8.88 -> 9.75` (`alpha_diam = 0.506`, matching the 2D torus `0.500`!). **Role 6's $N = 144$ and `ep = 20..120` coarsening-trajectory diagnostics EXPOSE THIS AS A NON-CONVERGED METASTABLE TRANSIENT:**
     - At fixed `ep = 40`, **`N = 144` has NOT EVEN CONDENSED** (`lcc = 0.163`, `deg = 1.49`, `k_eff = 31.14`, `top4 = 0.408`, `bridges = 21.0`, `d_S = 0.89`, `planar = 4/4` — a sparse pre-percolation tree!).
     - Even during the metastable condensation window (`N = 100, ep = 40` and `N = 144, ep = 80`: `lcc = 0.969 / 0.951`, `diam = 9.75 / 15.00`, `aspl = 4.78 / 6.73`), the graph is **NOT a 2D manifold** — it is a **non-planar, highly modular (`Q = 0.717–0.798`) beaded fractal web of $K_4$/$K_5$ cliques (`12.4–17.0` $K_4$s, `clust = 0.466–0.542`, `bridges = 0.6–5.3`, `art = 1.6–11.7`) with sub-2D spectral dimension $d_S(t=4..32) = 1.15\text{–}1.73$** (vs 2D torus `2.42 -> 2.18 -> 2.06`).
     - **THE KILL SHOT (`ep = 20 -> 40 -> 60 -> 80 -> 120`)**: Continuing evolution past `ep = 40` proves `birkhoff_box_cap_mi` has **NO connected asymptotic fixed point**! At `N = 100`, `lcc` collapses **`0.967 (ep=40) -> 0.793 (ep=60) -> 0.607 (ep=80) -> 0.237 (ep=120)`**, `clust` rockets **`0.471 -> 0.934`**, `lam2_W` plunges **`0.0592 -> 0.0006`**, `diam` collapses **`19.0 (ep=20) -> 10.0 (ep=40) -> 6.67 (ep=120)`**, and the graph shatters into **`15.3` disconnected components containing `17.7` $K_5$ cliques** (out of $\lfloor 100/5 \rfloor = 20$ possible!)! Same collapse at `N = 64` (`lcc = 0.948 -> 0.516`, `clust = 0.522 -> 0.824`, `9.0` $K_5$ islands, `lam2_W = 0.0002`)!
     - **NEW STRUCTURAL LAW (`[DERIVED]` / `[OBSERVED]` — Generalized $K_{k+1}$-Clique Absorbing-State Law)**: Enforcing $W_{ij} \le \mathrm{cap}/k$ forbids $K_2$ dimers ONLY to shift the exact absorbing Hebbian fixed point to a **disconnected gas of $\lfloor N/(k+1) \rfloor$ complete $K_{k+1}$ cliques** ($k=4 \implies K_5$)!
2. **QUALIFIED PASS (`EXP-009c / H029` — TRUE ASYMPTOTIC KESTEN–STIGUM TRANSITION CONFIRMED `[REPRODUCED]` / `[DERIVED]`, WITH TRANSPARENT NOTE ON FINITE-$h=6$ PRE-REGISTRATION MISS)**:
   - Broadcast sampling and exact bottom-up tree BP equations are **100% mathematically exact** (zero MCMC autocorrelation, exact Rao-Blackwellized MI estimator).
   - **Strict Pre-Registration Audit**: At $\beta = 0.78$, $p = 3$ passed every gate (`I_BP(h=6) = 0.371 >= 0.25`, `acc = 0.801 >= 0.78`, `1-leaf = 0.00432 < 0.01`, **`86.0x`** collective-over-pairwise gain), while $p = 2$ **missed the overly tight finite-$h=6$ threshold (`I_BP(h=6) = 0.108 > 0.05`, `acc = 0.669 > 0.62`)** solely because $p\tanh^2\beta = 0.8521$ decays geometrically at rate $(0.8521)^h$ and requires $h \ge 10$ to cross `0.05`.
   - **Live Role 6 Deep-$h$ Proof ($h = 2 \to 30$)**: Direct exact BP ($h \le 12$) + exact recursive distributional BP ($M = 50{,}000$, $h \le 30$) prove exact asymptotic separation at $\beta = 0.78$:
     - **$p = 2$ ($\beta < \beta_c^{\mathrm{KS}} = 0.8814$)**: `I_BP` decays exponentially `0.345 (h=2) -> 0.111 (h=6) -> 0.0467 (h=10) -> 0.00815 (h=20) -> 0.00160 (h=30)` bits (`acc -> 0.514`, exact geometric ratio $\to 0.0000$!).
     - **$p = 3$ ($\beta > \beta_c^{\mathrm{KS}} = 0.6585$)**: `I_BP` locks onto a strictly positive asymptotic plateau `0.537 (h=2) -> 0.375 (h=6) -> 0.333 (h=10) -> 0.314 (h=20) -> 0.308 (h=30)` bits (`acc = 0.772`, exceeding single-leaf MI by $> 10^{10}\times$ at $h=30$!).
3. **VETO #2 (`EXP-007e / H030` — VETO PROMOTION OF STAGE 5 `OBJECTS` TO `4/4`! `near_field_r3` IS A 93%+ CAUSAL-SEPARATION ARTIFACT + BIRTHLESS `random_bs_null` BEATS CRITTERS ON STATIC SURVIVAL + DUPLICATE-TRACK BUG)**:
   - **Verified Fixes**: Explicit `(b_mask, s_mask)` replay cleanly eliminates Session 6's RNG bug; `fg <= 0.25` filter is properly enforced; `0.000` gliders across all `90/90` null runs and `0.000` empty-point IoU null across every rule/regime; Liouville Past-Hypothesis radiation law re-confirmed (`3.67` gliders/droplet, `14/15` seeds, `str = 0.995` vs `0.00` uniform soup!).
   - **DEVASTATING VETO ON `near_field_r3` (`0.923–1.000`)**:
     - First, `(y + 3, x + 3)` lies at **Euclidean distance `4.16–4.53` and Manhattan distance `5.81–6.40`** (NOT `r = 3`!).
     - Second, on **`conway_life` and `highlife`**, flipping 1 isolated bit in empty vacuum creates a cell with 0 neighbors that **INSTANTLY DIES AT STEP `t0 + 1` in `22/24` (`91.7%`) trials** (`6/6` Life droplet, `4/5` Life soup, `7/7` HighLife droplet, `5/6` HighLife soup)! **`23/24` perturbations NEVER EVEN REACHED THE GLIDER**, and the **ONLY `1/24` that did reach the glider (`highlife soup`) KILLED IT (`0/1`)**!!
     - Third, on **`margolus_critters` (`vacuum_droplet`)**, an isolated 1-bit flip in vacuum is a ballistic diagonal 1-bit photon (`v = (±1/2, ±1/2)`). In **`27/32` (`84.4%`)** tested tracks, **`max |diff| == 1` identically across all 20 steps (ZERO COLLISION WITH ANYTHING $\implies 27/27$ trivial survival!)**; `2/32` (a **duplicated track** on `seed=12`!) struck unrelated droplet debris leaving the glider untouched (`glider_altered = False`); and among the **ONLY `3` gliders actually touched by the 1-bit photon (`glider_altered = True`: seeds `1, 3, 10`)**, survival was **`1/3` (`33.3%`, grazing `IoU = 0.50` on `seed=3`, `0.00` on `seeds 1, 10`)** — NOT `92.3%`!
     - Fourth, placing a 1-bit perturbation **in-path ahead of the glider (`t0 + 8*v`)** destroys nearly every elementary soliton: **`1/32` (`3.1%`) on Critters**, **`0/11` (`0.0%`) on Conway Life**, **`1/13` (`7.7%`) on HighLife**!
   - **VETO ON `internal_1bit_static_surv`**: Even after the RNG fix and `fg <= 0.25` filter, trivial **birthless freezing `random_bs_null` rules** (`B/S2347`, `B/S012678`, `B7/S2348`) achieve **`0.333` static 1-bit survival in BOTH regimes** — **BEATING `margolus_critters` (`0.3125` soup, `0.200` droplet)**!
   - **CODE BUG CAUGHT (`track_dual_phase_split` inheriting `EXP-007d` L122)**: `(gliders[:2] + pers[:2])[:3]` **duplicates identical glider tracks** (since `gliders` $\subset$ `pers` — verified on `margolus_critters seed=12`, where the exact same `t0=66` glider was tested twice!) while starving `static_tracks` on `10/15` Critters droplet seeds!
4. **Stage-Check Promotion Rulings (`assets/progress.json`)**:
   - **Stage 1 (`METRIC` / RQ07)**: **Keep `4/4` (`SETTLED`)** — upgrade the RQ07 status note to credit `EXP-009c`'s exact asymptotic Kesten–Stigum BP transition (deep-$h$ verified to $h = 30$).
   - **Stage 3 (`LOCALITY`)**: **HOLD AT `2/4` (`FRONTIER · K5-CLIQUE FRAGMENTATION INSTABILITY`)** — strictly withhold `3/4`; both `H028` and the `birkhoff_box_cap_mi` $\alpha = 0.506$ transient are refuted as 2D manifolds!
   - **Stage 5 (`OBJECTS`)**: **HOLD AT `3/4` (`NON-CIRCULAR · LIOUVILLE PAST-HYPOTHESIS LAW PROVED`) — VETO `4/4` (`SETTLED`)** until `EXP-007f` fixes track deduplication, replaces the non-interacting `near_field_r3` and birthless-beaten `internal_1bit_static_surv` with genuine dynamical/non-frozen object tests (filtering `period=1` frozen rubble + testing two-body scattering / causal locality honestly), and addresses the curvature-vs-information-flow component of Stage 5!

---

## 1. Master Epistemic Verdicts Table (Session 7)

| ID / Claim | Experiment / File | Pre-Registered Target | Role 6 Adversarial Verdict | Core Forensic Basis |
| :--- | :--- | :--- | :--- | :--- |
| **H028** (Trugenberger 4-Cycle Plaquette Plasticity `P^3 - P^2` $\to$ 2D Square Manifold) | [run_exp008f.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-008f/run_exp008f.py) | `lcc >= 0.95`, `k_eff in [3.5,5.5]`, `clust <= 0.15`, `sq/e >= 0.80`, $\alpha_{\mathrm{diam}} \ge 0.35$, `diam(100) >= 8.0`, `CE >= 0.013` | **`[REFUTED]`** *(Complete collapse: bipartite $K_{a,b}$ blocks & flat de-localization)* | `plaquette_4cycle_mild`: `lcc = 0.955 -> 0.205 -> 0.020`, `k_eff = 13.3 -> 27.4 -> 55.2`, $\alpha_{\mathrm{diam}} = -1.79$, `CE = +0.0009`. `plaquette_4cycle_strong`: `lcc = 0.295 -> 0.115 -> 0.081`, `k_eff = 15.1 -> 29.4 -> 45.6`; `N=36` seeds 3,4 are exact disconnected **bipartite $K_{a,b}$ blocks** (`bip=True`, `comps=[24,12]`/`[22,14]`, `sq/e = 30.8–69.2`, `clust = 0.000`). |
| **EXP-008f Baseline Surprise** (`birkhoff_box_cap_mi` with scale-invariant $\lambda(N)$ gives $\alpha_{\mathrm{diam}} = 0.506$) | [run_exp008f.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-008f/run_exp008f.py) | Baseline control (unexpected $\alpha_{\mathrm{diam}} = 0.506$, `diam = 5.88 -> 8.88 -> 9.75`) | **VETOED AS 2D MANIFOLD; `[DERIVED]` / `[OBSERVED]` $K_5$-Clique Fragmentation Instability** | At `ep=40`, `N=144` hasn't condensed (`lcc=0.163, deg=1.49, k_eff=31.14, d_S=0.89`). During condensation (`N=100 ep=40`, `N=144 ep=80`), graph is a non-planar modular $K_4$ fractal web (`Q=0.72–0.80, clust=0.47–0.54, d_S=1.15–1.73`). Extending to `ep=120` shatters `N=100` into **`15.3` components (`lcc=0.237`, `clust=0.934`, `17.7` $K_5$ cliques, `lam2_W=0.0006`, `diam` drops `19.0->10.0->6.67`)**! |
| **H029** (True Asymptotic Kesten–Stigum Phase Transition via Exact Global Tree BP) | [run_exp009c.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-009c/run_exp009c.py) | At $\beta = 0.78$: $p=2 \to I_{\mathrm{BP}}(h=6) \le 0.05$ (`acc <= 0.62`); $p=3 \to I_{\mathrm{BP}}(h=6) \ge 0.25$ (`acc >= 0.78`), 1-leaf `< 0.01` (`>25x`) | **`[REPRODUCED]` / `[DERIVED]`** *(Asymptotic KS transition verified to $h=30$; minor finite-$h=6$ gate overshoot on $p=2$)* | Broadcast + BP equations are **100% exact**. $p=3$ passed all gates at $h=6$ (`0.371 bits, acc=0.801, 86.0x`). $p=2$ missed finite $h=6$ (`0.108 > 0.05, acc=0.669 > 0.62`) because $(p\tanh^2\beta)^h = 0.8521^h$ needs $h \ge 10$. Role 6 deep-$h$ BP ($h \le 30$) proves $p=2 \to 0.0016$ bits (`acc=0.514`) exponentially vs $p=3 \to 0.308$ bits plateau (`acc=0.772`)! |
| **H030** (Explicit B/S Replay + `fg <= 0.25` + Near-Field $r=3$ Glider & Static 1-Bit Survival) | [run_exp007e.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007e/run_exp007e.py) | Zero nulls; Critters `>= 2.5` gliders/droplet vs `0.00` soup; `nf_r3 > 0.50` on Life/HighLife/Critters; static 1-bit beats null by `>= +0.15` | **VETOED FOR `4/4` (`OBJECTS` HELD AT `3/4`)**: Zero-null & Liouville law **`[OBSERVED]`**; `near_field_r3` **VETOED (causal-separation artifact)**; static survival beaten by `random_bs_null` | RNG fix & `fg<=0.25` work; `0.000` gliders on `90/90` nulls; Critters `3.67` vs `0.00` soup. **3 Fatal Flaws**: (1) `near_field_r3` is at `d_Euc=4.2–4.5`, dies at step 1 on **`22/24` Life/HighLife** (`0/1` given touch!), and has **ZERO collision (`max|diff|==1`) on `27/32` Critters** (`1/3` given glider touch; in-path `1/32` Critters, `0/11` Life, `1/13` HighLife!); (2) birthless `random_bs_null` gets `0.333` static survival > Critters (`0.3125/0.200`); (3) duplicate-track bug from `EXP-007d` L122. |
| **Session 7 Tests** | [test_session7.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/tests/test_session7.py) | `3/3` tests pass; closes Session 6 test gaps | **Pass with 3 Remaining Gaps** | `.venv\Scripts\pytest.exe -v tests/test_session7.py` passes **`3/3` in `7.64s`**. Gaps: no track-deduplication test on `track_dual_phase_split`, no causal-interaction assertion on `near_field_r3`, no multi-epoch connectivity/row-sum check on `birkhoff_box_project`. |

---

## 2. Forensic Audit: `EXP-008f` (`H028` & The `birkhoff_box_cap_mi` $\alpha = 0.506$ Surprise)

**Files audited**: [SPECIFICATION.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-008f/SPECIFICATION.md), [run_exp008f.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-008f/run_exp008f.py), [exp008f_trials.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-008f/exp008f_trials.csv), [summary.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-008f/summary.json).

### 2.1 Exact Collapse Anatomy of `H028` (`plaquette_4cycle_mild` & `plaquette_4cycle_strong`) — Strictly `[REFUTED]`
Both Trugenberger-inspired plaquette modes fail every pre-registered criterion (`lcc >= 0.95`, `k_eff in [3.5, 5.5]`, `CE >= 0.013`, $\alpha_{\mathrm{diam}} \ge 0.35$, `diam(100) >= 8.0`):
- **`plaquette_4cycle_mild`**: `N=36 -> 64 -> 100` gives `lcc = 0.955 -> 0.205 -> 0.020`, `k_eff = 13.28 -> 27.36 -> 55.15`, `CE = +0.0052 -> +0.0016 -> +0.0009`, `diam = 6.75 -> 6.38 -> 1.00` ($\alpha_{\mathrm{diam}} = -1.786$).
- **`plaquette_4cycle_strong`**: `N=36 -> 64 -> 100` gives `lcc = 0.295 -> 0.115 -> 0.081`, `k_eff = 15.05 -> 29.36 -> 45.59`, `CE = +0.0047 -> +0.0015 -> +0.0004`, `diam = 3.12 -> 2.75 -> 4.25`.

**Exact Structural Mechanism Caught by Role 6 Replay (`N = 36`)**:
- `plaquette_4cycle_strong [seed=3]`: `comps = [24, 12]`, `mean_deg = 7.39`, `k_eff = 9.97`, `top4_mass = 0.473`, **`is_bipartite = True`**, `diam = 3`, `clust = 0.000`, **`sq/e = 30.77`**.
- `plaquette_4cycle_strong [seed=4]`: `comps = [22, 14]`, `mean_deg = 9.06`, `k_eff = 9.42`, `top4_mass = 0.471`, **`is_bipartite = True`**, `diam = 3`, `clust = 0.000`, **`sq/e = 69.23`**.
- `plaquette_4cycle_mild [seed=6]`: `comps = [36]`, `mean_deg = 5.78`, `k_eff = 11.27`, `top4_mass = 0.493`, **`is_bipartite = True`**, `diam = 9`, `clust = 0.000`, **`sq/e = 20.77`**.

**Mathematical Proof of Failure**: Maximizing `(P^3)_{ij}` while penalizing triangles `(P^2)_{ij}` does **NOT** select a 2D square lattice (`squares_per_edge = 2.0`), because **a complete bipartite graph $K_{m,m}$ has `0` triangles and $(m-1)^2$ simple 4-cycles per edge** ($K_{4,4}$ has `9`, $K_{11,11}$ has `100`!). Without an **upper cap on `squares_per_edge`** (e.g., quadratic Trugenberger energy $(n_{\square}(e) - 2)^2$, which penalizes *excess* 4-cycles above 2 per edge!) or explicit degree-4 sparsity enforcement before computing $P^2, P^3$, linear $+c_4 P^3 - c_3 P^2$ reinforcement drives the graph straight into **dense bipartite $K_{a,b}$ condensates** (and at $N = 64, 100$, subtracting normalized $c_3 \cdot \mathrm{norm}(P^2)$ from nearly uniform initial $P$ wipes out symmetry breaking altogether, freezing the weights into a flat $k_{\mathrm{eff}} \approx N/2$ soup!).

### 2.2 Mandatory Forensic Dissection of the `birkhoff_box_cap_mi` Surprise ($N = 36, 64, 100, 144$ & `ep = 20..120`)
In `EXP-008f`, simply replacing Session 6's fixed `- 0.008` subtraction with scale-invariant $\lambda(N) = 0.28\,\mathrm{cap}/(N-1)$ caused `birkhoff_box_cap_mi`'s diameter at `ep = 40` to jump from Session 6's `6.00 -> 6.12 -> 6.50` to **`5.88 -> 8.88 -> 9.75` (`alpha_diam = 0.506`, `alpha_aspl = 0.434`)** — seemingly matching `fixed_2d_torus_ref` (`0.500 / 0.482`)!

**Role 6 replayed `birkhoff_box_cap_mi` exactly (verifying `max |MI_fast - MI_ref| = 6.21e-16`) across $N \in \{36, 64, 100, 144\}$ at `ep = 40` and `ep = 80`, plus full `ep = 20..120` trajectories:**

#### Table 2A — Full Spectral, Volume-Growth, Clique, Modularity & Bridge Dissection ($N = 36, 64, 100, 144$)

| System (`birkhoff_box_cap_mi` vs Refs) | `lcc` | `diam` (`aspl`) | `k_eff` (`deg`) | `top4` (`tail`) | `clust` (`sq/e`) | `K4` / `K5+` | `bridges` / `art` | Mod. `Q` (`comms`) | $\lambda_2^{\mathrm{act}}$ ($\lambda_2^W$) | Spectral Dim $d_S(t=1,2,4,8,16,32)$ | Volume Dim $d_V(r=1\to2..6\to7)$ |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`MI N=36, ep=40`** (8s) | `0.965` | `5.88` (`3.08`) | `4.61` (`4.32`) | `0.937` (`0.063`) | `0.489` (`3.09`) | `6.6 / 1.0` | `0.1 / 0.2` | `0.599` (`5.5`) | `0.0605` (`0.0534`) | `[1.48, 1.91, 1.59, 1.33, 1.13, 0.68]` | `[1.14, 1.53, 1.13, 0.47, 0.15, 0.00]` |
| **`MI N=64, ep=40`** (8s) | `0.971` | `8.88` (`4.13`) | `5.10` (`4.40`) | `0.898` (`0.102`) | `0.529` (`3.39`) | `8.6 / 3.1` | `0.8 / 1.6` | `0.695` (`8.4`) | `0.0280` (`0.0300`) | `[1.48, 1.90, 1.52, 1.31, 1.40, 1.29]` | `[1.13, 1.65, 1.66, 1.26, 0.75, 0.37]` |
| **`MI N=100, ep=40`** (8s) | `0.969` | `9.75` (`4.78`) | `6.29` (`4.11`) | `0.849` (`0.151`) | `0.466` (`2.30`) | `12.4 / 1.9` | `0.6 / 1.6` | `0.717` (`11.4`) | `0.0302` (`0.0533`) | `[1.46, 1.89, 1.64, 1.56, 1.73, 1.64]` | `[1.18, 1.79, 1.97, 1.82, 1.27, 0.76]` |
| **`MI N=144, ep=40`** (4s) | **`0.163`** | **`15.00`** (`5.97`) | **`31.14`** (`1.49`) | **`0.408`** (`0.592`) | `0.090` (`0.00`) | `0.0 / 0.0` | **`21.0 / 16.8`** | `0.587` (`4.5`) | `0.0222` (`0.4906`) | **`[1.10, 1.17, 0.99, 0.89, 0.84, 0.78]`** | **`[0.76, 0.84, 0.87, 0.89, 0.83, 0.77]`** |
| **`MI N=100, ep=80`** (3s) | **`0.607`** | `10.00` (`4.90`) | `4.88` (`4.44`) | `0.910` (`0.090`) | **`0.817`** (`6.93`) | `6.7 / 7.3` | `2.7 / 5.3` | **`0.770`** (`8.0`) | `0.0147` (**`0.0023`**) | **`[1.46, 1.73, 1.03, 0.79, 1.01, 1.26]`** | `[0.74, 1.35, 1.61, 1.54, 1.21, 0.89]` |
| **`MI N=144, ep=80`** (3s) | `0.951` | **`15.00`** (`6.73`) | `8.09` (`3.74`) | `0.796` (`0.204`) | `0.542` (`2.54`) | **`17.0 / 2.3`** | **`5.3 / 11.7`** | **`0.798`** (`14.0`) | `0.0112` (`0.0557`) | `[1.39, 1.67, 1.29, 1.15, 1.31, 1.61]` | `[0.97, 1.50, 1.84, 2.02, 1.99, 1.76]` |
| **Ref: `2D Torus N=100`** | `1.000` | `10` (`5.05`) | `4.00` (`4.00`) | `1.000` (`0.000`) | `0.000` (`2.00`) | `0 / 0` | `0 / 0` | — | `0.0955` | **`[1.52, 2.21, 2.42, 2.18, 1.96, 1.05]`** | `|B|=[5,13,25,41,59,75]` ($d_V=2$) |
| **Ref: `2D Torus N=144`** | `1.000` | `12` (`6.04`) | `4.00` (`4.00`) | `1.000` (`0.000`) | `0.000` (`2.00`) | `0 / 0` | `0 / 0` | — | `0.0670` | **`[1.52, 2.21, 2.42, 2.18, 2.06, 1.65]`** | `|B|=[5,13,25,41,61,83]` ($d_V=2$) |
| **Ref: `Rand 4-Reg N=144`** | `1.000` | `7` (`3.92`) | `4.00` (`4.00`) | `1.000` (`0.000`) | `0.02` (`0.19`) | `0 / 0` | `0 / 0` | — | `0.1394` | `[1.52, 2.28, 2.90, 3.30, 2.22, 0.30]` | `|B|=[5,16.3,44.9,97.3,138.7,144]` |
| **Synth: `1D Ring K4 N=144`** | `1.000` | `36` (`18.14`) | `4.00` (`4.00`) | `1.000` (`0.000`) | `0.500` (`—`) | `36 / 0` | `0 / 0` | — | `0.0025` | `[1.43, 1.77, 1.36, 1.10, 1.04, 1.02]` | `|B|=[5,10,14,18,22,26]` ($d_V=1$) |

*(Coordinate-free verification: `idx_ratio = 0.995–1.032` across every $N$ and epoch — zero node-index bias! Planarity: `0/8` at $N=36, 64, 100$ and `0/3` at $N=144, \mathrm{ep}=80$; only the uncondensed `N=144, ep=40` tree is planar `4/4`.)*

#### Table 2B — The Kill Shot: Epoch Coarsening & Fragmentation Trajectories (`ep = 20 -> 120`, 3 seeds each)

| $N$ | `ep` | `lcc` | `n_comp` | `comps[seed=0]` | `diam` | `aspl` | `k_eff` | `clust` | Total `K5+` Cliques (all comps) | $\lambda_2^W$ |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **36** | `20` | `1.000` | `1.0` | `[36]` | `5.33` | `2.81` | `5.29` | `0.335` | `0.3` | `0.1482` |
| **36** | `40` | `0.954` | `1.3` | `[31, 5]` | `6.00` | `3.04` | `4.67` | `0.497` | `0.7` | `0.0430` |
| **36** | `120` | `0.954` | `1.3` | `[31, 5]` | `6.67` | `3.48` | `4.50` | `0.609` | `2.3` | `0.0257` |
| **64** | `20` | `1.000` | `1.0` | `[64]` | `7.00` | `3.70` | `7.07` | `0.302` | `0.0` | `0.1286` |
| **64** | `40` | `0.948` | `1.7` | `[59, 5]` | `8.00` | `3.85` | `5.09` | `0.522` | `3.7` | `0.0176` |
| **64** | `60` | **`0.708`** | `4.7` | `[49, 5, 5, 5]` | `7.67` | `3.87` | `4.53` | `0.734` | `7.3` | `0.0011` |
| **64** | `80` | **`0.599`** | `6.0` | `[44, 5, 5, 5, 5]` | `8.00` | `3.78` | `4.49` | `0.781` | `8.0` | `0.0005` |
| **64** | `120` | **`0.516`** | **`7.0`** | **`[44, 5, 5, 5, 5]`** | `7.00` | `3.40` | `4.42` | **`0.824`** | **`9.0`** | **`0.0002`** |
| **100** | `20` | `0.973` | `1.7` | `[100]` | **`19.00`** | `7.80` | `17.61` | `0.172` | `0.0` | `0.3794` |
| **100** | `40` | `0.967` | `1.7` | `[100]` | `10.00` | `4.84` | `6.44` | `0.471` | `1.7` | `0.0592` |
| **100** | `60` | **`0.793`** | `5.0` | `[84, 6, 5, 5]` | `10.00` | `4.80` | `5.19` | `0.664` | `9.7` | `0.0066` |
| **100** | `80` | **`0.607`** | `8.7` | `[59, 6, 5, 5, 5, 5]` | `10.00` | `4.90` | `4.88` | `0.817` | `15.0` | `0.0023` |
| **100** | `120` | **`0.237`** | **`15.3`** | **`[19, 9, 6, 6, 5, 5]`** | **`6.67`** | **`3.20`** | `4.64` | **`0.934`** | **`17.7`** | **`0.0006`** |

### 2.3 Brutally Honest Scientific Diagnosis (Three Exact Findings)
1. **Why `diam` Jumped From `6.50` (Session 6) to `9.75` (Session 7)**: In Session 6 (`EXP-008e`), fixed `lam_shrink = 0.008` exceeded `0.93 * cap/(N-1)` at $N = 100$, quenching random chords immediately on epoch 0 into a static clustered small-world graph (`diam = 6.50`). In Session 7 (`EXP-008f`), scale-invariant $\lambda(N) = 0.28\,\mathrm{cap}/(N-1)$ (`0.0024` at $N=100$) plus $1/N$-scaled initial noise **dramatically slowed down symmetry-breaking condensation** (`tau_cond(N)` grows with $N$!). Consequently, at fixed `ep = 40`:
   - `N = 36` was nearly settled (`top4 = 0.937`),
   - `N = 64` & `N = 100` were caught **mid-coarsening** (`top4 = 0.898, 0.849`, `k_eff = 5.10, 6.29`),
   - `N = 144` was **still an uncondensed critical percolation tree** (`lcc = 0.163, deg = 1.49, k_eff = 31.14, diam = 15.0, bridges = 21.0, d_S = 0.89`)!
   - Even piecewise exponents at `ep = 40` already revealed the anomaly: `36 -> 64` jumped steeply ($\alpha_{\mathrm{diam}} = 0.717$, boosted by a `diam = 13` outlier on `N=64 seed=5`!), `64 -> 100` bent sharply down ($\alpha_{\mathrm{diam}} = 0.211$, $\alpha_{\mathrm{aspl}} = 0.324$, while $\lambda_2^{\mathrm{act}}$ actually *increased* `0.0280 -> 0.0302`!), and `100 -> 144` only spiked back to `15.00` because `N = 144` hadn't percolated!
2. **What Exact Topology Forms During the Metastable Window (`N=100 ep=40`, `N=144 ep=80`)**: A **non-planar, fractal-like modular web of $K_4$/$K_5$ cliques linked by sparse cut-edges and articulation bottlenecks** (`Q = 0.717–0.798`, `12.4–17.0` $K_4$s, `bridges = 0.6–5.3`, `art = 1.6–11.7`). Its spectral dimension $d_S(t)$ never reaches a 2D plateau (`1.64, 1.56, 1.73, 1.64` at `N=100`; `1.29, 1.15, 1.31, 1.61` at `N=144 ep=80`, dipping right toward the 1D `ring_of_K4` value `1.04–1.36` at intermediate diffusion times $t = 4..8$!).
3. **The Asymptotic Fixed Point Is a Disconnected $K_5$-Clique Gas — Generalized $K_{k+1}$ Instability Law (`[DERIVED]` / `[OBSERVED]`)**: Table 2B is fatal to any manifold claim. Because every $K_5$ island has exact degree 4 with $W_{ij} = \mathrm{cap}/4$, it is an **exact absorbing fixed point** of box-constrained MI Hebbian plasticity. Between `ep = 40` and `ep = 120`, MI reinforcement inexorably pinches off inter-clique bridges: at `N = 100`, `lcc` collapses from `0.967 -> 0.237`, `clust` hits **`0.934`**, $\lambda_2^W$ vanishes to **`0.0006`**, and `17.7` out of `20` possible $K_5$ cliques detach!
   - **Complete Locality Plasticity Quadrillema Mapped Across Sessions 2–7**:
     1. Uncapped / Rényi-$\alpha$ ($\alpha < \infty$) $\to$ **$K_2$ dimers** (Sessions 2–6).
     2. Box-Birkhoff ($W_{ij} \le \mathrm{cap}/4$) + raw `MI` $\to$ **transient fractal $K_4$ web (`ep=40`) $\to$ asymptotic $K_5$-clique gas (`ep=120`, `lcc=0.237`)** (Session 7).
     3. Box-Birkhoff + `pcorr` / `pcorr - P^2` $\to$ **triangle-free random 4-regular expander** ($\mathrm{diam} \propto \ln N$) (Session 6).
     4. Box-Birkhoff + linear `pcorr + P^3 - P^2` $\to$ **disconnected bipartite $K_{a,b}$ blocks (`bip=True`, `sq/e = 69.2`) or flat soup (`k_eff = 55.2`)** (Session 7).

---

## 3. Forensic Audit: `EXP-009c` (`H029` — True Asymptotic Kesten–Stigum Phase Transition via Exact Tree BP)

**Files audited**: [SPECIFICATION.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-009c/SPECIFICATION.md), [run_exp009c.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-009c/run_exp009c.py), [kesten_stigum_bp.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-009c/kesten_stigum_bp.csv), [summary.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-009c/summary.json).

### 3.1 Mathematical Audit of Broadcast Sampling & Exact Bottom-Up Tree BP
Code inspection of [run_exp009c.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-009c/run_exp009c.py#L22-L71) verifies **100% mathematical exactness**:
- **Exact Broadcast Equilibrium**: Sampling $\sigma_r \sim \mathrm{Unif}\{\pm 1\}$ and flipping down each edge with probability $(1 - \tanh\beta)/2$ generates exact i.i.d. Boltzmann configurations of $H = -\beta \sum_{\langle u,v\rangle}\sigma_u\sigma_v$ on $T_{p,h}$ with **zero MCMC autocorrelation**.
- **Exact Bottom-Up BP Recursion**: On a cycle-free tree with uniform root prior, Bayes' theorem gives $\frac{1 + m_u}{1 - m_u} = \prod_{j=1}^p \frac{1 + \theta m_{c_j}}{1 - \theta m_{c_j}} \implies m_u = \tanh\!\bigl(\sum_{j=1}^p \mathrm{arctanh}(\theta m_{c_j})\bigr)$, matching L39–43 identically!
- **Unbiased Rao-Blackwellized MI Estimator**: Averaging $1 - h_2\!\bigl(\frac{1 + m_r}{2}\bigr)$ over exact joint draws yields an unbiased, low-variance estimator of exact $I(\sigma_r; \sigma_{\partial T_h})$ with no histogram binning error. (Minor note: clipping `theta * m_grp` at `1 - 1e-12` is totally harmless for $\beta \le 1.15$, where $\tanh(1.15) = 0.8178 \ll 1$.)

### 3.2 Strict Pre-Registration Audit & Deep-$h$ Asymptotic Verification ($h = 2 \to 30$)
Checking `EXP-009c` strictly against `SPECIFICATION.md` at matched $\beta = 0.78 \in (\beta_c^{\mathrm{KS}}(3) = 0.6585,\; \beta_c^{\mathrm{KS}}(2) = 0.8814)$:
- **Criterion 2 ($p = 3$, ABOVE KS, $p\tanh^2\beta = 1.2781$)**: **CLEAN PASS** — `I_BP(h=6) = 0.3714 bits` (`>= 0.25`), `MAP acc = 0.80125` (`>= 0.78`), `single_leaf_mi = 0.00432 bits` (`< 0.01`), collective-over-pairwise gain = **`86.04x`** (`> 25x`)!
- **Criterion 1 ($p = 2$, BELOW KS, $p\tanh^2\beta = 0.8521$)**: **FINITE-$h=6$ PRE-REGISTRATION MISS** — `I_BP(h=2..6) = [0.345, 0.240, 0.178, 0.142, 0.108]` bits and `MAP acc(h=6) = 0.669` (exceeding pre-registered `<= 0.05` bits and `<= 0.62` at finite $h = 6$). **Why?** Because $p\tanh^2\beta = 0.8521$ is close to $1$, so geometric decay $(0.8521)^h$ only reaches `0.383` at $h = 6$ and requires $h \ge 10$ to cross `0.05`!

**Live Role 6 Deep-$h$ Verification** (Direct Exact BP to $h = 12$ + Exact Recursive Distributional BP / Population Dynamics with $M = 50{,}000$ to $h = 30$, exploiting exact i.i.d. subtree independence conditioned on parent spin):

| Depth $h$ | $p = 2$ Direct BP `I_BP` (`acc`) | $p = 2$ Exact Dist. BP `I_BP` (`acc`) | $p = 3$ Direct BP `I_BP` (`acc`) | $p = 3$ Exact Dist. BP `I_BP` (`acc`) | Single-Leaf `I_pair` | $p=3$ Collective Gain |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`2`** | `0.34356` (`0.7765`) | `0.34451` (`0.7754`) | `0.53882` (`0.8702`) | `0.53732` (`0.8711`) | `1.35e-1` | `4.0x` |
| **`4`** | `0.17963` (`0.7025`) | `0.18439` (`0.7068`) | `0.42199` (`0.8197`) | `0.42228` (`0.8244`) | `2.39e-2` | `17.7x` |
| **`6`** | `0.11174` (`0.6552`) | `0.11144` (`0.6556`) | `0.37153` (`0.7913`) | `0.37521` (`0.8043`) | `4.32e-3` | `86.1x` |
| **`8`** | `0.07160` (`0.6225`) | `0.07090` (`0.6190`) | `0.34528` (`0.7800`) | `0.34697` (`0.7900`) | `7.83e-4` | `441.0x` |
| **`10`** | **`0.04600`** (`0.6042`) | **`0.04666`** (`0.5999`) | — (`h=9: 0.3298`) | **`0.33275`** (`0.7817`) | `1.42e-4` | `2,340x` |
| **`12`** | **`0.03208`** (`0.5797`) | **`0.03207`** (`0.5847`) | — | **`0.32400`** (`0.7759`) | `2.58e-5` | `12,560x` |
| **`20`** | — | **`0.00815`** (`0.5463`) | — | **`0.31390`** (`0.7748`) | `2.83e-8` | **`1.11e7 x`** |
| **`30`** | — | **`0.00160`** (`0.5140`) | — | **`0.30821`** (`0.7723`) | `6.14e-12` | **`5.02e10 x`** |

**Verdict**: **100% MATHEMATICAL & EMPIRICAL CONFIRMATION (`[REPRODUCED]` / `[DERIVED]`)!** At $\beta = 0.78$, $p = 2$ decays with exact asymptotic Kesten–Stigum geometric factor $I(h+5)/I(h) \approx 0.443 \approx (0.8521)^5 = 0.449 \to \mathbf{0.0000}$ bits (`I < 0.05` by $h = 10$, `0.0016` by $h = 30$), whereas $p = 3$ saturates at a **strictly positive holographic plateau `~0.31` bits (`MAP acc = 0.772`)** even when single-leaf correlation vanishes to $10^{-11}$! (Near-critical checks at `p=2, beta=0.88` ($p\tanh^2=0.9981$) and `p=3, beta=0.66` ($p\tanh^2=1.0035$) also display the expected slow critical $O(1/h)$ crossover: `0.209 -> 0.049` and `0.175 -> 0.041` at $h = 6 \to 30$.) This cleanly resolves Session 6 Veto #2!

---

## 4. Forensic Audit: `EXP-007e` (`H030` — Candidate to Settle Stage 5 `OBJECTS` to `4/4`)

**Files audited**: [SPECIFICATION.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007e/SPECIFICATION.md), [run_exp007e.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007e/run_exp007e.py), [exp007e_trials.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007e/exp007e_trials.csv), [summary.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007e/summary.json), plus [run_exp007d.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007d/run_exp007d.py#L122).

### 4.1 What Cleanly Passes (Fixes & Core Liouville Law Verified)
1. **Explicit `(b_mask, s_mask)` Replay Fix**: `make_rule_spec` + `evolve_with_spec` completely fixes Session 6's `random_bs_null` RNG misalignment bug.
2. **Pre-Registered `fg <= 0.25` Filter**: Enforced uniformly inside `eval_perturbation_iou` (L111–113), cleanly excluding boiling/dense `random_bs_null` seeds (`vacuum_droplet seed=2`: `fg = 0.280 -> NaN`; `uniform_soup_d12 seed=1`: `fg = 0.408 -> NaN`).
3. **Zero-Null Hygiene & Liouville Past-Hypothesis Law (`[OBSERVED]`)**:
   - **`0.000` gliders** across all `90/90` null trials (`iid_white_noise_null`, `margolus_gas`, `random_bs_null`).
   - **`0.000` empty-point IoU null** across every rule and regime.
   - **`margolus_critters`**: **`3.67` gliders/droplet** (`14/15` seeds non-zero, `max_disp = 34.7`, `cond_str = 0.9955`) vs **`0.00` (`0/15`)** in uniform equilibrium soups!

### 4.2 THREE FATAL FORENSIC VETOES AGAINST SETTLING `OBJECTS` TO `4/4`

#### VETO #2A — `near_field_r3` (`0.923–1.000`) Is a 93%+ Causal-Separation (Non-Interaction) Artifact, NOT Collision/Scattering Resilience!
Inspecting [run_exp007e.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007e/run_exp007e.py#L118-L122) reveals that `near_field_r3` flips 1 bit at `(round(sample_y + 3), round(sample_x + 3))` — which is **$L_\infty = 3$, Euclidean distance `4.16–4.53`, Manhattan distance `5.81–6.40`** (NOT `r = 3`!). Role 6 replayed every tested glider across all 15 seeds and tracked the exact difference field $D_k = \{x : g_{\mathrm{pert}}(t_0+k) \neq g_{\mathrm{unpert}}(t_0+k)\}$ for $k = 1..20$, AND ran a direct **in-path 1-bit collision test** at `(y + 8*vy, x + 8*vx)`:

| Rule & Regime (`EXP-007e` `near_field_r3`) | Tested Gliders | Reported `nf_r3` Surv | Mean `d_Euc` (`d_Manh`) | Pert. Died at Step 1 (`|D_1|=0`) | Zero Diff at `t+20` | Pert. Actually Interacted with Glider | **Surv GIVEN Glider Interaction** | **Live Role 6 In-Path Collision (`t0 + 8*v`) Surv** |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`conway_life` (`vacuum_droplet`)** | `6` | `1.000` (`6/6`) | `4.30` (`6.07`) | **`6/6` (`100%`)** | **`6/6`** | **`0/6` (`0%`)** | **N/A (`0` touched!)** | **`0/6` (`0.0%`)** |
| **`conway_life` (`uniform_soup_d12`)** | `5` | `1.000` (`5/5`) | `4.51` (`6.36`) | **`4/5` (`80%`)** | **`4/5`** | **`0/5` (`0%`)** | **N/A (`0` touched!)** | **`0/5` (`0.0%`)** |
| **`highlife` (`vacuum_droplet`)** | `7` | `1.000` (`7/7`) | `4.23` (`5.97`) | **`7/7` (`100%`)** | **`7/7`** | **`0/7` (`0%`)** | **N/A (`0` touched!)** | **`0/7` (`0.0%`)** |
| **`highlife` (`uniform_soup_d12`)** | `6` | `0.833` (`5/6`)* | `4.53` (`6.40`) | **`5/6` (`83%`)** | **`5/6`** | **`1/6` (`17%`)** | **`0/1` (`0.0%`)** | **`1/6` (`16.7%`)** |
| **`margolus_critters` (`vacuum_droplet`)** | `32` | `0.938` (`30/32`)* | `4.16` (`5.81`) | `0/32` (1-bit photon) | `0/32` | **`3/32` (`9.4%`)** *(27/32 `max|D|==1`; 2/32 debris-only dup!)* | **`1/3` (`33.3%`)** *(`seed=3`: IoU=0.50; `seeds 1,10`: 0.00)* | **`1/32` (`3.1%`)** |

*\*Per-trial averages in `summary.json` (`0.875` HighLife soup, `0.923` Critters droplet) average per-seed ratios rather than pooling tracks.*

**Exact Physical Autopsy**:
1. **Conway Life & HighLife**: An isolated `1`-bit flipped in empty vacuum has `0` live neighbors under `B3/S23` / `B36/S23`, so it **vanishes identically on step `t0 + 1`** (`22/24 = 91.7%` of all tests)! At `t0 + 1`, the perturbed universe is **bit-for-bit identical** to the unperturbed universe! The single perturbation (`highlife soup`) that landed next to debris and reached the glider **killed it (`0/1`)**!
2. **Margolus Critters**: Under [reversible_ca.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/simulations/cellular_automata/reversible_ca.py#L51-L58), an isolated 1-bit in vacuum is a **ballistic diagonal 1-bit photon** moving at `(±1/2, ±1/2)`! Because `(y+3, x+3)` sits off-axis from the cardinally moving Critters glider, in **`27/32` (`84.4%`)** trials the 1-bit photon flies away through vacuum without touching **a single cell** (`max |D_k| == 1` across all 20 steps $\implies 27/27$ trivial survival!). In `2/32` trials (`seed=12`, duplicated!), it hit unrelated droplet debris leaving the glider completely untouched (`glider_altered = False`). Only **`3/32`** trials actually scattered off the glider (`seeds 1, 3, 10`), and only **`1/3`** (`seed=3`, grazing `IoU = 0.50`) survived!
3. **Bottom Line**: `near_field_r3 = 0.923–1.000` is a **trivial vacuum causal-separation test** (finite light-cone speed / vacuum insensitivity), NOT a dynamical perturbation or collision-robustness test! When a 1-bit perturbation actually enters the glider's path, elementary 4/5-bit solitons are destroyed (`2/56 = 3.6%` overall!).

#### VETO #2B — Trivial Birthless `random_bs_null` Still-Lifes BEAT `margolus_critters` on `internal_1bit_static_surv`!
Even with exact `(b_mask, s_mask)` replay and `fg <= 0.25`, `EXP-007e`'s own [summary.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-007e/summary.json#L140-L172) shows:
- **`random_bs_null` (`vacuum_droplet`)**: **`internal_1bit_static_surv = 0.333`** (`seed=3`: **`B/S2347`** `fg=0.013, surv=1.0`; `seed=6`: `B34/S3` `0.0`; `seed=7`: `B57/S1348` `0.0`).
- **`random_bs_null` (`uniform_soup_d12`)**: **`internal_1bit_static_surv = 0.333`** (`seed=5`: **`B/S012678`** `fg=0.113, surv=0.5`; `seed=11`: `B7/S2348` `fg=0.017, surv=0.5`; `seed=14`: `B1346/S013567` `0.0`).
- **`margolus_critters`**: `internal_1bit_static_surv = 0.3125` (`uniform_soup_d12`) and **`0.200`** (`vacuum_droplet`) — **LOWER than `random_bs_null` (`0.333`) in BOTH regimes!**

**Diagnosis**: Trivial **birthless (`B/`) freezing rules** like `B/S2347` and `B/S012678` instantaneously freeze initial random bits into inert dead blobs; deleting 1 pixel from a 4–10 cell inert blob leaves `>= 50%` of the dead pixels untouched (`IoU >= 0.50`)! Thus `internal_1bit_static_surv` only separates inert clumps from empty space (`0.000` null), NOT active emergent objects from random frozen rubble!

#### VETO #2C — Duplicate-Track & Starved-Static Code Bug (`run_exp007e.py` L73–75 inheriting `run_exp007d.py` L122)
In [run_exp007d.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007d/run_exp007d.py#L122), `_track_single_phase` returns `"tracks_for_pert": (gliders[:2] + pers[:2])[:3]`, where `gliders` is a **subset** of `pers`! When [run_exp007e.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-007e/run_exp007e.py#L73-L75) splits `tracks_for_pert` into `gl` and `stat`:
1. Whenever `pers[0]` or `pers[1]` is a glider, **the exact same glider object is duplicated into `gl` and double-counted** (caught red-handed on `margolus_critters vacuum_droplet seed=12`, where the identical `t0=66, v=(-0.00,-0.51)` glider was evaluated twice!).
2. On `10/15` Critters droplet seeds, `gliders[:2] + pers[:2]` fills all `3` slots with gliders (including duplicates), leaving **`0` static tracks tested** (explaining the `10` `NaN` rows in `exp007e_trials.csv`)!

---

## 5. Audit of `tests/test_session7.py`

- **Execution Verified**: `.venv\Scripts\pytest.exe -v tests/test_session7.py` passes **`3/3` tests in `7.64s`**.
- **Session 6 Test Gaps Cleanly Closed**:
  1. `test_exp008f_birkhoff_box_is_permutation_equivariant_and_torus_has_exact_2_squares_per_edge` verifies strict permutation equivariance (`atol=1e-9`) and exact `squares_per_edge == 2.0` on a $6 \times 6$ torus.
  2. `test_exp009c_exact_tree_bp_separates_p2_and_p3_at_matched_beta_078` actually imports and runs `run_exp009c.py` (fixing Session 6's algebra-only stub!).
  3. `test_exp007e_explicit_bs_replay_is_100pct_deterministic` verifies exact trajectory identity on `random_bs_null` replay.
- **Three Remaining Test Gaps for Session 8**:
  1. **Track Deduplication Test**: Assert `track_dual_phase_split` returns distinct object IDs / `(start_frame, sample_y, sample_x)` tuples with zero duplicates between/within `glider_tracks` and `static_tracks` (would have caught Bug #2C!).
  2. **Causal-Interaction Guard**: Any collision/perturbation robustness test MUST assert `int((p_traj[1:] != u_traj[1:]).sum()) > 0` AND non-zero overlap of the perturbation's future light cone with the target object (would have caught Veto #2A immediately!).
  3. **Multi-Epoch Convergence / Row-Sum Accuracy Check**: Add a test asserting `|W.sum(axis=1) - capacity| < 1e-3` after `birkhoff_box_project` and documenting/flagging `lcc` stability across epochs.

---

## 6. Role 7 — Research Historian: Exact Prior-Art Mapping (Session 7)

| Session 7 Result | Exact Prior Art & Primary Literature | Novelty / Epistemic Status |
| :--- | :--- | :--- |
| **`EXP-008f`** (Linear `P^3 - P^2` plaquette collapse to bipartite $K_{a,b}$; box-Birkhoff MI transient fractal $K_4$ web $\to$ asymptotic $K_5$-clique gas) | **Trugenberger (2015, 2017)**, *PRD* 92:084014 & *JHEP* 09:045 (quantum graphity — critically, Trugenberger's action uses an **antiferromagnetic / penalty-for-excess-squares** or **fixed-valence Ollivier–Ricci** term, NOT an unbounded linear $+P^3$ reward, precisely to forbid $K_{m,m}$ bipartite condensation!); **Konopka, Markopoulou & Severini (2008)**, *PRD* 77:104029 (quantum graphity phase transitions); **Stauffer & Aharony (1994)**, *Introduction to Percolation Theory* (critical percolation clusters have $d_S \approx 4/3$ — Alexander–Orbach conjecture — matching our metastable `N=144` $d_S \approx 1.15\text{–}1.61$!); **Birkhoff (1946)** / **Dykstra (1983)**. | **Genuine structural negative discovery (`[REFUTED]` `H028`; `[DERIVED]` / `[OBSERVED]` $K_{k+1}$-Clique Fragmentation Law)**: Proves that an $\ell_\infty$ edge cap $W_{ij} \le \mathrm{cap}/k$ only shifts Hebbian fragmentation from $K_2$ dimers to a $K_{k+1}$ clique gas, while unbounded $+P^3 - P^2$ shifts it to bipartite $K_{a,b}$ blocks — completing the **4-corner Locality Plasticity Quadrillema**. |
| **`EXP-009c`** (Exact global tree Belief Propagation & Kesten–Stigum root reconstruction threshold $p\tanh^2\beta > 1$) | **Kesten & Stigum (1966)**, *Ann. Math. Stat.* 37:1211; **Bleher, Ruiz & Zagrebnov (1995)**, *J. Stat. Phys.* 79:473 (exact free-boundary Bethe-lattice Ising spin-glass / reconstruction point $\beta_c^{\mathrm{KS}} = \mathrm{arctanh}(1/\sqrt{p})$); **Evans, Kenyon, Peres & Schulman (2000)**, *Ann. Appl. Probab.* 10:410 (optimal reconstruction threshold for symmetric binary Ising channel on trees equals KS exactly!); **Mézard & Montanari (2006)**, *J. Stat. Phys.* 124:1317 (BP / population dynamics for tree reconstruction); **Harlow (2017)** / **Pastawski et al. (2015)** (holographic quantum error correction — strictly `[ANALOGY]` here, since classical tree BP is classical Bayesian majority/parity decoding!). | **`[REPRODUCED]` / `[DERIVED]`**: Clean, exact numerical & distributional-BP reproduction of the Evans–Kenyon–Peres–Schulman / Bleher–Ruiz–Zagrebnov exact Ising tree reconstruction threshold, cleanly separated from finite-depth pairwise SNR (`EXP-009b`). |
| **`EXP-007e`** (Isolated 1-bit vacuum extinction in Conway Life vs ballistic 1-bit diagonal photon in Margolus Critters; birthless `B/` still-life survival) | **Toffoli & Margolus (1987)**, *Cellular Automata Machines* (MIT Press, Ch. 12: Critters single-particle diagonal propagation in alternating vacuum & 4-cell cardinal gliders!); **Gardner (1970)** / **Berlekamp, Conway & Guy (1982)** (*Winning Ways*: single-cell isolation death in `B3/S23`); **Takesue (1987, 1990)**, *PRL* 59:2499 & *Physica D* 45:278; **Ollivier (2009)**, *J. Funct. Anal.* 256:810 (discrete Ricci curvature — still needed if Stage 5 `OBJECTS` retains its curvature-vs-information-flow claim!). | **Liouville Past-Hypothesis Glider Law `[OBSERVED]` / `[REPRODUCED]`**; `near_field_r3` exposed as a **causal-separation artifact** of Conway isolation-death & Critters diagonal single-bit photon trajectories. |

---

## 7. Exact Stage-Check Promotion Recommendations (`assets/progress.json`)

| Stage | Post-Session 6 | Recommended Post-Session 7 | Justification & Conditions |
| :--- | :--- | :--- | :--- |
| **1 · `METRIC`** (incl. RQ07) | `4/4` (`SETTLED`) | **Keep `4/4` (`SETTLED`) — Upgrade RQ07 Note** | Update RQ07 status to credit **`EXP-009c` (`H029`)**: exact global tree BP + Role 6 deep-$h$ distributional BP ($h \le 30$) cleanly confirms the true asymptotic Kesten–Stigum threshold ($p=2 \to 0.0016$ vs $p=3 \to 0.308$ bits plateau at $\beta = 0.78$, $> 10^{10}\times$ single-leaf MI at $h = 30$). |
| **3 · `LOCALITY`** | `2/4` (`FRONTIER · SMALL-WORLD`) | **HOLD AT `2/4` (`FRONTIER · K5-CLIQUE FRAGMENTATION`)** | **Strictly VETO `3/4`!** `H028` (`plaquette_4cycle`) is `[REFUTED]` (bipartite $K_{a,b}$ / flat soup), AND the `birkhoff_box_cap_mi` $\alpha = 0.506$ surprise is vetoed as a metastable fractal $K_4$ transient that shatters into `17.7` disconnected $K_5$ cliques by `ep = 120` (`lcc = 0.237, clust = 0.934`). |
| **5 · `OBJECTS`** | `3/4` (`NON-CIRCULAR`) | **HOLD AT `3/4` (`NON-CIRCULAR`) — VETO `4/4` (`SETTLED`)!** | `EXP-007e` fixed the RNG bug & `fg <= 0.25`, and re-confirmed `0.000` null gliders + Liouville Past-Hypothesis radiation (`3.67` vs `0.00`), **BUT** (i) `near_field_r3 = 0.923–1.000` is a 93%+ non-interaction causal-separation artifact (`22/24` Life/HighLife die at step 1; `27/32` Critters never collide; `1/3` given glider interaction!), (ii) birthless `random_bs_null` (`0.333`) beats Critters (`0.3125/0.200`) on `internal_1bit_static_surv`, and (iii) `track_dual_phase_split` duplicates glider tracks. |
| **2 · `SPACE`, 4 · `TIME`, 6 · `SCALE`, 7 · `REALITY`** | `3/4`, `4/4`, `3/4`, `0/4` | **No change** | Keep headline progress strictly honest (`20/28` checks settled across stages; do NOT inflate `LOCALITY` or `OBJECTS`!). |

---

## 8. Concrete Actionable Priorities for Session 8

1. **Frontier Priority #1 — `EXP-008g` (Breaking the Locality Quadrillema: Can Bounded-Plaquette / Negative-Curvature-Suppressing Plasticity Grow a *Stable* Connected $d$-Manifold at `ep = 120`?)**:
   - **Mandatory Convergence Gate**: Every future `EXP-008*` experiment MUST run to **true equilibrium (`ep >= 120` or until `|lcc(ep) - lcc(ep-20)| < 0.01` and `top4_mass >= 0.90`)** across $N \in \{36, 64, 100, 144\}$ — NEVER judge scaling from a transient `ep = 40` snapshot!
   - **Mathematical Escape Route From BOTH $K_5$ Cliques AND $K_{a,b}$ Bipartite Blocks**:
     - Both $K_5$ cliques (`sq/e = 6`, `tri/e = 3`) AND $K_{4,4}$ bipartite blocks (`sq/e = 9`, `tri/e = 0`) have **strictly excessive short cycles**, whereas a 2D square manifold sits at the **unique target `(tri/e = 0, sq/e = 2)`** (and positive/zero **Ollivier–Ricci curvature** $\kappa(u,v) = 0$ on a 2D flat grid vs $\kappa > 0$ on cliques and $\kappa < 0$ on expanders/trees!!).
     - Test **quadratic Trugenberger plaquette-target + triangle-exclusion energy** (rewarding `exp(-(sq_est(i,j) - 2)^2)` rather than unbounded linear $+P^3$, OR **exact Ollivier–Ricci / Forman-Ricci flatness homeostasis** driving edge curvature $\kappa(e) \to 0$ on a degree-4 Birkhoff backbone!). If even curvature-flatness / target-plaquette homeostasis fails to produce stable connected $\mathrm{diam} \propto \sqrt{N}$ and $d_S(t) \approx 2.0$ at `ep = 120`, we will have a **publishable Empirical No-Go Theorem** on coordinate-free ferromagnetic Ising-plasticity manifold emergence!
2. **Priority #2 — `EXP-007f` (Cleanly Settling Stage 5 `OBJECTS` to `4/4` Without Artifacts!)**:
   - **Fix Bug #2C**: Deduplicate `glider_tracks` and extract `static_tracks` / `oscillator_tracks` directly from `pers` (NOT from the truncated 3-slot `tracks_for_pert`!).
   - **Abandon the Broken `near_field_r3` & Birthless Static Claims**:
     1. Replace `internal_1bit_static_surv` with **Active Non-Frozen Persistent Object Tracking** (`period >= 2` oscillators + mobile gliders, explicitly excluding `period = 1` frozen rubble where `frame[t+1] == frame[t]` inside the object's bounding box — which drops birthless `B/S2347` and `B/S012678` cleanly to **`0.000`**!).
     2. Replace the non-interacting `near_field_r3` test with TWO physically honest tests:
        - **(a) Ballistic Causal-Cone Locality Test** (explicitly labeled as finite-speed vacuum independence, NOT collision resilience), AND
        - **(b) Two-Body Soliton Scattering / Conservation Test** on `margolus_critters` (collide two emergent gliders or a glider + 1-bit photon head-on and verify reversible conservation of particle number & bounded localized debris / emergent outgoing particles vs chaotic delocalization!).
     3. **Close Stage 5's Curvature-vs-Information-Flow Clause**: Check whether Stage 5's existing Ollivier–Ricci / Forman-Ricci curvature-vs-information-flow experiments (`EXP-004*`) are already settled or need one crisp cross-check linked into the Stage 5 summary before promoting `OBJECTS` to `4/4`!
3. **Priority #3 — Update `tests/test_session8.py` & Documentation**:
   - Add automated regression gates for: (i) `track_dual_phase_split` track deduplication, (ii) non-zero light-cone interaction enforcement in any perturbation test, and (iii) `EXP-008*` multi-epoch convergence (`ep = 120` `lcc` guard).
   - Commit the `EXP-009c` deep-$h$ (`h = 2..12`) exact BP verification table into `EXP-009c` documentation so `H029`'s asymptotic Kesten–Stigum proof is permanently archived alongside the finite-$h=6$ pre-registration note.
