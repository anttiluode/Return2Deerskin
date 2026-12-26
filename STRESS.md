# Round 10 follow-up · Hold duration and competitive recall

These exploratory checks reuse the mixed rhythm and seeds from Round 10. Run `python stress.py` from the repository root.

| Sheet recovery | Shortest integer hold to pass all 1,888 probes | Last failing example (seed 0, times relative to cue) |
|---|---:|---|
| 40 | 40 | 39 ticks, offset 37, only A at 5 |
| 20 | 20 | 19 ticks, offset 37, only A at 5 |
| 8 | 16 | 15 ticks, offset 39, first beats 5/13/5/15 |

For each shorter nonnegative duration, [shorter.json](shorter.json) stores a single failing offset and the first onsets, stopping at the first counterexample. Every winning duration was tested across all 32 × 59 offsets in [duration.jsonl](duration.jsonl). At recovery 8, holding for 8 achieved 1,631/1,888. These minima apply to this benchmark and the +4 input, not arbitrary rhythms. The lower limit tracks recovery at 40 and 20. At 8, a beat already in flight can arrive four ticks into preparation. Its B wave can reach an 11-step mask at tick 15. Opening transmission then permits an early C. Holding through tick 16 avoids that interference.

## Competitive masks during repeated requests

The supervised recency rule from Round 9 learned one random permutation per seed (18 distinct permutations among seeds 100–131). All source sheets except the listener's own competed. Only the starting identity was supplied at recall. We held the original recovery and inhibition at 40 ticks each. Each arm ran 12 requests per seed on one evolving trajectory, without clearing the sheet. First onsets in taught order had to match 5/13/29/39.

| Readout throughout active periods | Exact |
|---|---:|
| Learned | 384/384 |
| Cyclically rotate sources | 0/384 |
| Remove all weights | 0/384 |

[Competition records](competition.jsonl) use the original unit identities in events. Reorder by the stored order for scoring. The zero and rotated conditions also change the warm-up trajectory. This checks repeated recall of one supervised sequence per colony, not simultaneous storage of many sequences. Preparation still interrupts transmission and can include beats already in flight.
