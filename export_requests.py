import json


def export_requests():
    records = {seed: [{} for _ in range(12)] for seed in range(100, 132)}
    with open("repeated.jsonl") as stream:
        for line in stream:
            r = json.loads(line)
            records[r["seed"]][r["trial"]][r["arm"]] = [r["prep"], r["events"]]
    with open("inhibit.jsonl") as stream:
        for line in stream:
            r = json.loads(line)
            if r["arm"] != "paired":
                records[r["seed"]][r["offset"]][r["arm"]] = [r["prep"], r["events"]]
    with open("requests.js", "w") as out:
        print(
            "const records=" + json.dumps(records, separators=(",", ":")) + ";",
            file=out,
        )


if __name__ == "__main__":
    export_requests()
