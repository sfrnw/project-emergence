# Project Emergence — Research Report (Сессия 3, детальный технический отчёт)

**Дата:** 2026-12-23 | **Сессия:** 3 | **Тесты:** `42/42 pytest` | **GPU:** NVIDIA RTX A500 (CuPy/cuSPARSE с `CUPY_ACCELERATORS=""`)

---

## 1. Главное открытие или результат дня

Сессия 3 завершила прохождение всех 8 направлений дорожной карты, впервые задействовала GPU RTX A500 на графах до $N=6146$, дала точное алгебраическое доказательство в `mathematics\proofs\symmetric_binary_correlation_metric_theorem.md` и прошла жёсткий независимый аудит Роли 6 (`reports\negative_results\adversarial_review_session3.md`), который выявил три серьёзных протокольных бага и спас проект от ложноотрицательного вывода по H015.

1. **EXP-008b (`H016 [REFUTED]`, дилемма разреженности–связности `[OBSERVED]`)**: `hebbian_l1_sparse` даёт вневыборочный `oos_mi_locality_ratio = 12.75x`, но распадается на `6.47` клик (`clustering = 0.317`, `lcc = 0.646`); `lateral_inhib_strong` обнуляет клики (`clustering = 0.000`, `k_eff = 5.68`, `Jaccard = 0.961`), но всё равно дробится на `4.0` фрагмента (`lcc = 0.819`).
2. **EXP-002c (RTX A500 GPU, `12.81 с`)**: точная калибровка `ctrl_1d_ring_2048` (`d_S_rw = 1.001`), `ctrl_2d_torus_4096` (`2.008`), `ctrl_3d_torus_4096` (`3.066`) и исправленного связного `ctrl_erdos_renyi_1024_k8` (`5.887`, `diam = 6`). Конфлюэнтный фрактал `C04_confluent_diamond_sync` ($N=2732$) дал `d_S_rw = 1.958`, `CV_deg = 1.155`, доказав, что конфлюэнтность не гарантирует многообразие. `C02`/`C03` **ветированы за циркулярность** (явные 2D-грани).
3. **EXP-001c (`H015 [UNKNOWN]` — ВЕТО Роли 6; H006 окончательно закрыта `[OBSERVED]`)**:
   - Нечётный Вольф (`cps=3`) при $\beta=1.0$ дал $T_{\mathrm{eff,abs\_mag}} \sim 1400$–$1470$, $H = 1.000$, подтвердив равновесное насыщение (`lattice_2d`: `0.433`, `regular`: `0.021`, `tree`: `0.982`).
   - В Part 1 фиксированное `cps=3` при росте $N \to 256$ вызвало сильную автокорреляцию (`ac1 = 0.920` на дереве), ложно обрушив склейку. Независимая проверка Роли 6 при `cps=60` на $N=144$ сразу вернула **`lattice_2d`: `F1=1.000, ρ_S=1.000`**, **`erdos_renyi`: `F1=1.000, ρ_S=1.000`**, **`tree`: `F1=0.997, ρ_S=0.882`**!
4. **Теорема о симметричных двоичных переменных (`[DERIVED]`)**: доказано, что при $P(X_i=1)=1/2$ обе меры $1-|\rho|$ и $d_{\mathrm{TV\text{-}ind}}$ являются точными псевдометриками. Роль 6 дополнила теорему асимметричным контрпримером `Bern(2/3)` AND-коллайдера, нарушающим `d_TV_ind` на `18.52%`.
5. **EXP-006 (`H017` разделённый вердикт)**: Kauffman RBN $K=2$ (`\lambda_D = 0.987`, `\alpha = 1.502`, `KS = 0.075`) точно **`[REPRODUCED]`**; Conway Life SOC **`[REFUTED]`** (`KS = 0.404`); `H17a` (2D $\mathbb{Z}_2$) понижена до **`[UNKNOWN]`** до внедрения периодических FK-кластеров и многомасштабного скейлинга по $L$.
6. **EXP-007 (`H018 [UNKNOWN]` — ВЕТО Роли 6)**: чистый белый шум дал `266` «устойчивых» и `188` «подвижных» ложных треков — трекер подлежит полной замене в Сессии 4.

---

## 2–12. Сводные таблицы, критика и план Сессии 4

- **Полный аудит Роли 6 + Роли 7**: [reports\negative_results\adversarial_review_session3.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/reports/negative_results/adversarial_review_session3.md).
- **Новое математическое доказательство (с дополнением Claim 2 и контрпримером `p=2/3`)**: [mathematics\proofs\symmetric_binary_correlation_metric_theorem.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/mathematics/proofs/symmetric_binary_correlation_metric_theorem.md).
- **Визуализации Сессии 3**: `visualizations\EXP-001c\`, `visualizations\EXP-002c\`, `visualizations\EXP-006\`, `visualizations\EXP-007\`, `visualizations\EXP-008b\`.
- **План Сессии 4 (выполняется немедленно)**:
  1. **EXP-001d**: масштабированный Вольф (`ac1 < 0.10`) + FWER-порог / L1-псевдоправдоподобие для H015 до $N=256$ + экспериментальный тест контрпримера `Bern(2/3)` для `d_TV_ind`.
  2. **EXP-007b**: периодический тор + IoU / жёсткая стабильность формы (`size_std <= 0.5`) + прямолинейность траектории ($\ge 0.85$) + обязательный тест **`0.0` подвижных треков на белом шуме** + реальный тест 1-битного возмущения.
  3. **EXP-006b**: многомасштабный скейлинг $L \in \{16, 24, 32, 48\}$ с периодическими кластерами Фортюэна–Кастелейна для 2D Изинга vs шумного большинства + графы переписывания как 4-й субстрат.
  4. **EXP-002d**: запрет явных 2D-граней; только чисто 1D-графовые / гиперграфовые конфлюэнтные правила с точным `nx.is_isomorphic` и `n_probes=512` на GPU RTX A500.
  5. **EXP-008c**: исправленные метрики при субкритической ёмкости (`capacity = 0.85`), условная кросс-энтропия (биты/шаг) вместо 0-1 точности и фильтр `W > 0`.
