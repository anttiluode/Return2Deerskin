# Return2Deerskin

**[Round 11 · Inside one beat](ROUND11.md)** · A fifth loop selects between two separately taught memories by the timing of a weak input. A second experiment replaces the strong hold with timed pulses, reaching 382/384 exact requests on new seeds. Open [pac.html](pac.html) locally to explore the traces.

**[Round 10 · Recall while running](ROUND10.md)** · A 40-tick inhibitory hold recovered the mixed rhythm on 1,888/1,888 warm probes and 384/384 repeated requests. The loops and sheets keep evolving while inter-loop transmission pauses. Immediate recall still fails with the original settings. Open [running.html](running.html) locally to compare timelines.

**[Round 9 results](ROUND9.md)** · A local slowdown during teaching shortened one replay interval. The 32/32 fresh-start result below fell to 0/1,888 exact first sequences after warming the loops and sheets. The new experiments also test competitive source selection and fractional wave speeds.

**Can a loop remember when to respond by learning where to listen?** In this four-loop simulation, yes, given a teacher and a fixed chain. A single cue reproduced the uneven rhythm **8 → 16 → 10** in 32 of 32 freshly initialized trials. Waiting 30 ticks before cueing reduced that to **11 of 32**.

Open **index.html** locally to scrub the recorded seed-zero runs. Choose **Wall on B** and compare the mixed rhythm with 8-tick teaching. No server or build required.

## How it works

The four reduced GeometricNeuron loops come from [ReturnToGeometricNeuron at fd263dc](https://github.com/anttiluode/ReturnToGeometricNeuron/tree/fd263dc/gn) (unchanged core.py and taps.json, MIT). This is a new excitable lattice inspired by Deerskin. It does not implement Takens reconstruction or modify the original checkerboard.

Each speaker owns a 25 × 25 sheet. A beat excites the center. Each tick, active cells excite resting north, south, east and west neighbors. Cells recover after 40 ticks. The edges do not wrap. Random holes block 12% of sites in expectation outside the central 3 × 3.

- **Teach once.** Force A, B, C and D at the desired intervals. At each successor's stimulus, store the currently active cells on its predecessor's sheet, with equal weights summing to one. An empty front writes nothing.
- **Replay.** Start fresh with the same terrain and masks. Stimulate A alone. When more than half of a mask is active together, drive its listener for two ticks, subject to a ten-tick lockout. Loops can also beat independently.
- **Timing.** A stimulus normally produces a visible onset five ticks later. A gap of eight therefore selects a front three steps out. Gap five selects the source itself. The replay function receives no target intervals, distance map or array of transmission delays. Positions still implement effective delays.

## Exploratory sweep

Exact full chains out of 32 seeds. Half speed is scored against **5 + 2 × (gap − 5)** for each hop. It updates each sheet every other tick starting at its beat. The other columns use the taught intervals.

| Teaching | Intact | Half speed | Cut around source | Shuffled taps | No cue |
|---|---:|---:|---:|---:|---:|
| 5 |32|32|32|0|4|
| 6 |32|32|0|0|2|
| 8 |32|32|0|0|2|
| 10 |32|29|0|0|2|
| 12 |32|16|0|0|2|
| 14 |30|19|0|0|2|
| 16 |25|7|0|0|2|
| 8,16,10 |32|14|0|0|2|

[Raw hops](results.json) are in seed order 0–31. Null means no complete ordered chain. The console reports matches to the original teaching even for slow runs, plus total complete chains. A cut isolates the center but leaves it readable. Shuffling independently permutes the sites of each mask, including holes.

A cued trial lasts 90 ticks. A scored beat is an onset five ticks after the most recent stimulus to that loop, a timing proxy that can misattribute coincidences. Use the first such onset per loop and require A at tick five and strictly increasing times. In the 125-tick no-cue probe the first spontaneous A is allowed instead. The windows differ to allow time for spontaneous starts. Autonomous beats can interrupt replay. In the mixed half-speed demo, D beats on its own at 53 before the expected 58.

## Follow-up with predictions committed before testing

[Predictions](PREDICTIONS.md) · [Per-seed times](followup.json)

A square wall on B at radius four with one possible opening left A → B intact in 32/32 mixed probes. **C failed to respond in all 32.** The short 8 → 8 → 8 pattern survived all 32 because its learned fronts lie inside the wall. The opening can already be blocked by terrain.

The main sweep reuses the initial loop states across teaching and testing. Swapping in new initial states preserved 32/32 mixed chains. Idling those loops for 30 ticks before starting the sheets left only 11/32 exact. Timing is sensitive to phase.

## Scope

Order is hardwired. The teacher provides precise stimulus times, and each connection has a dedicated readout of its speaker's sheet. This makes the task easier than Round 7's competition over predecessors. The results demonstrate spatial storage of timing under those conditions. They do not establish spontaneous sequence learning, biological validity or an advantage over delay banks.

## Reproduce

From the repository root with Python 3 and NumPy (tested with NumPy 2.3.4), run

```sh
python -m pip install -r requirements.txt
python -m unittest
python skin.py
python followup.py
python export.py
```

The last three commands regenerate results.json, followup.json and traces.js respectively. The viewer reads these exported frames from traces.js offline.

## Matched controls

[All-onset results and methods](CONTROLS.md) compare continuous and restarted loops with intact and zero readout. Both retained phase and learned masks can reproduce the mixed rhythm under different conditions.



