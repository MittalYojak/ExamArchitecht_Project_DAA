# Experimental report

Seed 42, sparse profile, three measured repetitions per method and scale. Pure colouring receives one prebuilt weighted graph and uses its adjacency. Calendar experiments receive the same scenario and policy, a one-second search budget, and include resource allocation, scoring and verification. All runs use Python allocation tracing. The measured elapsed time includes final validation; the cooperative search budget is checked at search checkpoints. The raw file records median elapsed time, elapsed range and maximum traced memory across repetitions. Node counts and slot counts are from the final repetition.

![Runtime, slots, density and objective](../experiments/measurements.png)

| Students | Subjects | Conflict density | Greedy colours | Welsh–Powell colours | DSATUR colours |
|---:|---:|---:|---:|---:|---:|
| 50 | 10 | .80000 | 7 | 7 | 7 |
| 250 | 25 | .65333 | 9 | 9 | 10 |
| 1,000 | 60 | .37684 | 13 | 12 | 11 |
| 5,000 | 200 | .16362 | 18 | 14 | 14 |
| 20,000 | 600 | .06931 | 22 | 17 | 15 |

| Full calendar experiment | Greedy penalty | DSATUR-order penalty | Hybrid penalty | Hard violations on accepted results |
|---|---:|---:|---:|---:|
| Micro, 50 students | .20545 | .21617 | .13124 | 0 |
| Small, 250 students | .20907 | .17788 | .14444 | 0 |

On the micro case, hybrid improved the aggregate objective by about 36% relative to greedy. It occupied ten sessions versus seven for greedy. On the small case the hybrid objective improved by about 31% relative to greedy. A lower policy score can justify a longer exam period when it improves spacing, occupancy or other weighted terms.

The three larger sizes exercise graph analysis and colouring. They do not establish end-to-end room/staff scheduling capacity at those scales. All samples are synthetic, the table summarizes one seed, and bounded scores are feasible incumbents. Hardware, tracing and branch order affect measured performance. No optimality gap is claimed for these resource-dependent runs. Full measurements, elapsed spreads, allocation peaks and the runtime environment are in experiments/.
