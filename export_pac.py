"""Bundle measured traces for the local viewer."""

from pathlib import Path
import json

if __name__ == "__main__":
    data = json.loads(Path("pac.json").read_text())
    for r, probe in zip(data, json.loads(Path("ripple_recall.json").read_text())):
        assert r["d"] == probe["d"]
        r["success"] = {
            name: [x[name] == probe["target"] for x in probe["rows"]]
            for name in ("early", "late", "stronger", "native")
        }
    trials = json.loads(Path("selector.json").read_text())["trials"]
    examples = [
        next(r for r in trials if r["address"] == a and r["jitter"] == 0)
        for a in range(2)
    ]
    Path("pac_data.js").write_text(
        "const runs=" + json.dumps(data) + ",examples=" + json.dumps(examples) + ";\n"
    )
