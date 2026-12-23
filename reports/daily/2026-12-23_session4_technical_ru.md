# Технический научный отчёт — Project Emergence (Сессия 4)

**Дата**: 2026-12-23  
**Сессия**: 4 (Ремедиация вето Сессии 3, формальные теоремы, GPU-масштабирование `n_probes=512`, аудит Role 6 + Role 7)  
**Репозиторий**: `https://github.com/sfrnw/project-emergence` (ветка `main`)

---

## 1. Исполнительное резюме
В Сессии 4 были спроектированы, пререгистрированы, выполнены, протестированы и подвергнуты независимому форензик-аудиту Role 6 + Role 7 пять вычислительных экспериментов (`EXP-001d`, `EXP-002d`, `EXP-006b`, `EXP-007b`, `EXP-008c`), а также завершены две формальные математические теоремы (`symmetric_binary_correlation_metric_theorem.md` с дописанным доказательством Claim 2 и новая `pure_edge_confluent_nogo_theorem.md` с патчами Role 6). Все 46 автотестов (включая `tests\test_session4.py`) пройдены. Приняты все 3 вето и 2 патча доказательства от независимого рецензента ([adversarial_review_session4.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/reports/negative_results/adversarial_review_session4.md)).

## 2. Исследованные научные вопросы
- **RQ01 / RQ10**: Преодолевает ли $N$-масштабированный Вольф + FWER-сшивка по матрице точности горизонт корреляционной длины до $N = 256$ (`EXP-001d`, `H015`)? Нарушает ли `Bern(2/3)` AND-коллайдер `d_TV_ind` ровно на $5/27$ (`H009b`)?
- **RQ02 / RQ15**: Существуют ли нециркулярные (без 2D-граней) чистые графовые переписывания, дающие устойчивое многообразие ограниченной степени $d \ge 2$ (`EXP-002d`, `H019`)?
- **RQ09 / RQ10**: Воспроизводится ли класс универсальности 2D Изинга через многоразмерный FSS ($L = 16..48$) и периодические кластеры Фортюина–Кастелейна (`EXP-006b`, `H017a`)?
- **RQ11 / RQ12**: Можно ли полностью обнулить галлюцинации трекера на белом шуме и выделить спонтанные баллистические глайдеры (`EXP-007b`, `H018`)?
- **RQ03 / RQ15**: Способна ли субкритическая пластичность по частным корреляциям (`capacity = 0.85`) преодолеть дилемму разреженности–связности–кластеризации (`EXP-008c`, `H020`)?

## 3. Обзор литературы и приоритет (Role 7)
База верифицированных первичных источников: **45 статей** (`literature\verified_papers.json`, 100% live-проверка Crossref/arXiv API). В Сессии 4 Role 7 соотнёс новые результаты с классическим приоритетом:
- `EXP-001d` (`H015`): линейно-откликовое обращение ковариационной матрицы на парамагнитной модели Изинга воспроизводит классическое восстановление структуры MRF (Ravikumar–Wainwright–Lafferty 2010; Bresler 2015) — строго `[REPRODUCED]`.
- `EXP-002d` (`C05_pure_edge_triangle`): точное совпадение с псевдофрактальной сетью Дороговцева–Гольцева–Мендеса (2002); ограничение древесной ширины $\mathrm{tw}(G_g) \le \max(\mathrm{tw}(G_0), \mathrm{tw}(H+ab))$ опирается на 2-суммы Робертсона–Сеймура.
- `EXP-006b`: 2D изотропная модель голосования большинства доказанно принадлежит классу 2D Изинга ($p_c = 0.0750(1)$, de Oliveira 1992); универсальный кумулянт Биндера на торе $U_4^* = 0.6107$ (Kamieniarz & Blöte 1993); FK-экспонента $\tau_{\mathrm{FK}} = 31/15 \approx 2.0667$.
- `EXP-007b`: правило Critters (Toffoli & Margolus 1987) определяется сохранением `k == 2` (не инверсией).
- `EXP-008c`: коллапс в димеры соответствует неустойчивости двустохастической нормализации Биркгофа–Синкхорна в сочетании с вычитательной L1-регуляризацией (Miller & MacKay 1994).

## 4. Математическая формализация
1. **Symmetric-Binary Metric Theorem `[DERIVED]`** ([symmetric_binary_correlation_metric_theorem.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/mathematics/proofs/symmetric_binary_correlation_metric_theorem.md)): Claim 1 и Claim 2 доказаны полностью; $2\,\mathrm{TV}(p_{ij}, p_i\otimes p_j) = 4|\mathrm{Cov}(X_i,X_j)| = |\rho|$ при $p_i = p_j = 1/2$. При $p = 2/3$ для AND-коллайдера $d_{\mathrm{TV\text{-}ind}}(1,2)+d_{\mathrm{TV\text{-}ind}}(2,3) = 22/27 < 1 = d_{\mathrm{TV\text{-}ind}}(1,3)$ (избыток $5/27 = 18.52\%$).
2. **Pure 1-Edge Confluent No-Go Theorem `[DERIVED]`** ([pure_edge_confluent_nogo_theorem.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/mathematics/proofs/pure_edge_confluent_nogo_theorem.md)):
   - Конфлюэнтность: коммутативность независимых замен рёбер $\implies$ точный изоморфизм для любых расписаний.
   - При $d_H = 1$: 2-суммы сохраняют $\mathrm{tw}(G_g) \le \max(\mathrm{tw}(G_0), \mathrm{tw}(H+ab)) \le \max(\mathrm{tw}(G_0), \mathrm{tw}(H)+1) = O(1)$, запрещая произвольно большие 2D-решётки; висячие терминальные рёбра задают эффективное сопротивление $r \ge 2 \implies d_S = \frac{2\ln m}{\ln(mr)} < 2$.
   - При $d_H \ge 2$: $\deg_{G_g}(v) = \deg_{G_0}(v)\cdot d_H^g \to \infty$ экспоненциально (разрушение регулярности многообразия).

## 5. Проверенные гипотезы и сводка вердиктов

| ID | Эксперимент | Статус (после Role 6) | Ключевые числа |
| :--- | :--- | :---: | :--- |
| **H009b** | `EXP-001d` (ч. 2) | **`[DERIVED]`/`[OBSERVED]`** | `Bern(2/3)` `d_TV_ind` excess `18.45%` (теория `18.52%`), `1-\|rho\|` `26.69%`, 5 доказанных метрик `0.000%` |
| **H015** | `EXP-001d` (ч. 1) | **`[REPRODUCED]`** | При $N=256$: `lattice_2d` `F1=1.000, rho_S=1.000`; `regular` `F1=1.000, rho_S=1.000`; `tree` `F1=0.9996, rho_S=0.996`; `ER` `F1=0.9985, rho_S=0.994` |
| **H019** | `EXP-002d` (GPU) | **`[DERIVED]`/`[OBSERVED]`** | `C01`/`C04`/`C05`: `exact_iso=True`, `max_deg=2/64/128`; `R05`/`R07`/`W01` разброс `d_S`: `1.80 / 6.40 / 4.54` |
| **H017a** | `EXP-006b` | **Split: Ising `[REPRODUCED]`; Maj `[UNKNOWN]` (VETO)** | Ising ($L=16..48$): $\gamma/\nu=1.776\pm 0.050$ ($R^2=0.9984$), $U_4=0.608\text{–}0.611$, dis. LLR `-0.0269`; Maj: `T_eff=4.9` (slowing down) |
| **H018** | `EXP-007b` | **Split: Nulls `[OBSERVED]`; Pert/Critters `[UNKNOWN]` (VETO)** | `0.000` глайдеров на `white_noise`, `margolus_gas`, `random_bs`; `conway_life` `0.55–0.60`, `highlife` `0.40–0.55` |
| **H020** | `EXP-008c` | **`[REFUTED]`** | `0/60` прохождений; все 4 правила схлопнулись в димеры (`k_eff=1.05–2.09`, `lcc=0.081–0.085`), хуже `random_rewiring` (`CE=+0.0116`) |

## 6. Проведённые эксперименты и детальные численные результаты
- **`EXP-001d`** (`475.6s`, CPU): `N = 16, 36, 64, 144, 256`, `cps = max(6, round(0.45 * N))`, 3-shuffle FWER max-null ridge precision matrix (`ridge=0.05`). На всех 4 семействах `F1 >= 0.9985` при $N=256$. Замечание Role 6: на `tree` `spin_ac1 = 0.185–0.197` чуть выше пререгистрированного `0.12`, на `ER N=144 seed 6` ферромагнитное упорядочение хабов дало пропуск 55 рёбер.
- **`EXP-002d`** (`30.8s`, **RTX A500 GPU**, `n_probes=512`, `CUPY_ACCELERATORS=""`): `C01` ($N=4096, d_S=0.998, \mathrm{CV}=0.000$), `C04` ($N=2732, d_S=1.924, \mathrm{CV}=1.155, \max k=64$), `C05` ($N=1460, d_S=2.764, \mathrm{CV}=2.031, \max k=128$). На `N=1024`: `R05` (`0.978..2.778`), `R07` (`0.973..7.372`, хаб `1023`), `W01` (`0.974..5.513`, хаб `1022`).
- **`EXP-006b`** (`223.7s`, CPU Numba): 2D Wolff Ising ($L=16,24,32,48$) дал $\chi = 9.8, 18.8, 32.2, 68.6$ ($\gamma/\nu = 1.776 \pm 0.050$), $U_4 = 0.608, 0.611, 0.610, 0.608$, FK LLR $= +0.184 \to +0.501$ vs контроль $\beta=0.25$: $\chi=1.42, U_4=0.003, \mathrm{LLR}=-0.0269$. Role 6 показал, что замена непрерывной CDF на дискретную Hurwitz-zeta снижает `FK KS` в 25 раз (с `0.1435` до `0.0058`).
- **`EXP-007b`** (`419.8s`, CPU Numba): 6 правил $\times$ 2 плотности (`0.12, 0.25`) $\times$ 20 сидов ($L=48, T=220$). Все три нуля (`iid_white_noise_null`, `margolus_gas`, `random_bs_null`) дали ровно `0.000` глайдеров.
- **`EXP-008c`** (`65.8s`, CPU Numba): 7 режимов $\times$ 15 сидов, `capacity=0.85`, `thin=2`. Эталон `fixed_2d_torus_ref`: `k_eff=4.00`, `lcc=1.000`, `gap=0.250`, `CE_gain=+0.0161 бит/шаг`, `MI_rat=16.76`, `top2N_clustering=0.000`. Все 4 правила пластичности (`hebbian_l1_sparse`, `lateral_inhib_strong`, `pcorr_cond_plasticity`, `pcorr_cond_floor`) дали `0/15`, `lcc=0.081–0.085`, `CE_gain=+0.0045..+0.0087`.

## 7. Негативные результаты, опровержения и вето Role 6
Полный форензик-отчёт: [adversarial_review_session4.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/reports/negative_results/adversarial_review_session4.md).
1. **Вето #1 (`EXP-006b` Noisy Majority)**: 1000 локальных шагов недостаточны из-за критического замедления ($\tau \sim L^{2.17}$, $T_{\mathrm{eff}} = 4.9$).
2. **Вето #2 (`EXP-007b` `perturbation_survival_rate`)**: поиск *любого* объекта в радиусе 8 даёт `80–100%` выживаемости для пустой случайной точки.
3. **Вето #3 (`reversible_ca.py` `margolus_critters` `k == 2` баг)**: ошибка инверсии 2-частичных блоков искажала динамику Critters в `EXP-003` и `EXP-007b`.
4. **Опровержение `H020` (`EXP-008c`)**: субкритическая пластичность с сохранением пропускной способности Биркгофа–Синкхорна + L1 испытывает скачкообразный переход первого рода из диффузного состояния (`shrink <= 0.002`) в изолированные димеры (`shrink >= 0.003`).

## 8. Визуальные артефакты
Сгенерированы скриптом [visualize_session4.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/src/emergence/visualize_session4.py) (5 PNG + 5 интерактивных HTML):
- `visualizations\figures\exp001d_h015_remediated_and_counterexample.png`
- `visualizations\figures\exp002d_noncircular_rewriting_nogo.png`
- `visualizations\figures\exp006b_multi_l_fss_and_fk_clusters.png`
- `visualizations\figures\exp007b_white_noise_immune_gliders.png`
- `visualizations\figures\exp008c_subcritical_dimerization_collapse.png`

## 9. Обновления графа знаний и дашборда
- Граф знаний обновлён (`src\emergence\build_kg.py` $\to$ `knowledge\knowledge_graph.json`) с включением всех экспериментов, теорем, контрпримеров Сессий 3–4 и гипотез Сессии 5 (`H021–H024`).
- Интерактивный дашборд обновлён до **v3** (`dashboard\app.py`), охватывающего все 18 завершённых экспериментальных наборов Сессий 1–4.

## 10. Эпистемическая рефлексия
Сессия 4 наглядно продемонстрировала ценность независимого аудита с правом вето: благодаря Role 6 мы (а) исправили ложное опровержение `H015`, (б) избежали ложного опровержения универсальности 2D Noisy Majority (`EXP-006b`), (в) выявили тонкий межсессионный баг в `margolus_critters` (`k == 2`), и (г) закрыли тонкую дыру в оценке древесной ширины `pure_edge_confluent_nogo_theorem.md`.

## 11. Ресурсы и ограничения
- Свободно на диске `C:`: ~146 ГБ (лимит $\ge 15$ ГБ соблюдён с 10-кратным запасом).
- Новые данные Сессии 4: < 15 МБ (лимит $\le 5$ ГБ соблюдён).
- GPU RTX A500 стабильно работает в `EXP-002d` с `CUPY_ACCELERATORS=""`.

## 12. План Сессии 5
1. Исправление `reversible_ca.py` (`k == 2` identity) + `EXP-003b` и `EXP-007c` (`H021`).
2. `EXP-006c` ($L^2$-равновесный 2D Noisy Majority + дискретный Hurwitz-zeta FK MLE, `H022`).
3. `EXP-009` (**RQ07**: $p$-адические деревья Брюа–Титса, $\delta$-гиперболичность Громова и ультраметрическая геометрия границы, `H023`).
4. `EXP-008d` (вогнутая/энтропийно-регуляризованная координатно-свободная пластичность против димеризации, `H024`).
