# Round 11 · Can a ripple select a memory?

**Yes in this engineered two-bank system.** The same two-tick input at different phases of a fifth loop selected the right memory in 384/384 requests. **The waveform alone does not establish phase-amplitude coupling between independent oscillators.** We found phase-dependent sensitivity to weak input. Hard stimulation bypassed that sensitivity in our first-onset tests.

Open **pac.html** locally to inspect recorded phase sweeps and the two memory traces. [Initial plan](ROUND11_PLAN.md) · [Weak preparation plan](WEAK_PLAN.md). The selector, stronger pulse, local clamp and staggered scheduler are exploratory design choices. Gemini proposed the matched clocks and weak preparation comparison.

## What changed in the architecture

Four running loops share the same sheets and hold two separately taught competitive weight tensors. Both responses start with the same A cue. An extra GeometricNeuron loop controls a switch. It receives a weak pulse for two ticks, at a gain of 0.20 times a mid-row tap reading (about 0.791). At one fixed deadline the switch checks only whether the selector produced a high sample during that window. It never reads the requested address or the pulse timestamp.

| Input phase | Selector in 40-tick window | First onsets from A cue |
|---|---|---|
| 33 ± 1 | Quiet | A 5, B 13, C 29, D 39 |
| 37 ± 1 | Beat | A 5, C 15, B 23, D 39 |

Each of 32 seeds (200–231) had 12 requests in shuffled order. The selector and colony carry state forward. A request waits for the selector's next rising edge and advances to phase 30. The weak input starts 3 or 7 ticks later with balanced jitter −1, 0, +1. During that decision window the other four loops receive Round 10's 40-tick inhibition. Between responses the readout is closed during alignment and preparation. The alignment cost was 67–71 ticks, then 40 ticks of preparation and 39 to the last target.

[Recorded trials](selector.json) give 384 correct choices and 384 exact first sequences. Replaying from the same prepared state without the selector pulse scored 192/384. Exchanging the banks scored 0/384. In matched selector copies, replacing only the in-flight pipeline with its value four phases later reversed the bit at all six tested input phases. Shifting by eight restored all six. This symmetry breaks near the next beat, so the file includes wider offsets too.

**Boundary.** The two weight arrays, the association between quiet/beat and bank, the phase alignment and the decoder were supplied by design. A timer with direct access to pulse onset could also separate these disjoint windows perfectly. This demonstrates a loop implementing a one-bit timing switch. It does not show two memories learned in one weight tensor, a capacity advantage or a spontaneously learned address code.

## Is this PAC?

Hold the autonomous cycle at 59 ticks and vary pipeline delay d. Measured response latency is d + 1. Phase zero denotes the next step producing an onset. [Measurements](pac.json) use a local one-period Fourier magnitude at period 2d across 59 circular window starts. We compute normalized entropy loss of these amplitudes across phases, a descriptive modulation index. It is not a significance test.

| d | Variance window | Observed plateau period | Full index | Excluding beat edges | Stable interior |
|---|---:|---:|---:|---:|---:|
| 3 | 52 | 6 | .1094 | .0068 | ≈0 |
| 4 | 50 | 8 | .0945 | .0063 | ≈0 |
| 5 | 48 | 10 | .0850 | .0059 | ≈0 |

The full score is identical for an eight-copy cycle template. The waveform repeats exactly, so the template is a diagnostic of ambiguity, not an independent null. Excluding windows touching the first two or final d samples sharply reduces the index. Within the settled plateau (from 5d until the final d silent samples), the amplitude is constant. A sharp periodic waveform alone can produce an apparent modulation score. See [Kramer et al.](https://pubmed.ncbi.nlm.nih.gov/18328571/).

### A causal difference at the input

At d=4, a two-tick weak pulse beginning at phases 8–10, 16–18, 24–26, 32–34 or 40–42 postponed the next high sample by 55 ticks. Intervening plateau phases were insensitive. We shifted the pipeline while retaining variance history, and compared to the same intervention without a pulse. At phases 20–40 a half-period shift moved the sensitive windows while leaving untreated timing unchanged.

The 0.20 prediction was **only partly supported**. At d=3 the large delays occurred only at 6–7 and 12–13. Raising gain to 0.21 after inspection gave a repeating six-tick window into the plateau. At d=5 the windows recur ten ticks apart, with deviations near the edge. Both gains are recorded for all delays.

[Matched recall sweep](ripple_recall.json) uses one terrain, four synchronized loops, latency-specific teaching, an A cue at d + 2 ticks after the start of each probe, and target gaps 8/16/10. Compare a ripple-free 59-tick pacemaker with matched forced latency. Every first-onset vector matched between native and reference for hard cues alone. Both failed on the warm sheets and succeeded on 17, 15 and 13 of 59 phases respectively with initially blank sheets. The reference models hard triggers only. It has no weak-input mechanism.

On warm sheets, adding a weak pulse at probe start gave 0, 6 and 8 exact phases at d=3,4,5. Moving the pulse d ticks later with the A cue fixed gave 0, 3 and 4, with disjoint success windows. At 0.21 gain the early counts were 4, 6 and 9. Clamping the local reading to the plateau mean (1.15625) during the weak pulse left 0, 1 and 1 successful phases. No pulse plus clamp gave zero.

## Can weak input replace the hold?

One two-tick pulse per loop, original 40-tick sheet recovery, no strong hold. From last observed onsets, forecast phase 41 using the 59-tick period. Group the next opportunities within 25 ticks, rolling forward a cycle as necessary. Close readout while waiting, then cue A six ticks after the last scheduled start. Count every first beat against 5/13/29/39.

- [Warm snapshots](weak.jsonl) gave 1,888/1,888 exact. Four ticks later, no pulse, or clamping the local reading during the pulse each gave 0/1,888 with identical cue times. Median wait was 45 ticks (9–84). The requests collapse to just **64 distinct seed and cue-time pairs**.
- [Repeated connected runs](repeat_weak.jsonl) exposed a failure. The common window admitted only 12/384 requests. Even 120 additional idle ticks gave just 11/384. Timeouts count as failures.
- A revised rule allows the A, B, C, D pulse starts to precede the last by up to 42, 37, 32, 27 ticks. These bounds use the known response horizon and order. The rule got 380/384 exact, versus 0/384 with four-tick-late pulses.
- [New seeds 300–331](weak_holdout.jsonl) gave **382/384** with a median 69 ticks before cueing. Requiring each source to beat after the cue before transmitting also gave 382/384. Both misses were early extra beats on seed 318, requests 0 and 1. The delayed control with that gate scored 0/384. Repeated arms follow separate trajectories. Each colony carries state through 12 requests, including active communication during warm-up and between requests.

Weak preparation reduces injected input but requires phase tracking and can take longer. The two-bank switch above still uses the strong hold. Combining these designs is untested.

## Reproduce

Run from the root with Python and NumPy. Times are simulation ticks. The scripts use the existing core unchanged.

```sh
python pac.py
python ripple_recall.py
python selector.py
python weak.py
python repeat_weak.py
python holdout.py
python export_pac.py
python -m unittest
```

The phase sweep in pac.py uses the first high sample for compatibility with P1. Recall scores use rising edges. All sweeps are deterministic; repeated windows do not give independent statistical replicates.
