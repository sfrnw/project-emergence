# Additional post hoc check of the short cooling schedule

The decision under the primary plan is already negative. After calculating the main panel we located the additional [review archive](../../reports/verification/networks_073.npz) used for the EXP-073 [stress test](../../reports/verification/stress_073.py). It includes networks of 256 dots with a quarter of the cooling steps. The earlier reference to the 144-dot limit concerns the primary archive. This is a separate exploratory check. Known distance and order results already warn of a decline. The eight-mode results for this group have not been computed here.

Use every archived adjacency matrix with the quarter schedule at 64, 144 and 256. Compute the same pair of slopes for the eight-mode mean and average distance, with their difference. Resample whole graphs within size bins at the actual sample sizes, sharing the middle draw, 10,000 times with seed 790734. Give percentile intervals as descriptive uncertainty only. Record mean fraction of edges on exactly two squares. Compare the eight-mode means with a dense symmetric eigensolver on the incidence product. Report insufficient data if any size is missing or disconnected.

Do not pool this schedule with the primary panel. No substitution for full cooling, no change to the power decision and no attribution of a possible decline to shortcuts.
