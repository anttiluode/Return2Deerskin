# Two ways to recover the same rhythm

For 8 → 16 → 10, **all 32 continuous, uncued trials matched even with the readout disconnected**. After restart, none did with zero weights. Cueing the restarted loops restored 32/32 exact first sequences with the learned masks and 0/32 with zero weights. The intact restarted loops can therefore reproduce the rhythm without retaining their teaching phases. The uninterrupted loops can also carry it through their own phase offsets.

This concerns immediate recall. One exact cycle need not persist. At gap 8, continuous zero-readout seed 0 beats at 30, 38, 46, 54 then 90, 97, 105, 113. The second cycle already misses by one tick.

## Method

[Plan](CONTROL_PLAN.md) · [All 768 windows](controls.jsonl) · Run `python controls.py` from the repository root.

Each row below counts windows out of 32 matched seeds, not independent samples across rows. The teacher stops ten ticks after its last stimulus. Continuous probes copy the full state including waves and lockouts. Restarted probes retain terrain and masks, reset the sheets and reinitialize the loops with seed offset 1000. Zero weights disable all inter-loop stimulation while waves still propagate. Free probes get no cue. Cue probes stimulate A at the start. All windows last 125 ticks.

- Order counts strict A B C D order among the first observed onsets per loop, regardless of spacing.
- Exact requires those first onsets to have all three taught gaps.
- Anywhere accepts an exact sequence anywhere, allowing intervening beats.
- Linked uses the earlier five-tick stimulus timing proxy and requires exact gaps. Free probes allow a spontaneous first A. A timing coincidence alone cannot establish cause.

The JSONL events are [loop index, one-based probe tick, stimulus-linked flag]. All four measures use the same event log. The earlier sweep used different windows and initialization. These are separate experiments. Round 7 also has different teaching and sampling schedules.

| Gaps | State | Masks | Probe | Order | Exact | Anywhere | Linked |
|---|---|---|---|---:|---:|---:|---:|
| 8 | continuous | intact | free | 32 | 32 | 32 | 32 |
| 8 | continuous | intact | cue | 32 | 0 | 0 | 0 |
| 8 | continuous | zero | free | 32 | 32 | 32 | 0 |
| 8 | continuous | zero | cue | 32 | 0 | 0 | 0 |
| 8 | restart | intact | free | 4 | 1 | 3 | 2 |
| 8 | restart | intact | cue | 32 | 32 | 32 | 32 |
| 8 | restart | zero | free | 2 | 0 | 0 | 0 |
| 8 | restart | zero | cue | 4 | 0 | 0 | 0 |
| 16 | continuous | intact | free | 32 | 32 | 32 | 32 |
| 16 | continuous | intact | cue | 32 | 32 | 32 | 32 |
| 16 | continuous | zero | free | 32 | 31 | 31 | 0 |
| 16 | continuous | zero | cue | 32 | 0 | 18 | 0 |
| 16 | restart | intact | free | 4 | 0 | 1 | 1 |
| 16 | restart | intact | cue | 32 | 20 | 27 | 24 |
| 16 | restart | zero | free | 2 | 0 | 0 | 0 |
| 16 | restart | zero | cue | 4 | 0 | 0 | 0 |
| mixed | continuous | intact | free | 32 | 32 | 32 | 32 |
| mixed | continuous | intact | cue | 32 | 32 | 32 | 32 |
| mixed | continuous | zero | free | 32 | 32 | 32 | 0 |
| mixed | continuous | zero | cue | 32 | 0 | 0 | 0 |
| mixed | restart | intact | free | 4 | 1 | 2 | 2 |
| mixed | restart | intact | cue | 32 | 32 | 32 | 32 |
| mixed | restart | zero | free | 2 | 0 | 0 | 0 |
| mixed | restart | zero | cue | 4 | 0 | 0 | 0 |

The cue can disrupt an existing rhythm. At gap 8 with intact continuous state, all 32 cued trials retained order but none matched the spacing, even anywhere. At gap 16 after restart with cue and intact masks, the linked score (24) exceeds first-onset exact (20). Ignoring spontaneous beats can overstate how often the first observable sequence is correct.
