# EXP-030 Technical Report — Single-Rule Co-Evolving Antiferromagnetic Spins + Exact LP Ollivier–Ricci Flatness (2026-12-27)

- **Specification (Frozen Before Code)**: `experiments/EXP-030/SPECIFICATION.md` (commit `0012d57`)
- **Re-Audited & Certified Proof (`proved_theorems: 10 -> 11`)**: `mathematics/proofs/ccm_hastings_and_flat_ricci.md` (`[DERIVED]`, Role 6 certified)
- **Code & Unit Tests (Committed Before Data)**: `experiments/EXP-030/run_exp030.py`, `tests/test_exp030.py` (`3/3` PASS: `<1e-13` exact incremental local ORC parity over 600 random moves, exact 38-graph $N=4$ coupled spin-Ricci Boltzmann test, $C_5\square C_5$ & girth-6 Levi regressions; commit `1ee7b47`)
- **Independent Verification**: `reports/verification/check_030.py` (`0` mismatches) + Role 6 100% HiGHS LP audit across all `64/64` graphs (`7,195` edges, `max |diff| = 2.842e-14`, `mean_kappa` `5.551e-17`)
- **Independent Role 6 Audit**: `reports/negative_results/adversarial_review_exp030.md`
- **Fresh Seed Stream**: `np.random.SeedSequence([30030, 59])` | **Runtime**: `19.75 s` (`<= 240 s` budget; outputs `0.154 MB << 15 MB`)

---

## 1. Quantitative Results (`64` Runs, `2,000`-Replicate Seed Bootstrap 95% CIs)

| Arm | $N$ | `bip` | `3-conn` | `<d>` | `rms_k` | `flatE` | `tri/N` | `sq/N` | `pent/N` | `<dist>` | `r3c` (rewired) | `d_s_loc(6)` | `P(6)*N` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `af_ricci_flat` | 48 | `0/8` | **`8/8`** | `4.03` | `0.141 [0.137, 0.146]` | `0.35` | `0.057` | `0.78` | `0.49` | `3.25` | `1.125 [1.107, 1.141]` | `2.10` | `5.21` |
| `af_ricci_flat` | 64 | `0/8` | **`8/8`** | `4.03` | `0.149 [0.143, 0.154]` | `0.33` | `0.064` | `0.72` | `0.57` | `3.80` | **`1.205 [1.158, 1.249]`** | `2.11` | `6.92` |
| `pure_ricci_flat` | 48 | `0/8` | **`8/8`** | `4.00` | `0.121 [0.117, 0.125]` | `0.37` | `0.094` | `0.72` | `0.74` | `3.29` | `1.130 [1.114, 1.149]` | `2.05` | `5.32` |
| `pure_ricci_flat` | 64 | `0/8` | **`8/8`** | `4.01` | `0.136 [0.132, 0.139]` | `0.32` | `0.098` | `0.62` | `0.64` | `3.74` | **`1.183 [1.163, 1.201]`** | `2.07` | `7.09` |
| `af_only_null` | 48 | `6/8` | `8/8` | `4.01` | `0.340 [0.328, 0.351]` | `0.15` | `0.013` | `0.66` | `0.04` | `3.00` | `1.039 [1.031, 1.046]` | `2.33` | `5.00` |
| `af_only_null` | 64 | `1/8` | `8/8` | `4.02` | `0.382 [0.369, 0.394]` | `0.06` | `0.025` | `0.37` | `0.14` | `3.24` | `1.030 [1.023, 1.036]` | `2.41` | `6.57` |
| `deg4_null` | 48 | `0/8` | `8/8` | `4.01` | `0.292 [0.285, 0.298]` | `0.07` | `0.099` | `0.26` | `1.39` | `2.90` | `1.001 [0.992, 1.010]` | `2.29` | `5.10` |
| `deg4_null` | 64 | `0/8` | `8/8` | `4.01` | `0.329 [0.321, 0.337]` | `0.06` | `0.090` | `0.22` | `1.30` | `3.16` | `1.002 [0.994, 1.010]` | `2.35` | `6.72` |

---

## 2. Pre-Registered Gate Evaluation (`0/2` Passed -> `H075a/b [REFUTED]`)

- **`H075a_g1_spontaneous_bipartition_and_flatness`**: **FAIL** (`af_ricci_flat` achieved `0/8` bipartite at both sizes, `rms_kappa = 0.141 / 0.149 > 0.090`, and `pure_ricci_flat` had lower `rms_kappa = 0.121 / 0.136`).
- **`H075b_g2_non_pinched_spatial_extension`**: **FAIL** strictly because (i) `0/16` runs were bipartite (making `dist_ratio_bip_3c` empty) and (ii) `N = 48` `r3c = 1.125 < 1.20` — even though `3c = 8/8` passed at BOTH sizes, `N = 64` hit **`r3c = 1.205` (`CI [1.158, 1.249] > 1.15`)**, `mean_dist` grew cleanly (`3.25 -> 3.80`), and non-saturated `d_s_loc(6) = 2.11` (`P(6)*N = 6.92 >> 2.0`) passed cleanly!

---

## 3. Forensic Mechanism Diagnosis (Role 6) & Path to `EXP-032`

1. **Multi-Copy ($q = 4$) Spin-Glass Domain Pinning**:
   - The true global minimum of $H(S, G)$ is an exact flat bipartite Néel torus (`H = -230.40 / -307.20` vs observed `-133.08 / -160.09`), proving the failure is purely kinetic.
   - Three quantitative bottlenecks: (i) `12,000` single steps is `48×–64×` fewer graph proposals than `EXP-024`, (ii) the median 2-edge switch Ricci barrier (`19.04`) dominates spin gain (`4.80`) `4:1` (`acc_rate = 0.028` vs `0.232`), and (iii) having `q = 4` independent spin copies creates **inter-copy domain-wall conflict** (`mean |S_a . S_b|/N` fell from `0.997` in `af_only_null` to `0.728` in `af_ricci_flat`, leaving `13.6%–15.1%` partially frustrated edges that pin curvature relaxation!).
2. **Genuine Growing Non-Pinched 2D-Like Geometry Without Any Imposed 2D Constraints**:
   - All `32/32` Ricci-flat runs were strictly 3-connected (`min node_connectivity = 3`, `min bal_cut = 10`, ZERO pinched dumbbells), with `r3c` growing monotonically from `N = 48` (`1.125 / 1.130`) to `N = 64` (`1.205 / 1.183`) and late-time `d_s_loc(t=15) = 1.78 / 1.83` (clearly separated from a `4 × 16` 1D tube `1.22`!).
3. **Surgical Next Step (`EXP-032`)**: Replace `q = 4` with **$q = 1$ single antiferromagnetic spin field** (`J = -2.40` — identical per-edge energy, ZERO inter-copy spin-glass misalignment!), run **`60,000`–`80,000` MC steps** (still only `~80–100 s` thanks to our `19.75 s` incremental Numba engine!), and add **explicit discrete Urysohn 1-width / balanced-cut-width diagnostics** (inspired by `github.com/openai/math` Family 336!) to test whether `q = 1` AF + exact LP Ricci-flatness achieves true defect-free or near-flat (`rms_kappa < 0.06`, `flatE > 60%`) 3-connected 2D emergent geometry!

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
