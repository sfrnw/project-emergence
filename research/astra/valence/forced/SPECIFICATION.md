# Is the detour optimal when only its specified core edge can change?

31 December 2026. A separate analytical follow-up to the completed [upper-bound test](../lift/SPECIFICATION.md), prompted by the degree constraints. The earlier test did not claim a lower bound beyond side eight. Its reviewer independently noticed the same possibility.

**Target.** For every even L at least six and every one of the 56 starts, test whether the minimum peak is exactly 2687/36 when only spin 0 may flip and only edges at 0 and the single core edge (0,1) to (1,1) may toggle. Retain the same short-path support requirement and allow all possible neighbors of 0. No other core edge may change.

Power before freeze. A deterministic proof must address every degree and both core states. No sampling. Independently enumerate every opposite-sign pair for both states on L = 6, 8, 10 and 12, covering 2 times the sum over sizes of (L squared / 2) times (L squared / 2 minus one) candidates. Check surviving endpoint energies by two transport methods. Include a control where the deleted edge is moved and the uniqueness reasoning may fail. Challenge the prior fixed-core bound, record failures and obtain skeptical review. No claims for unrestricted cuts, times or stage credit.
