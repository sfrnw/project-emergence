# Independent review of EXP-070i

30 December 2026 · Decision to publish a provisional negative result only

An independent skeptical reviewer checked the [frozen comparison](../../experiments/EXP-070i/SPECIFICATION.md) and the [analysis](../daily/2026-12-30_exp070i_technical.md). The EXP-070h archive was unchanged from ed12ab8.

* **Exchange records.** Each cut receives one offer per round. The set of walker identities on its left changes exactly when the offer succeeds. The reviewer recovered 3,744 decisions from consecutive identity snapshots and checked the final 416 from the stored degree and like-sign penalties and random draws. All 32 start vectors agreed. Separately, the [comparator](../verification/070h_links/verify.py) reconstructed all 4,160 decisions from graphs and spins, with 504 accepted under fixed order and 478 under alternating order.
* **Calibration.** Independent counting reproduced all four planned sensitivity values and the .676197 fair-sign tail. Beta quantiles reproduced the conditional intervals. The tail alone does not impose the two direction requirements. The .871 scenario requires a large contrast after selection and few ties.
* **Selection.** Four starts supplied each pair of labels. At 36 sites, link 1–2 then trailed 3–4 in nine of twelve starts. At 48 sites, link 3–4 beat 6–7 six times with one loss and five ties, yet ranked second to last. Neither selected leader remained first.
* **Veto.** Earlier work used the same archive. The result cannot establish equivalence, a causal bottleneck, better spacing or higher arrival rates. The weakest link at 48 lies outside the direct route from 5 to 0. Reject only the finite prediction H111a. SPACE remains 3/4.
