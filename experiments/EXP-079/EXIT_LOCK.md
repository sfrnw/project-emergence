# EXP-079 | Independent exit measurement lock

Pilot departures establish feasibility. At 64 dots individual batches reached
the boundary from zero to four or more times in 32 changes. At 100 many
batches have zero hits. Most changes revert within a few thousand steps.
The 0.50 pilot remains a small descriptive temperature control.

Use [79079,2,N,43,i,j] with j from zero to 2047 (64) or 4095 (100).
Multiply that trial count by four where the exact change probability exceeds
5 per million steps, to compensate for a larger conditional denominator.
Save blocks of 512, retaining every trial. Pilot excluded. Same law, boundaries
and two-million pause rule as the [specification](SPECIFICATION.md).
The program may recognize an exact return by array equality to the original
prepared sheet. Expected cost a few hundred million continuation steps, plus
first move enumerations, under 12 worker-hours and 100 MB. Up to five workers
while the comparator runs. If interrupted resume missing blocks.

Report raw fractions and Clopper-Pearson 95% marginal intervals multiplied by
the exact change masses. For prediction use the Jeffreys binomial mean
(hits + 1/2)/(trials + 1) to keep a zero sample from imposing a structural
zero. Normalize rate divided by automorphism count. This uses no fitted
coefficient or first-closure observations. Show sensitivity to independent
Beta(hits + 1/2, trials - hits + 1/2) rates. The primary predictive test will
condition on the frozen point estimates. A rejection of these numbers alone
cannot reject the true-rate mechanism.
