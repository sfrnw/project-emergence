# Session 23 adversarial review of EXP-007l

**Role 6 decision, 24 December 2026.** Accept H047a and H047b as [OBSERVED] for the registered five rules, templates, offsets and windows. Approve OBJECTS 1/4 to 2/4, capped there on supplied lattices. Keep Session 22 H046b [REFUTED]. No universal scattering or asymptotic stability claim has been tested.

## Independent checks

The [frozen protocol](../../experiments/EXP-007l/SPECIFICATION.md) is in df5d4f9. The original run records 108.73 s elapsed. I repeated Phase 1 in memory to extract the precise input masks, orientations and block parities omitted from the template metadata. That extraction uses the original detector. The [standalone replay](../verification/audit_007l.py) starts at those five fixed inputs. Run it from the repository root with `python reports/verification/audit_007l.py`. It requires NumPy and imports no simulation or classification code from the project.

I used sparse foreground sets, NumPy block rotations in the alternating background, and a neighbor census for the Moore rules. I reconstructed both incoming trajectories and the joint trajectory for all 144 steps for each of 900 placements. At the first window tick I matched every allowed pose, evolved each candidate in vacuum, required exact presence and an empty halo at every tick and required disjoint coverage throughout for pairs. This combines the blind tracker's isolation criterion with the template detector's family criterion. It can expose disagreement with either saved output. It does not search for undiscovered species. I separately counted isolated moving singletons on the two-tick grid.

| Rule | Ballistic parities | Contacts | Head-on contacts | Classes | Any orbit | Pairs | Classes with moving singletons |
|---|---:|---:|---:|---:|---:|---:|---:|
| Critters | 0/4 | 16 | 7 | 9 | 9 | 5 | 0 |
| c4comp_1_0_0_3 | 4/4 | 8 | 0 | 4 | 2 | 0 | 4 |
| c4comp_1_1_0_3 | 4/4 | 10 | 2 | 6 | 2 | 0 | 6 |
| Conway Life | 0/4 | 126 | 52 | 71 | 2 | 0 | 0 |
| HighLife | 0/4 | 126 | 52 | 71 | 2 | 0 | 0 |

All 286 contacts were inside the registered margins. All 56 off-path controls passed actual pair and superposition checks. The independent replay confirms their literal zero overlap, deviation and mass-error fields. No mismatch in contact time, window, orbit, pair, peak mass error or singleton counts on the 900 rows. Mass was conserved at every tick for the three block rules. Rebuilding classes with all eight transformations and particle exchange reproduced all 161 groups, including the 38 perpendicular and 33 head-on groups for each Moore rule. The six required columns were constant within groups. Channel labels were checked for invariance only. Production code restricts chiral rules to rotations. Adding reflections merged no groups here, and reflection equivariance of those dynamics should not be inferred.

## Calibration and adversarial qualifications

- All 58 bystander positions survived independent simulation on their specified boards with exact superposition. All 120 distinct null rows report zero raw and verified hits. For the 60 IID histories the original code stored literal zeros for verified detections once the raw search returned none. The [supplementary replay](../verification/replay_007l_noise.csv) ran the filters directly and returned zero hits in 300 rule-history checks. These are repeated measurements of 60 histories. I audited the archive and input generation code, without writing an independent blind discovery algorithm for the nulls. The 60 shuffled histories use separate seeds and permute the analyzed even frames.
- In the alternating background, the minimum return preserving **both** background polarity and partition phase is 2 ticks for the C4 trimers. This is the even-period convention of the predecessor detector and the explicit value in g1. Each trimer's foreground alone translates one cell every tick, giving period 1 under that alternative definition. Critters and the two Moore templates give 4 under either convention.
- The Session 22 exceptional Life collision, identified by symmetry key, now occurs at (90, 1, 0) and (90, 3, -1), with first contacts 16 and 19. Neither has a glider isolated throughout the registered window beginning 40 ticks after contact. **Post hoc stress test** starting 43 ticks after contact detects an isolated glider for 41 frames in both cases. The negative window label cannot establish permanent annihilation. This test is excluded from all primary counts.
- This is a deterministic census with repeated equivalent placements. Treating the 900 trials as independent draws or extrapolating from two open-channel rules would overstate the evidence. The two open rules differ at diagonal blocks. Registered head-on counts distinguish them for this panel only.
