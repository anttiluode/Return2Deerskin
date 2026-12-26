# Round 10 · Recall while running

**A 40-tick inhibitory hold restored exact mixed recall in all 1,888 warm probes and all 384 repeated requests.** It uses the original sheet recovery. The cost is a pause in inter-loop transmission and a deliberate change to the loops' internal state. Immediate, unprepared recall with the original settings still fails.

Open **running.html** locally to compare recorded timelines. Gold dots are beats during preparation. The cue line starts the response clock. All post-cue beats count, including spontaneous ones.

## What counts as a hit?

The learned masks come from one forced 8 → 16 → 10 sequence on the fixed A → B → C → D chain. A user request starts preparation. Once preparation ends, a two-tick stimulus goes to A alone. The very first observed onsets of A, B, C and D must be at **5, 13, 29 and 39** relative to that stimulus. Early extras fail. Even with perfect accuracy, the last beat arrives **79 ticks after requesting** the hold protocol, or **57 ticks** with the pulse protocol. The mixed target times are used for scoring only.

### Two checks

1. **Paired offsets.** The original 32 terrains, each observed at 59 consecutive offsets after 180 ticks of free activity with inter-loop readout off. Each probe branches from a full snapshot, preserving in-flight stimuli, loop history, lockouts, waves and recovery. The unmodified benchmark reproduces every first-onset vector from [Round 9](phase.jsonl). No new intervention clears a sheet or replaces a colony.
2. **Repeated use.** Seeds 100–131, each with 12 requests on one evolving trajectory per condition. Learned transmission runs during warm-up and between requests in the active arms. Each 65-tick response is followed by 1–59 additional running ticks before the next request. The state carries forward across every segment. The held-out seeds were first used for the pulse challenge and reused for the later exploratory inhibition check. Counts are correlated within seeds.

## Original 40-tick recovery

Following the suggested GeometricNeuron inhibition test, feed **ext = +4** to each loop's reading for 40 ticks while inter-loop readout is closed. No forced beat during the hold. At release, remove the input, restore learned transmission and cue A. The variance controller is in damp mode in all four loops at release across all hold probes. The stimulus changes the forgetting clock without writing the desired sequence.

| Condition | Exact / trials |
|---|---:|
| Original immediate cue | 0 / 1,888 |
| Inhibition then cue | 1,888 / 1,888 |
| Same inhibition, zero masks at recall | 0 / 1,888 |
| Repeated requests, transmission closed for 40 ticks with no external input | 31 / 384 |
| Repeated requests, same closure with inhibition | 384 / 384 |

The hold was **not entirely silent**. Beats already in flight appeared during the first four ticks in 363 paired windows and 97 repeated requests. At release no active fronts remained, yet 1,230 paired probes and 381 repeated requests still had refractory cells. The useful paths recovered in time. The data do not establish that every distant cell clears within 40 ticks.

## Faster preparation with eight-tick recovery

Shorten the sheet recovery during warm-up and playback. The original loop dynamics and ten-tick stimulus lockout stay unchanged. Stimulate all four loops simultaneously for two ticks at the start of preparation. Keep the readout closed until the A cue.

| Condition | Exact / trials |
|---|---:|
| Immediate cue | 323 / 1,888 |
| Wait 14 ticks, no pulse | 323 / 1,888 |
| Pulse, then cue at 14 | 244 / 1,888 |
| Pulse, then cue at 18 | 1,888 / 1,888 |
| Pulse at 18-tick preparation, zero masks | 0 / 1,888 |
| Repeated, 18 ticks with readout open throughout | 47 / 384 |
| Repeated, 18 ticks with readout gated | 384 / 384 |
| Repeated, gated, 8 → 8 → 8 masks and corresponding target | 384 / 384 |
| Repeated, zero masks | 0 / 384 |

The first prediction failed. Opening at 14 let B's preparation wave reach its mask at 16, stimulating C before the intended chain. The most common first times were 5/13/7/17. Opening at 18 was chosen after inspection. It deliberately resynchronizes the oscillators. Other mask distances may require other delays.

## Can one wait for readiness without driving the loops?

With eight-tick recovery, open each source's readout only once that source has beaten after the cue. This filters transmission, never the recorded onsets. Immediate recall rose to 459/1,888. Waiting up to 59 ticks for all four beat ages to lie between 4 and 19 gave 1,711/1,888. All 177 failures were timeouts.

An exploratory scheduler gave earlier positions five more ticks per remaining hop, allowing maximum ages 34/29/24/19. It uses the fixed order. With disconnected background it passed 1,888/1,888 on the development seeds and 3,481/3,776 on new seeds 132–195. With readout connected before the cue, it reached just 236/1,888 and 739/3,776 respectively. All misses were timeouts. Zero masks produced no exact matches. These schedules often map many requests to one cue time. They are unsuitable for reliable recall under continuous transmission.

## Scope and reproduction

These are engineered recall protocols for a small simulation. Neither demonstrates instantaneous retrieval amid uninterrupted communication. The hold was tested on the mixed rhythm only. No claims of universal reliability or biological equivalence follow.

[Initial plan](ROUND10_PLAN.md) · [Pulse follow-up](ROUND10_FOLLOWUP.md) · [Passive extension](PASSIVE_PLAN.md). Inhibition was added after those plans, based on feedback during the experiment.

Run from the repository root with Python and NumPy.

```sh
python running.py
python recall.py
python passive.py
python inhibit.py
python export_requests.py
python audit.py
python -m unittest
```

[Initial runs](running.jsonl) store first times, including null for missing beats. [Pulse follow-up](paired.jsonl), [repeated requests](repeated.jsonl) and [inhibition](inhibit.jsonl) record speaker/time pairs relative to each segment. [Passive schedules](passive.jsonl) store absolute cue offsets from the end of warm-up with a lookup table of unique responses. Primary response windows are 40 or 65 ticks, both covering all required onsets. The audit derives hits from first onsets, checks baseline identity and includes timeouts in the denominator.
