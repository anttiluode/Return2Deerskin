# Follow-up predictions

Recorded after the main sweep, before running the following checks.

1. Teach 8,16,10. Add a square wall at Chebyshev radius 4 only on B's sheet, leaving one opening at the top midpoint. A → B should still take 8 ticks. B → C should fail in at least 28/32 trials because the original active cells at distance 11 will no longer fire together. With 8,8,8 the wave only needs three steps, so replay should be unchanged.
2. Keep the terrain and learned taps. Change the initial state of the loops using 32 new seeds (offset 1000). Predict at least 24/32 exact mixed replays. Also idle the new loops for 30 ticks before cueing, with no wave activity during idle. Predict fewer exact replays after idling as spontaneous beats approach.

These are prospective checks of this implementation, not independent validation.
