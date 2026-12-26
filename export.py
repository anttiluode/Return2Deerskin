"""Export real probe frames for offline inspection."""

import json
from pathlib import Path
import numpy as np
from skin import PATTERNS, Skin, episode

from round9 import ring

data = {}
for name, gaps in {
    **PATTERNS,
    **dict.fromkeys(["cold", "east", "half"], PATTERNS["mixed"]),
}.items():
    regional = ring(name == "east") if name in ("cold", "east") else None
    w, _, _ = episode(
        0, tutor=np.cumsum([0] + gaps), cold=regional, slow=name == "half"
    )
    for mode in ("normal", "slow", "cut", "wall"):
        _, events, frames = episode(
            0,
            weights=w,
            phase=1000 if name in ("cold", "east", "half") else 0,
            trace=True,
            slow=mode == "slow",
            cut=mode == "cut",
            wall=mode == "wall",
        )
        data[name + mode] = dict(
            events=events, frames=frames, taps=[np.flatnonzero(x).tolist() for x in w]
        )
holes = [np.flatnonzero(~x).tolist() for x in Skin(0).open]
Path("traces.js").write_text(
    "const holes=" + json.dumps(holes) + ", traces=" + json.dumps(data) + ";\n"
)
