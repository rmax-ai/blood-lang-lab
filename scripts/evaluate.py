"""Expand a matched design and summarize synthetic records in memory."""
import hashlib
import json
from pathlib import Path
from statistics import mean

PLAN = Path(__file__).resolve().parents[1] / "agent-evals" / "tasks.json"


def trials():
    raw = PLAN.read_bytes()
    plan = json.loads(raw)
    digest = hashlib.sha256(raw).hexdigest()
    for task in plan["tasks"]:
        for arm, sources in plan["contexts"].items():
            yield {
                "id": f"{task['id']}/{arm}",
                "plan_sha256": digest,
                "protocol": plan["protocol"],
                "task": task["id"],
                "arm": arm,
                "inputs": plan["inputs"],
                "prompt": task["prompt"],
                "context": [plan["cards"].get(s, s) for s in sources],
                "model": plan["model"],
                "scoring": plan["scoring"],
                "grader": task["grader"],
            }


def summarize(records):
    design = {trial["id"]: trial for trial in trials()}
    observed = {}
    for row in records:
        key = row["id"]
        if row.get("source") != "synthetic" or key not in design or key in observed:
            raise ValueError("Expected one synthetic record per known trial")
        if row.get("plan_sha256") != design[key]["plan_sha256"]:
            raise ValueError("Mismatched plan")
        for field in ("first_compile", "correctness"):
            if row.get(field) is not None and type(row[field]) is not bool:
                raise ValueError(field)
        for field in ("elapsed_ms", "tokens"):
            value = row.get(field)
            if value is not None and (type(value) is not int or value < 0):
                raise ValueError(field)
        observed[key] = row

    arms = {}
    for key, trial in design.items():
        arms.setdefault(trial["arm"], []).append(observed.get(key))
    return {"source": "synthetic", "plan_sha256": next(iter(design.values()))["plan_sha256"],
            "arms": {arm: _metrics(rows) for arm, rows in arms.items()}}


def _metrics(rows):
    present = [row for row in rows if row is not None]
    result = {"planned": len(rows), "missing": len(rows) - len(present)}
    for field in ("first_compile", "correctness", "recovery", "elapsed_ms", "tokens"):
        eligible = present
        column = field
        if field == "recovery":
            eligible = [r for r in present if r.get("first_compile") is False]
            column = "correctness"
        values = [r[column] for r in eligible if r.get(column) is not None]
        result[field] = {"n": len(values), "missing": len(eligible) - len(values),
                         "mean": mean(values) if values else None}
    return result


if __name__ == "__main__":
    print(json.dumps(list(trials()), indent=2))
