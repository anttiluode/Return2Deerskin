"""Checks specified in PREDICTIONS.md."""
from pathlib import Path
import json
import numpy as np
from skin import episode, score

results = {}
for name, options in [('wall', dict(wall=True)), ('short_wall', dict(wall=True)),
                      ('fresh', dict(phase=1000)), ('idle', dict(phase=1000, idle=30))]:
    gaps = [8, 8, 8] if name == 'short_wall' else [8, 16, 10]
    rows = []
    for seed in range(32):
        w = episode(seed, tutor=np.cumsum([0]+gaps))[0]
        events = episode(seed, weights=w, **options)[1]
        first = [next((t for j,t,d in events if j == i and d), None) for i in range(4)]
        rows.append(dict(times=first, exact=score(events) == gaps))
    results[name] = rows
    print(name, 'exact', sum(r['exact'] for r in rows),
          'A and B on time', sum(r['times'][:2] == [5,13] for r in rows),
          'C absent', sum(r['times'][2] is None for r in rows))
Path('followup.json').write_text(json.dumps(results, indent=1)+'\n')
