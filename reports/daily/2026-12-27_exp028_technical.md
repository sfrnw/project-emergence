# EXP-028 Technical Report — Stress-Testing the Coherence–Curvature Model (`arXiv:2511.13423v3`) & Exact LP Ollivier–Ricci Flatness (2026-12-27)

- **Specification (Frozen Before Code)**: `experiments/EXP-028/SPECIFICATION.md` (commit `97ac77d`)
- **Accompanying Proof (Revised after Role 6 Veto; Pending Re-Audit)**: `mathematics/proofs/ccm_hastings_and_flat_ricci.md` (`proved_theorems` held at `10`)
- **Live-Verified Frontier Citation Added (`verified_papers: 45 -> 46`)**: Jorge Lamas (2026), `arXiv:2511.13423v3` (revised 2026-12-09) in `literature/bibliography.bib` and `literature/index.md`
- **Code & Tests (Committed Before Data)**: `experiments/EXP-028/run_exp028.py`, `tests/test_exp028.py` (`3/3` PASS: HiGHS LP `< 1e-12`, bit-exact `0.0` vertex-relabeling invariance, exact 38-graph $N=4$ Boltzmann detailed balance, commit `5030c38`)
- **Independent Verification**: `reports/verification/check_028.py` (`0` mismatches) + Role 6 full-ensemble SciPy HiGHS LP audit of all `64/64` graphs (`13,302` edges, `max |diff| = 3.638e-12`, `mean_kappa` `1.665e-16`)
- **Independent Role 6 Audit**: `reports/negative_results/adversarial_review_exp028.md`
- **Fresh Seed Stream**: `np.random.SeedSequence([28028, 53])` | **Runtime**: `94.69 s` (`<= 240 s` budget; outputs `0.113 MB << 15 MB`)

---

## 1. Quantitative Results (`64` Runs, `2,000`-Replicate Seed Bootstrap 95% CIs)

| Arm | $N$ | `<d>` | `H_ccm` | `mean_k` | `rms_k` | `mean_dist` | `dist_ratio` | `d_s[2..16]` | `d_h` | `tri/N` | `sq/N` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ccm_lamas_no_hastings` | 32 | `11.67 [8.89, 15.23]` | `-4.41` | `+0.179` | `0.197` | `1.66` | `0.998 [0.996, 1.000]` | `2.10` | `1.37` | `12.62` | `165.17` |
| `ccm_lamas_no_hastings` | 48 | `4.74 [4.39, 5.17]` | `-1.24` | `-0.176` | `0.222` | `2.58` | `0.988 [0.983, 0.994]` | `2.38` | `1.91` | `0.28` | `0.91` |
| `ccm_lamas_exact_mh` | 32 | `18.73 [18.29, 19.28]` | `-9.79` | `+0.311` | `0.314` | `1.40` | `1.000 [1.000, 1.000]` | `2.01` | `0.70` | `32.61` | `429.63` |
| `ccm_lamas_exact_mh` | 48 | `25.56 [25.04, 26.13]` | `-11.11` | `+0.278` | `0.280` | `1.46` | `1.000 [1.000, 1.000]` | `2.46` | `0.85` | `56.74` | `1039.46` |
| `ccm_lamas_zero_curv` | 32 | `10.51 [8.37, 12.88]` | `-3.33` | `+0.153` | `0.185` | `1.73` | `0.999 [0.995, 1.002]` | `2.10` | `1.43` | `7.37` | `68.59` |
| `ccm_lamas_zero_curv` | 48 | `5.02 [3.66, 6.44]` | `-0.73` | `-0.105` | `0.196` | `2.91` | `0.983 [0.968, 0.994]` | `2.20` | `1.86` | `0.57` | `2.95` |
| `ricci_flat_exact_mh` | 32 | `4.02 [4.01, 4.05]` | `-0.49` | `-0.047` | `0.108` | `2.62` | `1.035 [1.022, 1.044]` | `1.95` | `1.53` | `0.06` | `0.61` |
| `ricci_flat_exact_mh` | 48 | `4.01 [3.99, 4.02]` | `+0.10` | `-0.061` | `0.135` | `3.44` | `1.185 [1.124, 1.283]` | `1.92` | `1.48` | `0.12` | `0.63` |

---

## 2. Pre-Registered Gate Evaluation (`0/4` Passed -> `H074a/b/c [REFUTED]`)

- **`H074a_g1_hastings_dense_collapse`**: **FAIL** strictly at `N = 32` (`ccm_lamas_no_hastings` already drifted dense `<d> = 11.67 > 7.0`), while **PASSING** decisively at `N = 48` (`ccm_lamas_exact_mh` `<d> = 25.56` vs `4.74`, `H_ccm = -11.11` vs `-1.24`).
- **`H074b_g2_lamas_no_spatial_extension`**: **FAIL** strictly on `N = 32` (`mean_kappa = +0.179` because no-Hastings collapsed dense) and `N = 48` (`rel_dist = 11.4% > 10%` vs `zero_curv`, actually shorter than zero-curv), while `dist_ratio <= 1.05` passed at both sizes (`0.998`, `0.988`, `8/8 < 1.000` at `N = 48`).
- **`H074c_g3_ricci_flat_convergence`**: **FAIL** strictly on `N = 48` (`rms_kappa = 0.135 > 0.120`), while passing `N = 32` (`rms_kappa = 0.108`, `<d> = 4.02`) and `<d> = 4.01` at `N = 48`.
- **`H074c_g4_emergent_spatial_extension`**: **FAIL** strictly on `N = 32` (`dist_ratio = 1.035 < 1.15`), while passing `N = 48` (`dist_ratio = 1.185`, CI `[1.124, 1.283]`, `d_s = 1.92`, `mean_dist = 3.44 > 2.58`).

---

## 3. Forensic Synthesis & Proof Audit (Role 6)

1. **Quantitative Critique of `arXiv:2511.13423v3`**:
   - Restoring exact Hastings restores $\binom{M_{\max}}{m}$ combinatorial entropy (`+0.37..+0.47` edges/step drift -> dense diameter-2 cliques `<d> = 18.73 / 25.56`). Omitting Hastings flattens the bare prior to a 1D edge random walk whose Fiedler push $-\Delta\lambda_2 \propto 2/N$ falls below fixed $\beta = 0.0091$ + curvature penalty at `N = 48`, producing sparse small-world expanders (`dist_ratio = 0.988`).
   - Fixed-window $d_s[2..16]$ is invalid on small graphs: even **complete graphs $K_{32}, K_{48}, K_{100}$** yield $d_s[2..16] = 1.945, 2.397, 3.266$ (and `ccm_lamas_exact_mh` diameter-2 cliques yield `2.46`) purely from finite-size saturation $P_{\mathrm{ret}}(t) \to 1/N$ (`loc d_s(15) = 0.01–0.06`).
2. **Geometric Audit of `ricci_flat_exact_mh` at `N = 48`**:
   - Graphs are defect-rich quasi-flat sparse networks (`31.6%` exact flat edges `|k|<1e-9`, `52.1%` negative, `29.3%` edges in 2 squares, `3–9` triangles and `31–54` pentagons per graph), NOT defect-free 2D sheets.
   - Outlier `s2` (`dist_ratio = 1.509`) is a 1-vertex pinched dumbbell (articulation vertex `35` splits it into `27` and `20`, `bal_cut = 2`, `lambda_2 = 0.0537`); the other 7 non-pinched 3–4-connected seeds average `dist_ratio = 1.139` (`< 1.15`).
3. **Proof Revision (`ccm_hastings_and_flat_ricci.md`)**: All 4 Role 6 counterexamples/fixes ($a,b \ge 6$ since $C_5 \square C_5$ has $\kappa = +1/8$; no $3$-, $4$-, or $5$-cycles for $\kappa = -1/2$; Fiedler vertex-connectivity bound $\lambda_2 \le 4$ on $N \in [10, 187]$; $b(G') \le |E|+1$) have been patched; `proved_theorems` stays **`10`** pending independent re-audit in the next session.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
