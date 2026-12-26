# Round 10 — plan before new probes

The existing phase records contain 1760, 357, 11 and 0 correct first-onset prefixes of lengths 1 through 4. We need the sheet to transmit multiple waves within a spontaneous period and the next spontaneous beats to stay out of the response.

Use the same 32 seeds and 59 request offsets after 180 ticks. Keep running loop, sheet, pending and lockout state. No sheet clearing. Compare 40 vs 8 tick refractory periods throughout warm-up and playback. Use the same learned mixed masks. Score exact first onsets including spontaneous beats. A user request and an A stimulus are separate events.

- Immediate cue with short recovery should improve but remain below 50%.
- Passive scheduling: inspect past onsets only for up to 59 ticks. Cue when all ages are 4–19 ticks. Count timeouts as misses. Predict improvement over immediate at 8.
- Active scheduling: one simultaneous two-tick stimulus to all four units on request. After 14 running ticks cue A. Predict over 90% exact from A with short recovery, below 10% with the old recovery. Compare a 14-tick wait alone, and zero readout with the same pulse. No gap or target order is supplied to the scheduler. Readout opens at A as in Round 9. Count preparation beats separately.
- Challenge successful settings with new seeds and multiple requests on one continuously evolving system. Report costs and failures. Phase offsets within one seed are dependent.

These are proposed engineering interventions. A synchronizing pulse deliberately changes phases. It cannot count as immediate one-cue retrieval.
