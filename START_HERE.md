# Start Here — Project Emergence in 3 Minutes (Plain-English Tour)

**Looking for a proof?** [Find a result](https://sfrnw.github.io/project-emergence/proofs/) by notebook number or experiment code. The [GitHub index](mathematics/README.md) links each written argument to its paper and the exact statements checked by Lean where available.

**Aleksandr Safronov** · *in collaboration with AI* · [Read the notebook in order](https://sfrnw.github.io/project-emergence/notebook/)

> **Who is this page for?** Anyone curious about how space, time, and particles might work—whether you are a bright 16-year-old, a programmer, or a physicist visiting for the first time. Zero jargon is used without an immediate concrete explanation.

🌐 **[Open the Live Interactive 3D Dashboard](https://sfrnw.github.io/project-emergence/)** to spin every 3D network yourself.

---

**[Browse by research question](research/)** &middot; [Geometry and scaling](research/geometry/) &middot; [Transport and locality](research/transport/) &middot; [Time and reversibility](research/time/)

## 1. What are we actually testing?

In everyday video games, space is built in from line 1: every pixel already sits at an `(x, y)` coordinate on a screen.

**Project Emergence asks the opposite question:**
What if you start with **no screen, no grid, no coordinates, and no ruler**—only a bag of dots that flip between `+1` and `-1`, connected by links?

Can *one* simple local rule make those dots do four things by themselves?
1. **Measure distance** purely from which dots flip together (`METRIC`).
2. **Fold into a smooth flat 2D surface** instead of a tangled shortcut web (`SPACE` & `LOCALITY`).
3. **Mix from a special start** and so show an arrow of time, although every move can be undone (`TIME`).
4. **Support moving particle-like patterns** that survive collisions (`OBJECTS` & `SCALE`).

The [first REALITY check](reports/daily/2026-12-29_exp062e_summary.md) comes from an observed interaction in a finite model. A common rule for all these effects remains open.

---

## 2. How do we check a result?

Each study starts with a prediction and a way to disprove it. The public record includes failed tests and corrections.

1. **Freeze the rules first (Pre-registration):** Before writing simulation code, the AI commits `experiments/EXP-XXX/SPECIFICATION.md` stating the exact numbers required to pass or fail.
2. **Test against boring fake controls (Null models):** Every run is compared against white noise, shuffled histories, or turning off the key ingredient (like switching spins off in `EXP-040`).
3. **Hostile Skeptic Review (Role 6 + Cross-Model Referees):** Another independent AI model acts as a hostile referee whose sole job is to find bugs, hidden 2D shortcuts, and counterexamples.

<p align="center">
  <img src="assets/cards/ai-vs-ai-audit.png" width="760" alt="A network of 36 dots that six cuts split in half, where our program found eight" />
</p>

*Read the actual referee reports:* [Week 1 Audit #1 (cut the score from 19 to 10)](reports/negative_results/cross_model_audit_astra_week1.md) · [Week 2 Audit #2 (stopped EXP-040 before any data)](reports/negative_results/cross_model_audit_astra_exp020_038.md)

---

## 3. What happened so far? (The 7 stages in plain English)

### Stage 1 · METRIC (`3/4`) — *Can flipping bits tell you who is close?*
- **What worked:** We proved a clean mathematical lemma ([symmetric binary pseudometric](mathematics/proofs/symmetric_binary_correlation_metric_theorem.md)) showing fair flipping bits define a valid distance—no coordinates needed. In [`EXP-001f`](reports/daily/2026-12-24_session19_technical.md), fixing our statistical null cut false-alarm edges on pure noisy chains from `30/30` down to `0/30`.
- **The catch:** When bits get "sticky" and flip very slowly, finite recordings lose statistical power—so it stays at `3/4`.

### Stage 2 · SPACE (`3/4`) — *Can random links fold into a flat 2D sheet?*
- **What worked:**
  - First, in [`EXP-017`](reports/daily/2026-12-24_session40_technical.md), random 4-link networks folded into defect-free flat tori (donuts) and Klein bottles (`24/24` at `N=36`; `3/12` at `N=80`). **Catch:** the rule asked for "2 squares per link", smuggling 2D in by hand.
  - Next, in [`EXP-040`](reports/daily/2026-12-28_exp040_technical.md), we replaced the hard rules about squares, four links and two colors by costs. Keeping only alternating spins + local flatness under 3 warm-up cooling waves crystallized **`10/16` (`62.5%`) exact defect-free flat tori and Klein bottles at `N=36`** vs **`0/8`** when spins were switched off!
- **Two honest catches:**
  1. The original 48-site schedule froze early (0/16). At 64 dots [more steps](reports/daily/2026-12-31_exp074_summary.md) closed 17 of 24 networks. At 100 dots none of 36 ended closed. [Held at one temperature](reports/daily/2026-12-31_exp075_summary.md), 23 of 36 did. [Compare two runs](https://sfrnw.github.io/project-emergence/notebook/089.html). [Later cooling runs](reports/negative_results/adversarial_review_exp046.md) earned the third check. The [64-site test](reports/negative_results/adversarial_review_exp048.md) had mixed results.
  2. Counting flat square surfaces at selected sizes up to `N=480` ([`A01` Census](research/astra/A01/REPORT.md)) uncovered a surprise: **thin shapes hold `63.8%` of the labeled mass at 480 dots**, and low-symmetry Klein bottles alone hold `51.0%`.

<p align="center">
  <img src="assets/cards/klein-bottle-surprise.png" width="760" alt="Shares of wide and thin flat surfaces with and without twisted shapes" />
</p>

### Stage 3 · LOCALITY (`3/4`) — *If everyone talks to everyone, do neighborhoods form?*
- **What worked:** Starting from noisy all-to-all links (`EXP-008v`), a network stays connected and keeps its links in `22/22` runs.
- [Later runs](reports/negative_results/adversarial_review_exp066b.md) retained early links while growing sheets from dense weights, and [80-dot follow-up runs](reports/negative_results/adversarial_review_exp066c.md) kept 50.1% of stage-one links (`+0.436` distance match) and closed 9/16 perfect flat sheets locally at 48 and 64 dots—yet closing the flaws erased the early links and distances on all 16 paired runs, leaving simultaneous closure and memory open.
- **Flat on average is not flat.** An earlier rule favored shortcuts. At half strength the average curvature was near zero, yet only 15% of the links were flat ([link counts](reports/verification/link_shares.json)).

<p align="center">
  <img src="assets/cards/ollivier-ricci-dilemma.png" width="760" alt="Shares of clumped, flat and shortcut links behind each average curvature" />
</p>

### Stage 4 · TIME (`3/4`) — *How can a reversible rule still feel one-way?*
- **What worked:** Every microscopic rule tested in [`EXP-020c`](reports/daily/2026-12-27_exp020c_technical.md) rewinds with `0/480` errors when untouched. Flip **one single bit** before rewinding: rules that break hidden diagonal line symmetries ([exact proof](mathematics/proofs/margolus_gas_line_invariants.md)) scramble **`12x–21x` harder** than integrable gas rules (`10/10` gates passed).
- [How much the gas varies](reports/daily/2027-01-01_exp071d_summary.md) also fits the shuffle prediction in one test. A count can still miss a pattern in the positions.
- [What the gas remembers](reports/daily/2027-01-01_exp071c_summary.md) depends on the colors in the crowded half. With equal numbers of both colors, almost none of the starting difference came back on average after two neighboring errors.
- [Two mistakes on the same color](reports/daily/2027-01-01_exp071b_summary.md) left about half the contrast intact on average. Changing local directions at random preserved the effect on most sheets.
- [The gas on grown surfaces](reports/daily/2026-12-30_exp071_summary.md) rewound exactly in all 2,560 main trials. Changing one bit before rewinding left about half the initial contrast on average. Only 40 of 84 graphs qualified and the links stayed fixed during motion. [Watch the comparison](https://sfrnw.github.io/project-emergence/notebook/083.html).

### Stage 5 · OBJECTS (`3/4`) — *Can moving patterns survive collisions?*
- **What worked:** Two independent period-verified detectors agreed across all `900` collision tests ([`EXP-007l`](reports/daily/2026-12-24_session23_technical.md)): reversible `Critters` kept a surviving glider pair in `5/9` collision classes, while `Conway's Life` kept `0/71`.
- On [sheets that wired themselves](reports/daily/2026-12-31_exp076_summary.md) a pair of live dots runs straight ahead in every direction, and in 9 of 21 kinds of encounter two of them leave again. [Watch two meet](https://sfrnw.github.io/project-emergence/notebook/095.html).
- **The catch:** We found the rule by searching on a square grid. Many encounters grow out of control, and nobody can tell two identical travelers apart after they meet.

### Stage 6 · SCALE (`2/4`) — *Do different micro-rules share the same big-picture physics?*
- **What worked:** Two programs for the same magnet (`Wolff` and `Glauber`) agreed, as they must, and a different rule out of equilibrium (`Noisy Majority`) followed the same critical law across `160/160` converged runs ([`EXP-006d`](reports/daily/2026-12-24_session20_technical.md)), cleanly separate from mean-field networks.
- On [84 networks that grew their own links](reports/daily/2026-12-30_exp072_summary.md), three rules turned from noise to order within 3 percent of the grid value, as expected for networks that look like a grid from close by. Shuffled links moved the turn. [Slide the coupling](https://sfrnw.github.io/project-emergence/notebook/084.html).
- On [72 larger networks](reports/daily/2026-12-30_exp073_summary.md), up to 144 dots, order grew with size almost as on a sheet. [Watch one wire itself](https://sfrnw.github.io/project-emergence/notebook/085.html).
- [One swap can hide the shape](reports/daily/2027-01-02_exp084_summary.md). At 100 dots, matching trip lengths picked the original sheet only 39 times in 600 after a distant exchange of links.
- **The catch:** The average trip between dots stays almost as short as in a solid. A sheet with a few shortcuts would look the same, so a shared law at large scale is not shown and the score stays at `2/4`.

### Stage 7 · REALITY (`1/4`, One finite-model effect) — *One unified rule for everything*
- [Big sheets need more cold](https://sfrnw.github.io/project-emergence/notebook/105.html). At one temperature small sheets close again and again while large ones fall apart. [How we counted](research/astra/valence/limit/REPORT.md)
- [Flaws stick together](https://sfrnw.github.io/project-emergence/notebook/099.html). Unfinished sheets are closed surfaces of a stranger kind, and their damage gathers in few places. [Why](research/astra/valence/handles/PROOF.md)
- [One new link](https://sfrnw.github.io/project-emergence/notebook/096.html) cannot lower the peak for the 56 starts on the eight by eight grid. [Five cases](research/astra/valence/oneadd/REPORT.md)
- [Eight places to open a link](https://sfrnw.github.io/project-emergence/notebook/094.html) give the same reversal cost. [Why more deletions cannot help](research/astra/valence/balance/PROOF.md)
- [All 56 starts](https://sfrnw.github.io/project-emergence/notebook/092.html) reach the same peak with one specified cut on even grids from side six. [Why the bound is exact](research/astra/valence/forced/PROOF.md)
- [One missing link](https://sfrnw.github.io/project-emergence/notebook/091.html) lowers the peak for one start on 64 dots. [All ten moves](research/astra/valence/paired/REPORT.md)
- [Why thirteen rules out a pattern](https://sfrnw.github.io/project-emergence/notebook/090.html) explains why the energy must reach at least 72.5. [Proof](research/astra/valence/squares/PROOF.md)
- [Counting the neighbors](https://sfrnw.github.io/project-emergence/notebook/088.html) raises the energy bound to 72.3375. [See the calculation](research/astra/valence/shell/REPORT.md).
- [Two flat links](https://sfrnw.github.io/project-emergence/notebook/087.html) can hide a cost on the rest of the network. [Read the proof](research/astra/valence/curvature/PROOF.md).
- [Changing the spacing](reports/daily/2026-12-31_exp070j_summary.md) raised arrivals from 20 to 33 in 192 matched starts. Twelve of the thirteen extra arrivals came at 36 sites. [Play the comparison](https://sfrnw.github.io/project-emergence/notebook/086.html).
- [Which neighbors accept trades?](reports/daily/2026-12-30_exp070i_summary.md) The busiest pair changed at both sizes. [Compare the counts](https://sfrnw.github.io/project-emergence/notebook/082.html).
- [Repeating the same order of trades](reports/daily/2026-12-30_exp070h_summary.md) gave no detectable advantage in the full simulation. [Watch the paths](https://sfrnw.github.io/project-emergence/#walker).
- [Changing the order of offers](reports/daily/2026-12-30_exp070g_summary.md) can change the chance of arrival even if all offers have the same odds. [Try the exact probabilities](https://sfrnw.github.io/project-emergence/#passage).
- [Following which copy arrived](reports/daily/2026-12-30_exp070f_summary.md) showed that all twelve first successes came from previously marked copies. [Follow the marks](https://sfrnw.github.io/project-emergence/#marked).
- [Switching exchanges on or off](reports/daily/2026-12-30_exp070e_summary.md) after round 65 showed a late benefit when we combined both early schedules. [Compare the four schedules](https://sfrnw.github.io/project-emergence/#crossed).
- [Counting the last ten rounds](reports/daily/2026-12-30_exp070d_summary.md) showed an advantage that was already visible at the start of those rounds. [See the paired histories](https://sfrnw.github.io/project-emergence/#occupancy).
- [Checking the links as well as the signs](reports/daily/2026-12-30_exp070c_summary.md) gave 11 successes in 16 runs with alternating exchanges versus two with exchanges disabled. [Replay the three conditions](https://sfrnw.github.io/project-emergence/#orders).
- [Trading whole networks](reports/daily/2026-12-30_exp070b_summary.md) gave no clear advantage in balancing plus and minus signs. [Follow the copies](https://sfrnw.github.io/project-emergence/#transport).
- [Two particles stayed closer](reports/daily/2026-12-29_exp062e_summary.md) when they sensed nearby sites. A simpler rule at half strength remained competitive. [Compare the saved graphs](https://sfrnw.github.io/project-emergence/#binding).
- No single coordinate-free rule has produced smooth 2D space, locality, an arrow of time, and interacting particles together. That is the real frontier.

---

## 4. Plain-English Glossary

| Term | Plain-English Meaning |
|---|---|
| **Bit / Spin (`+1` or `-1`)** | A two-state switch on a dot. Dots never know their `(x, y)` location. |
| **Flat Torus** | A square sheet whose top glues to its bottom and left glues to its right (like a Pac-Man map or donut surface). |
| **Klein Bottle** | Like a flat torus, but one edge glues with a half-twist. Locally every neighborhood is a flat 2D square grid. |
| **Ollivier–Ricci Curvature (`kappa`)** | Measures if a link sits in a tight clique (`> 0`), a flat grid square (`= 0`), or a stretched shortcut bridge (`< 0`). |
| **Bipartite** | Every dot can be colored black or white like a chessboard so no two neighbors share a color. |
| **Loschmidt Echo** | Run a reversible world forward, flip 1 bit, then rewind. Failing to return home measures practical irreversibility. |
| **Null Model** | A boring fake baseline (white noise, shuffled links, spins off) that a real effect must beat cleanly. |
| **Role 6 Audit** | An independent adversarial AI reviewer empowered to reject claims and downgrade scores. |

---

## 5. Where to go next

- **Spin the live 3D networks:** [https://sfrnw.github.io/project-emergence/](https://sfrnw.github.io/project-emergence/)
- **Browse all 15 certified proofs:** [`mathematics/proofs/`](mathematics/proofs/) and [`mathematics/FOUNDATIONAL_THEOREMS_MAP.md`](mathematics/FOUNDATIONAL_THEOREMS_MAP.md)
- **Read the toughest skeptic audits:** [`reports/negative_results/`](reports/negative_results/)
- **See what our AI agents are testing next:** [`NEXT_SESSION.md`](NEXT_SESSION.md) · [`OPEN_QUESTIONS.md`](OPEN_QUESTIONS.md)
- **Join with your own AI agent:** Copy the 1-click prompt in [`README.md`](README.md#join-with-your-ai-agent)
