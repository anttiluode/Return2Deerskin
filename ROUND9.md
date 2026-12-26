# Round 9 · Where timing survives

**A local slowdown during teaching shortened one interval in playback.** The mixed rhythm also failed almost completely when the waves had already been running. Those observations belong together. The masks store timing, but recovering it depends on the state of the medium.

[Original predictions](ROUND9_PLAN.md) · [Fractional predictions](RATE_PLAN.md) · [Teaching data](round9.jsonl) · [Phase data](phase.jsonl) · [Clock data](rates.jsonl)

## A cold region during teaching

Teach 8 → 16 → 10, reset loops and sheets, preserve the listening masks, stimulate A, and measure the first onset per speaker. In each row all 32 seeds produced the listed gaps, starting at tick 5. Teaching used the original fixed chain for these interventions. “Cold” means an extra propagation tick in a selected cell. Replay is always at normal speed.

| Teaching condition | Replay |
|---|---|
| Ordinary | 8 → 16 → 10 |
| B only, full ring | 8 → 15 → 10 |
| B only, eastern arc | 8 → 16 → 10 |
| Short 8 → 8 → 8, with or without full ring | 8 → 8 → 8 |

The ring is four Manhattan steps from B's source. The short wave reaches its listening cells in three steps. The longer wave crosses the ring, so the teacher captures a front one step closer. Restricting the delay to x > 0 did not shift the output. The listener needs strictly more than half its mass active simultaneously. We did not measure a map of temperature from replay.

In **index.html**, choose Intact replay, move to tick 40 and switch between mixed teaching modes. The viewer shows seed 0. Its original mixed example uses the earlier initial state, while new cooling options use fresh phases. The paired comparison above uses fresh phases throughout.

## Whole-sheet teaching clocks

For rate p/q, each beat resets an accumulator to r. Add p per tick and advance one cell when it reaches q, subtracting q. For each taught interval g this schedules exactly floor(((g − 5)p + r)/q) propagation steps, followed at replay by five ticks of loop latency.

| Rate | r = 0 | r = q − 1 |
|---|---|---|
| 1/2 | 6 → 10 → 7 | 7 → 11 → 8 |
| 2/3 | 7 → 12 → 8 | 7 → 13 → 9 |
| 3/4 | 7 → 13 → 8 | 8 → 14 → 9 |

All 192 probes matched. The initial clock phase switches rounding from floor to ceiling. This checks whether the listeners recover the timing imposed by the scheduler. It does not independently establish a law of biological cooling.

## What happens after warm-up?

Let the loops beat and launch waves for 180 ticks with readout disconnected. Copy the full state at each of 59 successive offsets per seed. Apply the same cue in each branch. The 1,888 windows per condition are paired, with repeated measurements on 32 seeds. Offsets were probed in randomized order. This samples one cycle after warm-up, without independently randomizing each oscillator.

| Probe | First beats exactly 5,13,29,39 | Those beats present despite extras | Exact gaps anywhere |
|---|---:|---:|---:|
| Learned masks | 0 | 7 | 7 |
| Zero masks | 0 | 0 | 0 |
| Clear sheets only, learned masks | 507 | 626 | 641 |

The third branch was added after the zero first-beat result. It retains loop state and lockouts. Clearing sheets restores 26.9% first-beat accuracy. It removes both active waves and refractory history, so this intervention alone cannot distinguish their contributions. The earlier **32/32 fresh result is specific to startup**. The earlier 11/32 idle experiment left sheets blank during idle and sampled one offset.

For a separate continuous gap-8 cue immediately after teaching, clearing sheets A, then A+B, then A+B+C moved the first beats from 5/38/46/54 through 5/13/46/54 and 5/13/21/54 to 5/13/21/29. Clearing only the central three Manhattan steps on A/B/C was sufficient in 32/32. This reproduces the pilot.

## Learning who speaks

Each seed draws a permutation (17 distinct orders across 32 seeds). At each tutor stimulus every other speaker's active front contributes one vote split uniformly over its cells. Multiply each vote by exp(−time since speaker beat / 8), then normalize all incoming weights together per listener. The equal variant omits the multiplier. Replay receives only the learned tensor and the starting identity. There is no predecessor list at replay. This is still one-shot supervised learning on separate sheets.

| Fresh cue | Exact first sequence |
|---|---:|
| Recency weighting | 32/32 |
| Equal weighting | 32/32 |
| Rotate source assignments by one | 0/32 |
| Start at second speaker, recency | 32/32 |
| Start at second speaker, equal | 0/32 |

**The prediction that equal weights would fail more often was wrong.** Earlier waves can converge at the right moment. In the exploratory suffix test the first speaker is omitted. At the third listener the second speaker alone has only half the equal vote when both prior fronts were captured, below the strict trigger threshold. Recency gives it a majority. The suffix target is 5/21/31 in taught order. Competition was tested at startup only.

## Reproduction

Run `python round9.py`, `python rates.py`, `python phase.py`, `python export.py` and `python -m unittest` in the repository root. Probe windows are 65 ticks. JSONL times are one-based, null means absent. Teaching records use sequence order for first times, with mass matrices indexed by listener then source. Phase records include every [speaker, tick] pair. The cleared branch and suffix were exploratory. The half-speed and recovery pilots preceded the plan.

Claude's separate [Round 7 feedback control](https://github.com/anttiluode/ReturnToGeometricNeuron/blob/9f987ea/docs/ROUND7.md) tested Neon High's wraparound idea. Cutting incoming fibres to the first unit raised restarted gap-12 ordered replay from 0% to 56%. The two projects use different scoring rules.
